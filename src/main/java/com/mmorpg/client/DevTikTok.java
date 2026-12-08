package com.mmorpg.client;

import com.mmorpg.MMORPG;
import com.mmorpg.hub.HubData;
import com.mmorpg.hub.HubManager;
import com.mmorpg.server.RpgPlayers;
import net.minecraft.client.CameraType;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.core.BlockPos;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.phys.Vec3;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RenderFrameEvent;
import net.neoforged.neoforge.client.event.ViewportEvent;

import java.io.IOException;
import java.nio.channels.Channels;
import java.nio.channels.WritableByteChannel;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.function.Consumer;

/**
 * Tournage de la bande-annonce verticale (-Pshowcase=tiktok). Developpement uniquement.
 *
 * <p>Chaque plan est filme au ralenti (/tick rate bas) : la camera libre suit une trajectoire calculee a partir du temps de jeu
 * (ticks + fraction), et chaque image rendue est envoyee a FFmpeg a sa place exacte sur une grille de 30 images/s. Le rendu
 * logiciel lent (Xvfb + Mesa) donne donc une video fluide. Sortie : run/tiktok/&lt;plan&gt;.mp4.</p>
 */
@EventBusSubscriber(modid = MMORPG.MODID, value = Dist.CLIENT)
final class DevTikTok {
    static final boolean ENABLED = System.getProperty("mmorpg.showcase", "").equals("tiktok");
    static final int FPS = 30;
    static final float RATE = Float.parseFloat(System.getProperty("mmorpg.tiktok.rate", "2"));
    static final double DUR_SCALE = Double.parseDouble(System.getProperty("mmorpg.tiktok.durScale", "1"));
    static final String ONLY = System.getProperty("mmorpg.tiktok.only", "");
    private static final ExecutorService IO = Executors.newSingleThreadExecutor(r -> { var t = new Thread(r, "tiktok encode"); t.setDaemon(true); return t; });

    record Pose(Vec3 pos, Vec3 look, float fov, float roll) {
        Pose(Vec3 pos, Vec3 look, float fov) { this(pos, look, fov, 0); }
    }

    interface Cam { Pose at(double t, double u); }
    interface Setup { void run(Minecraft mc, MinecraftServer srv, ServerLevel lv, ServerPlayer sp, BlockPos o); }
    interface Live { void run(Minecraft mc, double t, double u); }

    static final class Shot {
        final String name; final double dur; Cam cam; int setupTicks = 60;
        final List<int[]> stepAt = new ArrayList<>(); final List<Setup> steps = new ArrayList<>();
        Live frame, tick;
        Shot(String name, double dur) { this.name = name; this.dur = dur * DUR_SCALE; }
        Shot at(int t, Setup s) { stepAt.add(new int[]{t}); steps.add(s); return this; }
        Shot cam(Cam c) { cam = c; return this; }
        Shot setup(int ticks) { setupTicks = ticks; return this; }
        Shot frame(Live l) { frame = l; return this; }
        Shot tick(Live l) { tick = l; return this; }
    }

    private static final List<Shot> SHOTS = new ArrayList<>();
    private static int csWait, wait, idx = -1, k, filmTicks, emitted, total, dupEvents, frames;
    private static boolean loadingSeen, started, filming, pending, rateAsked, between;
    private static BlockPos O;
    /** -Dmmorpg.tiktok.lieu=spawn : tourne dans la Cite d'Aeloria (dimension mmorpg:spawn) au lieu du hub.
     *  Les plans « arene » tombent dans la cour du chateau, les plans « place » sur l'avenue du marche. */
    static final boolean SPAWN = "spawn".equals(System.getProperty("mmorpg.tiktok.lieu"));
    private static Vec3 OFF = Vec3.ZERO;
    private static ArmorStand cam;
    private static Pose last;
    private static Process ff;
    private static WritableByteChannel ffIn;
    private static long filmStartNanos;

    private DevTikTok() {}

    // ---------------------------------------------------------------- outils

    static Vec3 rel(double x, double y, double z) { return new Vec3(O.getX() + .5 + OFF.x + x, O.getY() + y, O.getZ() + .5 + OFF.z + z); }
    /** Point de la cite du spawn, centre du marche = (0, 0, 0). */
    static Vec3 city(double x, double y, double z) { return new Vec3(O.getX() + .5 + com.mmorpg.hub.HubMarket.CX + x, O.getY() + y, O.getZ() + .5 + z); }
    /** Cite du spawn : ou poser chaque plan ecrit pour le hub (x, z ajoutes au centre du marche).
     *  Rangees de monstres et de montures sur la pelouse sud (decor : le marche et le chateau), combats sur la moitie est
     *  du marche, vol du dragon au-dessus de la place, plans « place » sur l'avenue de l'est. */
    static Vec3 stageOffset(String shot) {
        double cx = com.mmorpg.hub.HubMarket.CX;
        return switch (shot) {
            case "bestiaire", "bestiaire2", "familiers" -> new Vec3(cx + 8, 0, 135);
            case "montures" -> new Vec3(cx + 14, 0, 135);
            case "caisses" -> new Vec3(cx + 8, 0, 130);
            case "boss", "boss_titan", "boss_neant", "mage" -> new Vec3(cx + 19, 0, 56);
            case "dragon" -> new Vec3(cx, 0, 74);
            default -> new Vec3(cx + 50, 0, -30);
        };
    }
    static ServerLevel stage(MinecraftServer srv) { return SPAWN ? srv.getLevel(com.mmorpg.hub.SpawnBuilder.DIM) : HubData.get(srv).level(srv); }
    static double ease(double u) { u = Math.clamp(u, 0, 1); return u * u * (3 - 2 * u); }
    static double easeOut(double u) { u = Math.clamp(u, 0, 1); return 1 - Math.pow(1 - u, 3); }
    static Vec3 lerp(Vec3 a, Vec3 b, double u) { return a.add(b.subtract(a).scale(u)); }
    static Vec3 orbit(Vec3 c, double r, double deg, double h) {
        double a = Math.toRadians(deg);
        return c.add(Math.sin(a) * r, h, Math.cos(a) * r);
    }
    static void cmd(Minecraft mc, String c) { mc.player.connection.sendCommand(c); }
    static void server(MinecraftServer srv, String c) {
        srv.getCommands().performPrefixedCommand(srv.createCommandSourceStack().withSuppressedOutput(), c);
    }
    static void hubCmd(MinecraftServer srv, ServerLevel lv, String c) {
        srv.getCommands().performPrefixedCommand(srv.createCommandSourceStack().withLevel(lv).withSuppressedOutput(), c);
    }
    static void srv0(Minecraft mc, String c) { var srv = mc.getSingleplayerServer(); srv.execute(() -> server(srv, c)); }
    static String f(double v) { return String.format(Locale.ROOT, "%.2f", v); }
    static String at(Vec3 v) { return f(v.x) + " " + f(v.y) + " " + f(v.z); }

    // ---------------------------------------------------------------- boucle

    @SubscribeEvent
    public static void onTick(ClientTickEvent.Post e) {
        if (!ENABLED) return;
        Minecraft mc = Minecraft.getInstance();
        if (com.mmorpg.client.LoadingClient.active()) { loadingSeen = true; wait = 0; return; }
        if (!started) {
            DevFreshWorld.tick(mc);
            if (mc.gui.screen() instanceof net.minecraft.client.gui.screens.ConfirmScreen c && mc.level == null && ++wait % 40 == 0) {
                try { var fl = net.minecraft.client.gui.screens.ConfirmScreen.class.getDeclaredField("callback"); fl.setAccessible(true);
                    ((it.unimi.dsi.fastutil.booleans.BooleanConsumer) fl.get(c)).accept(true); } catch (Exception ex) { throw new RuntimeException(ex); }
                return;
            }
            if (mc.gui.screen() instanceof com.mmorpg.client.screen.CharacterSelectScreen cs) {
                if (++csWait % 80 == 40) try { var m = cs.getClass().getDeclaredMethod("play"); m.setAccessible(true); m.invoke(cs); } catch (Exception ex) { throw new RuntimeException(ex); }
                return;
            }
            if (mc.player == null || mc.level == null || !ClientData.received) return;
            if (com.mmorpg.client.cinematic.CinematicClient.active()) { com.mmorpg.client.cinematic.CinematicClient.skip(); wait = 0; return; }
            if (mc.gui.screen() != null && !(mc.gui.screen() instanceof net.minecraft.client.gui.screens.PauseScreen)) { if (++wait > 400) mc.gui.setScreen(null); return; }
            if (!loadingSeen && ++wait < 300) return;
            started = true; k = 0;
            mc.options.pauseOnLostFocus = false;
            mc.getWindow().setWindowed(Integer.getInteger("mmorpg.tiktok.w", 1080), Integer.getInteger("mmorpg.tiktok.h", 1920));
            mc.options.renderDistance().set(Integer.getInteger("mmorpg.tiktok.rd", 18));
            if (!mc.gui.hud.isHidden()) mc.gui.hud.toggle();
            build();
            MMORPG.LOGGER.info("[TIKTOK] debut : {} plan(s)", SHOTS.size());
            return;
        }
        if (mc.player == null) return;
        if (mc.gui.screen() != null && !(mc.gui.screen() instanceof net.minecraft.client.gui.screens.DeathScreen)) mc.gui.setScreen(null);
        if (mc.gui.screen() instanceof net.minecraft.client.gui.screens.DeathScreen) { mc.player.respawn(); mc.gui.setScreen(null); }
        mc.gui.toastManager().clear();
        mc.gui.hud.getChat().clearMessages(false);
        k++;
        // preparation commune : hub, mode, classe, niveau
        if (idx < 0) {
            var srv = mc.getSingleplayerServer();
            String me = mc.player.getName().getString();
            if (k == 2) srv.execute(() -> { com.mmorpg.server.FeatureFlags.set(srv, "quetes", false); if (SPAWN) HubManager.goToSpawn(srv.getPlayerList().getPlayerByName(me)); else HubManager.goToHub(srv.getPlayerList().getPlayerByName(me), 0); });
            if (k == 5) { srv0(mc, "mmorpg niveau " + me + " 100"); srv0(mc, "mmorpg classe " + me + " guerrier"); }
            if (k == 8) { srv0(mc, "time set 6000"); srv0(mc, "weather clear"); srv0(mc, "gamerule advance_time false"); srv0(mc, "gamerule doDaylightCycle false"); }
            if (k < 60) return;
            if (SPAWN && !mc.level.dimension().equals(com.mmorpg.hub.SpawnBuilder.DIM)) return;   // attendre l'arrivee dans la cite
            var hub = HubData.get(srv);
            BlockPos origin = SPAWN ? com.mmorpg.hub.SpawnData.get(srv).origin() : hub.origin();
            if (origin == null) { if (k > 4000) { MMORPG.LOGGER.info("[TIKTOK] hub absent"); DevShowcase.stop(mc); } return; }
            O = origin;

            MMORPG.LOGGER.info("[TIKTOK] origine du hub {}", O);
            next(mc);
            return;
        }
        if (between) return;
        Shot s = SHOTS.get(idx);
        if (!filming) {
            var srv = mc.getSingleplayerServer();
            for (int i = 0; i < s.steps.size(); i++) if (s.stepAt.get(i)[0] == k) {
                Setup st = s.steps.get(i);
                srv.execute(() -> {
                    var lv = stage(srv);
                    var sp = srv.getPlayerList().getPlayers().getFirst();
                    try { st.run(mc, srv, lv, sp, O); } catch (Exception ex) { MMORPG.LOGGER.error("[TIKTOK] etape " + s.name, ex); }
                });
            }
            if (k == s.setupTicks) { srv.execute(() -> server(srv, "tick rate " + RATE)); rateAsked = true; }
            if (rateAsked && k >= s.setupTicks + 3 && Math.abs(mc.level.tickRateManager().tickrate() - RATE) < .01f) start(mc, s);
            return;
        }
        filmTicks++;
        if (s.tick != null) s.tick.run(mc, filmTicks / 20.0, Math.min(1, filmTicks / 20.0 / s.dur));
    }

    private static void next(Minecraft mc) {
        filming = false; rateAsked = false; between = false;
        do { idx++; } while (idx < SHOTS.size() && !ONLY.isEmpty() && !List.of(ONLY.split(",")).contains(SHOTS.get(idx).name));
        if (idx >= SHOTS.size()) {
            MMORPG.LOGGER.info("[TIKTOK] TERMINE");
            IO.execute(() -> Minecraft.getInstance().execute(() -> DevShowcase.stop(mc)));
            return;
        }
        k = 0;
        Shot s = SHOTS.get(idx);
        OFF = SPAWN ? stageOffset(s.name) : Vec3.ZERO;
        MMORPG.LOGGER.info("[TIKTOK] preparation du plan {} ({} s)", s.name, s.dur);
        ensureCam(mc);
        last = s.cam.at(0, 0);
        place(last);
    }

    private static void ensureCam(Minecraft mc) {
        if (cam == null || cam.level() != mc.level) {
            cam = new ArmorStand(mc.level, 0, 0, 0);
            cam.setInvisible(true);
            cam.setNoGravity(true);
        }
        mc.setCameraEntity(cam);
    }

    private static void start(Minecraft mc, Shot s) {
        ensureCam(mc);
        try {
            Path dir = mc.gameDirectory.toPath().resolve("tiktok");
            Files.createDirectories(dir);
            var rt = mc.gameRenderer.mainRenderTarget();
            int w = rt.width, h = rt.height;
            var command = List.of("ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pixel_format", "rgba",
                    "-video_size", w + "x" + h, "-framerate", String.valueOf(FPS), "-i", "pipe:0", "-an", "-c:v", "libx264", "-preset", "slow", "-crf", "12",
                    "-pix_fmt", "yuv420p", dir.resolve(s.name + ".mp4").toString());
            ff = new ProcessBuilder(command).redirectErrorStream(true).redirectOutput(dir.resolve(s.name + ".log").toFile()).start();
            ffIn = Channels.newChannel(ff.getOutputStream());
        } catch (IOException ex) { throw new RuntimeException(ex); }
        filming = true; filmTicks = 0; emitted = 0; frames = 0; dupEvents = 0; pending = false;
        total = (int) Math.round(s.dur * FPS);
        filmStartNanos = System.nanoTime();
        MMORPG.LOGGER.info("[TIKTOK] tournage du plan {} : {} images ({}x{})", s.name, total, mc.gameRenderer.mainRenderTarget().width, mc.gameRenderer.mainRenderTarget().height);
    }

    private static double sceneTime(Minecraft mc) {
        return (filmTicks + mc.getDeltaTracker().getGameTimeDeltaPartialTick(true)) / 20.0;
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void preFrame(RenderFrameEvent.Pre e) {
        if (!ENABLED || idx < 0 || idx >= SHOTS.size() || O == null) return;
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || mc.level == null) return;
        ensureCam(mc);
        Shot s = SHOTS.get(idx);
        double t = filming ? sceneTime(mc) : 0, u = Math.min(1, t / s.dur);
        if (s.frame != null) s.frame.run(mc, t, u);
        last = s.cam.at(t, u);
        place(last);
    }

    private static void place(Pose p) {
        if (cam == null) return;
        Vec3 d = p.look.subtract(p.pos);
        float yaw = (float) Math.toDegrees(-Math.atan2(d.x, d.z));
        float pitch = (float) Math.toDegrees(-Math.atan2(d.y, Math.hypot(d.x, d.z)));
        double y = p.pos.y - cam.getEyeHeight();
        cam.setPos(p.pos.x, y, p.pos.z);
        cam.xo = cam.xOld = p.pos.x; cam.yo = cam.yOld = y; cam.zo = cam.zOld = p.pos.z;
        cam.setYRot(yaw); cam.yRotO = yaw; cam.setXRot(pitch); cam.xRotO = pitch;
        cam.setYHeadRot(yaw); cam.yHeadRotO = yaw;
    }

    @SubscribeEvent
    public static void fov(ViewportEvent.ComputeFov e) { if (ENABLED && last != null && idx >= 0) e.setFOV(last.fov); }

    @SubscribeEvent
    public static void angles(ViewportEvent.ComputeCameraAngles e) { if (ENABLED && last != null && idx >= 0) e.setRoll(last.roll); }

    @SubscribeEvent
    public static void postFrame(RenderFrameEvent.Post e) {
        if (!ENABLED || !filming || pending) return;
        Minecraft mc = Minecraft.getInstance();
        Shot s = SHOTS.get(idx);
        double t = sceneTime(mc);
        int target = (int) Math.floor(t * FPS + 1e-6);
        if (target < emitted) return;                       // image deja couverte : on attend la suivante
        int copies = Math.min(target - emitted + 1, total - emitted);
        if (copies <= 0) return;
        if (copies > 1) dupEvents++;
        emitted += copies; frames++;
        pending = true;
        boolean last = emitted >= total;
        WritableByteChannel sink = ffIn;
        Process proc = ff;
        String name = s.name;
        Screenshot.takeScreenshot(mc.gameRenderer.mainRenderTarget(), image -> IO.execute(() -> {
            try (image) {
                for (int c = 0; c < copies; c++) { var buf = image.getPixelBytes(); buf.rewind(); while (buf.hasRemaining()) sink.write(buf); }
            } catch (IOException ex) { MMORPG.LOGGER.error("[TIKTOK] ecriture", ex); }
            if (last) {
                try { sink.close(); proc.waitFor(); } catch (Exception ex) { MMORPG.LOGGER.error("[TIKTOK] fin", ex); }
            }
            mc.execute(() -> {
                pending = false;
                if (last) finish(mc, name);
            });
        }));
    }

    private static void finish(Minecraft mc, String name) {
        double secs = (System.nanoTime() - filmStartNanos) / 1e9;
        MMORPG.LOGGER.info("[TIKTOK] plan {} termine : {} images rendues pour {} images video, {} trous, {} s reelles ({} i/s)",
                name, frames, total, dupEvents, f(secs), f(frames / secs));
        srv0(mc, "tick rate 20");
        Shot s = SHOTS.get(idx);
        var srv = mc.getSingleplayerServer();
        srv.execute(() -> cleanup(srv));
        filming = false; between = true;
        // laisse revenir la vitesse normale avant le plan suivant
        IO.execute(() -> { try { Thread.sleep(1500); } catch (InterruptedException ignored) {} mc.execute(() -> next(mc)); });
    }

    /** Retire les entites de tournage (tag tiktok), la monture et le familier entre deux plans. */
    private static void cleanup(MinecraftServer srv) {
        var lv = stage(srv);
        if (lv != null) hubCmd(srv, lv, "kill @e[tag=tiktok]");
        // les montures d'exposition ignorent /kill : on les retire directement
        if (lv != null) { var gone = new java.util.ArrayList<net.minecraft.world.entity.Entity>(); for (var e : lv.getAllEntities()) if (e.entityTags().contains("tiktok")) gone.add(e); gone.forEach(net.minecraft.world.entity.Entity::discard); }
        var sp = srv.getPlayerList().getPlayers().getFirst();
        com.mmorpg.server.MountManager.despawn(sp);
    }

    // ---------------------------------------------------------------- mise en scene

    static void tp(ServerPlayer sp, ServerLevel lv, Vec3 p, float yaw, float pitch) {
        sp.teleportTo(lv, p.x, p.y, p.z, Set.of(), yaw, pitch, true);
    }

    static void armor(MinecraftServer srv, String me, String set, String weapon) {
        String[] slots = {"head", "chest", "legs", "feet"};
        for (int j = 0; j < 4; j++) server(srv, "item replace entity " + me + " armor." + slots[j] + " with mmorpg:" + set + "_" + com.mmorpg.item.ItemDefs.PIECES[j]);
        server(srv, "item replace entity " + me + " weapon.mainhand with " + (weapon.isEmpty() ? "minecraft:air" : "mmorpg:" + weapon));
    }

    static void cosmetic(ServerPlayer sp, com.mmorpg.cosmetic.Cosmetic.Category cat, String id) {
        var d = RpgPlayers.get(sp);
        if (!id.isEmpty()) d.cosmetics.add(id);
        RpgPlayers.equipCosmetic(sp, cat.ordinal(), id);
    }

    static void pet(ServerPlayer sp, String id) {
        var d = RpgPlayers.get(sp);
        if (!id.isEmpty()) d.petXp.putIfAbsent(id, 5000);
        com.mmorpg.server.PetManager.setActive(sp, id);
    }

    static void summon(MinecraftServer srv, ServerLevel lv, String type, Vec3 p, float yaw, String nbt) {
        hubCmd(srv, lv, "summon " + type + " " + at(p) + " {Tags:[\"tiktok\"],Rotation:[" + f(yaw) + "f,0f]" + (nbt.isEmpty() ? "" : "," + nbt) + "}");
    }

    static Vec3 dragonPath(double t) {
        double a = Math.toRadians(-48 + 19 * t);
        double r = SPAWN ? 46 : 58;
        return rel(Math.sin(a) * r, (SPAWN ? 40 : 26) + 3 * Math.sin(t * 1.3), -74 + Math.cos(a) * r);
    }

    /** Monture volante pilotee image par image le long de dragonPath (le joueur suit sur sa selle). */
    static void fly(Minecraft mc, double t) {
        var v = mc.player.getVehicle();
        if (v == null) return;
        Vec3 p = dragonPath(t), d = dragonPath(t + .1).subtract(p);
        float yaw = (float) Math.toDegrees(-Math.atan2(d.x, d.z));
        v.setPos(p.x, p.y, p.z); v.xo = v.xOld = p.x; v.yo = v.yOld = p.y; v.zo = v.zOld = p.z;
        v.setYRot(yaw); v.yRotO = yaw;
        if (v instanceof net.minecraft.world.entity.LivingEntity le) { le.yBodyRot = le.yBodyRotO = yaw; le.yHeadRot = le.yHeadRotO = yaw; }
        v.positionRider(mc.player);
        var pl = mc.player;
        pl.xo = pl.xOld = pl.getX(); pl.yo = pl.yOld = pl.getY(); pl.zo = pl.zOld = pl.getZ();
        pl.setYRot(yaw); pl.yRotO = yaw; pl.yBodyRot = pl.yBodyRotO = yaw; pl.yHeadRot = pl.yHeadRotO = yaw;
    }

    static Entity nearest(Minecraft mc, String id) {
        Entity best = null;
        for (Entity e : mc.level.entitiesForRendering()) {
            if (!net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE.getKey(e.getType()).getPath().equals(id)) continue;
            if (best == null || e.distanceToSqr(mc.player) < best.distanceToSqr(mc.player)) best = e;
        }
        return best;
    }

    private static final List<BlockPos> CRATES = new ArrayList<>();

    /** Caisses posees cote client (comme la vitrine coffres), puis ouverture simultanee. */
    static void crates(Minecraft mc, boolean open) {
        var level = mc.level;
        if (!open) {
            CRATES.clear();
            var tiers = com.mmorpg.block.crate.CrateTier.values();
            for (int i = 0; i < tiers.length; i++) {
                BlockPos pos = BlockPos.containing(rel((i - (tiers.length - 1) / 2.0) * 2, 0, -70));
                level.setBlock(pos, com.mmorpg.registry.ModBlocks.CRATES.get(tiers[i]).get().defaultBlockState()
                        .setValue(com.mmorpg.block.crate.CrateBlock.FACING, net.minecraft.core.Direction.SOUTH), 3);
                CRATES.add(pos);
            }
            return;
        }
        List<String> reel = new ArrayList<>();
        for (int n = 0; n < 40; n++) reel.add(n % 3 == 0 ? "mmorpg:piece_or" : n % 3 == 1 ? "mmorpg:epee_roi_dragon" : "mmorpg:baton_archimage");
        for (BlockPos pos : CRATES)
            if (level.getBlockEntity(pos) instanceof com.mmorpg.block.crate.CrateBlockEntity be) be.start(reel, 34, level.getGameTime(), mc.player.getUUID(), "Aeloria", "");
    }

    private static void build() {
        SHOTS.clear();
        Consumer<Shot> add = SHOTS::add;
        // reperage : vues fixes autour du hub pour caler les trajectoires
        for (int a = 0; a < 360; a += 45) {
            final int az = a;
            add.accept(new Shot("rep_hub_" + az, .1).setup(50)
                    .at(2, (mc, srv, lv, sp, o) -> { server(srv, "gamemode spectator " + sp.getName().getString()); tp(sp, lv, rel(0, 30, 0), 0, 0); })
                    .cam((t, u) -> new Pose(orbit(rel(0, 0, 0), 230, az, 70), rel(0, 0, 0), 70)));
        }
        add.accept(new Shot("rep_arene", .1).setup(50)
                .at(2, (mc, srv, lv, sp, o) -> tp(sp, lv, rel(0, 5, -74), 0, 0))
                .cam((t, u) -> new Pose(rel(0, 12, -50), rel(0, 2, -78), 75)));
        add.accept(new Shot("rep_place", .1).setup(50)
                .at(2, (mc, srv, lv, sp, o) -> tp(sp, lv, rel(0, 5, 30), 0, 0))
                .cam((t, u) -> new Pose(rel(0, 8, 46), rel(0, 3, 10), 75)));

        // ===== plans de la bande-annonce =====
        Setup hero = (mc, srv, lv, sp, o) -> {
            String me = sp.getName().getString();
            server(srv, "mmorpg classe " + me + " guerrier");
            server(srv, "gamemode survival " + me);
            server(srv, "effect give " + me + " minecraft:resistance infinite 255 true");
            server(srv, "effect give " + me + " minecraft:regeneration infinite 10 true");
            server(srv, "effect give " + me + " minecraft:saturation infinite 10 true");
            armor(srv, me, "dieu_guerre", "epee_roi_dragon");
            cosmetic(sp, com.mmorpg.cosmetic.Cosmetic.Category.AILES, "ailes_dragon");
            cosmetic(sp, com.mmorpg.cosmetic.Cosmetic.Category.AURA, "aura_flammes");
        };
        // 1. drone : arrivee sur l'ile du hub
        add.accept(new Shot("drone", 6).setup(140)
                .at(2, (mc, srv, lv, sp, o) -> { server(srv, "gamemode spectator " + sp.getName().getString()); tp(sp, lv, rel(-20, -40, -20), 0, 0); })
                .cam((t, u) -> {
                    double e = ease(u);
                    if (SPAWN) return new Pose(lerp(orbit(city(0, 0, 0), 175, 35, 70), city(34, 14, 58), e), lerp(city(0, 0, -10), city(0, 12, -88), e), (float) (72 - 10 * e));
                    Vec3 a = orbit(rel(-20, 0, -20), 175, -25, 55), b = rel(0, 13, 80);
                    return new Pose(lerp(a, b, e), lerp(rel(-20, 0, -30), rel(0, 16, -50), e), (float) (72 - 10 * e));
                }));
        // 2. heros : orbite autour du guerrier en panoplie, ailes, aura et familier
        add.accept(new Shot("heros", 4.5).setup(160)
                .at(2, hero)
                .at(4, (mc, srv, lv, sp, o) -> { tp(sp, lv, rel(0, 0, 30), 0, 0); pet(sp, "phenix"); })
                .cam((t, u) -> {
                    double e = ease(u);
                    Vec3 c = rel(0, 0, 30);
                    return new Pose(orbit(c, 3.6 - .8 * e, -38 + 76 * e, 1.0 + .5 * e), c.add(0, 1.25, 0), 62);
                })
                .tick((mc, t, u) -> { if ((int) (t * 20) == 50) mc.player.swing(net.minecraft.world.InteractionHand.MAIN_HAND, net.minecraft.world.item.component.SwingAnimation.DEFAULT, false); }));
        // 3. dragon : vol devant le chateau du hub
        add.accept(new Shot("dragon", 5).setup(160)
                .at(2, hero)
                .at(6, (mc, srv, lv, sp, o) -> { pet(sp, ""); tp(sp, lv, dragonPath(0), 90, 0); })
                .at(30, (mc, srv, lv, sp, o) -> { RpgPlayers.get(sp).mounts.add("dragon_braise"); com.mmorpg.server.MountManager.summon(sp, "dragon_braise"); })
                .frame((mc, t, u) -> fly(mc, t))
                .cam((t, u) -> {
                    Vec3 m = dragonPath(t), d = dragonPath(t + .1).subtract(m).normalize();
                    Vec3 side = new Vec3(-d.z, 0, d.x);
                    Vec3 c = m.subtract(d.scale(13 - 5 * ease(u))).add(0, 4.5 - 1.5 * ease(u), 0).add(side.scale(-9 + 3 * ease(u)));
                    return new Pose(c, m.add(d.scale(2)).add(0, 1.0, 0), 60);
                }));
        // 4. boss : le guerrier face au Seigneur Ignis dans l'arene du hub
        add.accept(new Shot("boss", 6).setup(200)
                .at(2, hero)
                .at(6, (mc, srv, lv, sp, o) -> { tp(sp, lv, rel(0, 0, -62), 180, 0); })
                .at(40, (mc, srv, lv, sp, o) -> summon(srv, lv, "mmorpg:seigneur_ignis", rel(0, 0, -76), 0, ""))
                .tick((mc, t, u) -> {
                    int ft = (int) Math.round(t * 20);
                    var boss = nearest(mc, "seigneur_ignis");
                    if (boss != null) {
                        Vec3 d = boss.position().subtract(mc.player.position());
                        mc.player.setYRot((float) Math.toDegrees(-Math.atan2(d.x, d.z)));
                        if (ft % 14 == 7 && d.length() < 5) { mc.gameMode.attack(mc.player, boss); mc.player.swing(net.minecraft.world.InteractionHand.MAIN_HAND, net.minecraft.world.item.component.SwingAnimation.DEFAULT, false); }
                        else if (d.length() >= 4) mc.options.keyUp.setDown(true); else mc.options.keyUp.setDown(false);
                    }
                    if (u >= 1) mc.options.keyUp.setDown(false);
                })
                .cam((t, u) -> {
                    double e = ease(u);
                    var boss = nearest(Minecraft.getInstance(), "seigneur_ignis");
                    Vec3 p = Minecraft.getInstance().player.position();
                    Vec3 b = boss != null ? boss.position() : rel(0, 0, -76);
                    Vec3 mid = p.add(b).scale(.5);
                    Vec3 c = p.add(1.6 - .6 * e, 3.0 - .6 * e, 6.5 - 2.2 * e);
                    return new Pose(c, lerp(b.add(0, 3.4, 0), mid.add(0, 2.6, 0), e), (float) (66 - 4 * e));
                }));
        // 4b. mage : sorts de l'Archimage sur des monstres de l'arene
        add.accept(new Shot("mage", 4.5).setup(200)
                .at(2, (mc, srv, lv, sp, o) -> {
                    String me = sp.getName().getString();
                    server(srv, "mmorpg classe " + me + " mage");
                    server(srv, "gamemode survival " + me);
                    armor(srv, me, "archimage", "baton_archimage");
                    cosmetic(sp, com.mmorpg.cosmetic.Cosmetic.Category.AILES, "ailes_celestes");
                    cosmetic(sp, com.mmorpg.cosmetic.Cosmetic.Category.AURA, "aura_arcane");
                    tp(sp, lv, rel(0, 0, -66), 180, 0);
                    pet(sp, "");
                })
                .at(30, (mc, srv, lv, sp, o) -> { for (int i = 0; i < 3; i++) summon(srv, lv, "mmorpg:" + new String[]{"minotaure", "djinn_braises", "golem_iceberg"}[i], rel(-5 + i * 5, 0, -80), 0, "NoAI:1b,PersistenceRequired:1b"); })
                .tick((mc, t, u) -> {
                    int ft = (int) Math.round(t * 20);
                    String[] ids = {"djinn_braises", "minotaure", "golem_iceberg"};
                    var tg = nearest(mc, ids[(ft / 30) % 3]);
                    if (tg != null) {
                        Vec3 d = tg.position().add(0, 1.2, 0).subtract(mc.player.getEyePosition());
                        mc.player.setYRot((float) Math.toDegrees(-Math.atan2(d.x, d.z)));
                        mc.player.setXRot((float) Math.toDegrees(-Math.atan2(d.y, Math.hypot(d.x, d.z))));
                        if (ft % 6 == 3) mc.gameMode.useItem(mc.player, net.minecraft.world.InteractionHand.MAIN_HAND);
                    }
                })
                .cam((t, u) -> {
                    double e = ease(u);
                    Vec3 p = rel(0, 0, -66);
                    return new Pose(p.add(1.8 - .4 * e, 2.4 - .2 * e, 4.6 - 1.2 * e), p.add(-1.0, 1.5, -9), 62);
                }));
        // 5. bestiaire : travelling le long de monstres 3D
        String[] mobs = {"minotaure", "golem_iceberg", "djinn_braises", "hydre_marais", "devoreur_etoiles", "colosse_racine"};
        add.accept(new Shot("bestiaire", 4.5).setup(160)
                .at(2, (mc, srv, lv, sp, o) -> { server(srv, "gamemode creative " + sp.getName().getString()); tp(sp, lv, rel(0, 0, -58), 180, 0); })
                .at(20, (mc, srv, lv, sp, o) -> { for (int i = 0; i < mobs.length; i++) summon(srv, lv, "mmorpg:" + mobs[i], rel(-12.5 + i * 5, 0, -83 + (i % 2) * 2.5), 0, "NoAI:1b,PersistenceRequired:1b"); })
                .cam((t, u) -> {
                    double e = ease(u);
                    return new Pose(rel(-13 + 26 * e, 3.2, -69), rel(-12 + 24 * e, 2.4, -82), 62);
                }));
        // 6. caisses a cle : les 7 raretes s'ouvrent
        add.accept(new Shot("caisses", 5).setup(140)
                .at(2, (mc, srv, lv, sp, o) -> { server(srv, "gamemode creative " + sp.getName().getString()); tp(sp, lv, rel(0, 0, -58), 180, 0); })
                .at(60, (mc, srv, lv, sp, o) -> mc.execute(() -> crates(mc, false)))
                .tick((mc, t, u) -> { if ((int) Math.round(t * 20) == 14) crates(mc, true); })
                .cam((t, u) -> {
                    double e = ease(u);
                    return new Pose(rel(-4.5 + 9 * e, 2.5, -64.2), rel(-4 + 8 * e, .9, -69.5), 60);
                }));
        // ===== plans supplementaires (shorts + bande-annonce) =====
        String[][] classes = {{"guerrier", "valkyrie", "epee_roi_dragon"}, {"mage", "eternel_arcanes", "baton_archimage"},
                {"archer", "sentinelle_astrale", "arc_aube_divine"}, {"tank", "egide_divine", "marteau_egide"}};
        for (String[] c : classes) {
            add.accept(new Shot("classe_" + c[0], 4).setup(160)
                    .at(2, (mc, srv, lv, sp, o) -> {
                        String me = sp.getName().getString();
                        server(srv, "mmorpg classe " + me + " " + c[0]);
                        server(srv, "gamemode survival " + me);
                        armor(srv, me, c[1], c[2]);
                        pet(sp, ""); cosmetic(sp, com.mmorpg.cosmetic.Cosmetic.Category.AILES, ""); cosmetic(sp, com.mmorpg.cosmetic.Cosmetic.Category.AURA, "");
                        tp(sp, lv, rel(0, 0, 30), 0, 0);
                    })
                    .tick((mc, t, u) -> {
                        int ft = (int) Math.round(t * 20);
                        if (c[0].equals("archer")) mc.options.keyUse.setDown(ft > 20 && ft < 70);
                        else if (ft == 40) mc.player.swing(net.minecraft.world.InteractionHand.MAIN_HAND, net.minecraft.world.item.component.SwingAnimation.DEFAULT, false);
                        if (u >= 1) mc.options.keyUse.setDown(false);
                    })
                    .cam((t, u) -> {
                        double e = ease(u);
                        Vec3 c0 = rel(0, 0, 30);
                        return new Pose(orbit(c0, 3.4 - .9 * e, 35 - 70 * e, .7 + .6 * e), c0.add(0, 1.2, 0), 60);
                    }));
        }
        String[] sets = {"dieu_guerre", "avatar_arcanique", "sylvestre", "titan", "valkyrie", "eternel_arcanes", "sentinelle_astrale", "egide_divine"};
        add.accept(new Shot("armures", 8).setup(160)
                .at(2, (mc, srv, lv, sp, o) -> {
                    String me = sp.getName().getString();
                    server(srv, "gamemode survival " + me);
                    armor(srv, me, sets[0], "");
                    pet(sp, ""); cosmetic(sp, com.mmorpg.cosmetic.Cosmetic.Category.AILES, ""); cosmetic(sp, com.mmorpg.cosmetic.Cosmetic.Category.AURA, "");
                    tp(sp, lv, rel(0, 0, 30), 0, 0);
                })
                .tick((mc, t, u) -> {
                    int ft = (int) Math.round(t * 20);
                    if (ft % 20 == 0 && ft / 20 < sets.length) { String me = mc.player.getName().getString(); var srv = mc.getSingleplayerServer(); String set = sets[ft / 20]; srv.execute(() -> armor(srv, me, set, "")); }
                })
                .cam((t, u) -> {
                    Vec3 c0 = rel(0, 0, 30);
                    return new Pose(orbit(c0, 3.0, -20 + 360 * u, 1.2), c0.add(0, 1.1, 0), 60);
                }));
        String[] mounts = {"lion_dore", "mammouth", "griffon_crepuscule", "elephant_guerre", "dragon_braise", "felin_vide", "tortue_forteresse", "hippogriffe"};
        add.accept(new Shot("montures", 6).setup(160)
                .at(2, (mc, srv, lv, sp, o) -> { server(srv, "gamemode creative " + sp.getName().getString()); tp(sp, lv, rel(0, 0, -58), 180, 0); })
                .at(20, (mc, srv, lv, sp, o) -> {
                    for (int i = 0; i < mounts.length; i++) {
                        var type = com.mmorpg.mount.MountType.byId(mounts[i]);
                        var m = new com.mmorpg.entity.MountEntity(com.mmorpg.registry.ModEntities.MOUNTS.get(type).get(), lv);
                        Vec3 p = rel(-19 + i * 5.4, 0, -80 + (i % 2) * 2);
                        m.snapTo(p.x, p.y, p.z, -30, 0); m.setYHeadRot(-30); m.yBodyRot = -30;
                        m.setDisplay(); m.addTag("tiktok"); lv.addFreshEntity(m);
                    }
                })
                .cam((t, u) -> {
                    double e = ease(u);
                    return new Pose(rel(-20 + 38 * e, 3.4, -69.5), rel(-18.5 + 36 * e, 2.2, -80), 62);
                }));
        String[] pets = {"feu_follet", "slime", "chouette", "loup_spectral", "golem", "fee", "phenix", "dragonnet"};
        add.accept(new Shot("familiers", 5).setup(160)
                .at(2, (mc, srv, lv, sp, o) -> { server(srv, "gamemode creative " + sp.getName().getString()); pet(sp, ""); tp(sp, lv, rel(0, 0, -58), 180, 0); })
                .at(20, (mc, srv, lv, sp, o) -> {
                    for (int i = 0; i < pets.length; i++) {
                        var pe = new com.mmorpg.entity.PetEntity(com.mmorpg.registry.ModEntities.PET.get(), lv);
                        Vec3 p = rel(-5.6 + i * 1.6, 0, -72);
                        pe.snapTo(p.x, p.y, p.z, 0, 0); pe.displayOnly(com.mmorpg.pet.PetType.byId(pets[i]), 0); pe.addTag("tiktok"); lv.addFreshEntity(pe);
                    }
                })
                .cam((t, u) -> {
                    double e = ease(u);
                    return new Pose(rel(-6.2 + 12.4 * e, 1.05, -69.6), rel(-5.6 + 11.2 * e, .45, -72), 54);
                }));
        String[] wings = {"ailes_dragon", "ailes_angeliques", "ailes_demoniaques", "ailes_phenix", "ailes_voltaiques", "ailes_celestes"};
        add.accept(new Shot("ailes", 5).setup(160)
                .at(2, (mc, srv, lv, sp, o) -> {
                    String me = sp.getName().getString();
                    server(srv, "gamemode survival " + me);
                    armor(srv, me, "valkyrie", "");
                    cosmetic(sp, com.mmorpg.cosmetic.Cosmetic.Category.AURA, "aura_arcane");
                    cosmetic(sp, com.mmorpg.cosmetic.Cosmetic.Category.AILES, wings[0]);
                    tp(sp, lv, rel(0, 0, 30), 0, 0);
                })
                .tick((mc, t, u) -> {
                    int ft = (int) Math.round(t * 20);
                    if (ft % 16 == 0 && ft / 16 < wings.length) { var srv = mc.getSingleplayerServer(); String w = wings[ft / 16]; srv.execute(() -> cosmetic(srv.getPlayerList().getPlayers().getFirst(), com.mmorpg.cosmetic.Cosmetic.Category.AILES, w)); }
                })
                .cam((t, u) -> {
                    Vec3 c0 = rel(0, 0, 30);
                    return new Pose(orbit(c0, 3.6, 150 + 60 * ease(u), 1.5), c0.add(0, 1.3, 0), 60);
                }));
        String[] mobs2 = {"wyrm_boreal", "roi_cryptes", "momie_dunes", "oeil_chaos", "chevalier_fracture", "morghul", "seigneur_squelette"};
        add.accept(new Shot("bestiaire2", 4.5).setup(160)
                .at(2, (mc, srv, lv, sp, o) -> { server(srv, "gamemode creative " + sp.getName().getString()); tp(sp, lv, rel(0, 0, -58), 180, 0); })
                .at(20, (mc, srv, lv, sp, o) -> { for (int i = 0; i < mobs2.length; i++) summon(srv, lv, "mmorpg:" + mobs2[i], rel(-15 + i * 5, 0, -83 + (i % 2) * 2.5), 0, "NoAI:1b,PersistenceRequired:1b"); })
                .cam((t, u) -> {
                    double e = ease(u);
                    return new Pose(rel(-16 + 32 * e, 3.2, -69), rel(-15 + 30 * e, 2.4, -82), 62);
                }));
        for (String[] b : new String[][]{{"titan_glace", "titan"}, {"avatar_neant", "neant"}}) {
            add.accept(new Shot("boss_" + b[1], 5).setup(200)
                    .at(2, hero)
                    .at(6, (mc, srv, lv, sp, o) -> { pet(sp, ""); tp(sp, lv, rel(0, 0, -62), 180, 0); })
                    .at(40, (mc, srv, lv, sp, o) -> summon(srv, lv, "mmorpg:" + b[0], rel(0, 0, -78), 0, ""))
                    .tick((mc, t, u) -> {
                        int ft = (int) Math.round(t * 20);
                        var boss = nearest(mc, b[0]);
                        if (boss != null) {
                            Vec3 d = boss.position().subtract(mc.player.position());
                            mc.player.setYRot((float) Math.toDegrees(-Math.atan2(d.x, d.z)));
                            if (ft % 14 == 7 && d.length() < 6) { mc.gameMode.attack(mc.player, boss); mc.player.swing(net.minecraft.world.InteractionHand.MAIN_HAND, net.minecraft.world.item.component.SwingAnimation.DEFAULT, false); }
                        }
                    })
                    .cam((t, u) -> {
                        double e = ease(u);
                        var boss = nearest(Minecraft.getInstance(), b[0]);
                        Vec3 p = Minecraft.getInstance().player.position();
                        Vec3 bb = boss != null ? boss.position() : rel(0, 0, -78);
                        return new Pose(p.add(-2.2 + .8 * e, 2.6, 7.5 - 2 * e), lerp(bb.add(0, 3.6, 0), p.add(bb).scale(.5).add(0, 2.8, 0), e), 66);
                    }));
        }
        // plans propres a la Cite d'Aeloria (spawn) : marche, chateau, port, moulin, halles
        if (SPAWN) {
            Setup spec = (mc, srv, lv, sp, o) -> { server(srv, "gamemode spectator " + sp.getName().getString()); tp(sp, lv, city(0, -30, 0), 0, 0); };
            add.accept(new Shot("sp_carte", 1).setup(160).at(2, spec)
                    .cam((t, u) -> new Pose(city(0, 175, 0.5), city(0, 0, 0), 80)));
            add.accept(new Shot("sp_carte_n", 1).setup(120).at(2, spec)
                    .cam((t, u) -> new Pose(city(0, 70, -90.5), city(0, 0, -91), 80)));
            add.accept(new Shot("sp_marche", 5).setup(140).at(2, spec)
                    .cam((t, u) -> { double e = ease(u); return new Pose(lerp(city(38, 2.6, 4), city(15, 6.5, 2), e), lerp(city(0, 2.2, 0), city(-14, 3, 0), e), 66); }));
            add.accept(new Shot("sp_chateau", 5).setup(140).at(2, spec)
                    .cam((t, u) -> { double e = ease(u); return new Pose(lerp(city(0, 1.8, -55), city(0, 9, -57), e), lerp(city(0, 16, -100), city(0, 24, -100), e), 74); }));
            add.accept(new Shot("sp_port", 5).setup(140).at(2, spec)
                    .cam((t, u) -> { double e = ease(u); return new Pose(orbit(city(0, 0, 96), 48, 200 + 45 * e, 16 - 4 * e), city(18, 5, 98), 68); }));
            add.accept(new Shot("sp_moulin", 4.5).setup(140).at(2, spec)
                    .cam((t, u) -> { double e = ease(u); return new Pose(orbit(city(-84, 0, -30), 24 - 4 * e, 60 + 50 * e, 5 + 3 * e), city(-84, 9, -30), 66); }));
            add.accept(new Shot("sp_halles", 4.5).setup(140).at(2, spec)
                    .cam((t, u) -> { double e = ease(u); return new Pose(lerp(city(50, 3, 12), city(62, 7, 8), e), city(94, 8, -22), 66); }));
        }
        // 7. final : la camera recule du chateau jusqu'au ciel
        add.accept(new Shot("final", 5).setup(140)
                .at(2, (mc, srv, lv, sp, o) -> { server(srv, "gamemode spectator " + sp.getName().getString()); tp(sp, lv, rel(-20, -40, -20), 0, 0); })
                .cam((t, u) -> {
                    double e = ease(u);
                    if (SPAWN) return new Pose(lerp(city(4, 5, 21), city(30, 85, 230), e), lerp(city(0, 14, -40), city(0, 4, -20), e), (float) (60 + 10 * e));
                    return new Pose(lerp(rel(0, 12, 20), rel(10, 70, 210), e), lerp(rel(0, 18, -60), rel(-10, 10, -40), e), (float) (60 + 10 * e));
                }));
    }
}
