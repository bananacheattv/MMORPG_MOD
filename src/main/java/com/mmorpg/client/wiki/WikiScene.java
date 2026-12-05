package com.mmorpg.client.wiki;

import com.mmorpg.MMORPG;
import com.mmorpg.client.ui.Ui;
import com.mojang.blaze3d.platform.Lighting;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.navigation.ScreenRectangle;
import net.minecraft.client.gui.render.pip.PictureInPictureRenderer;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.state.EntityRenderState;
import net.minecraft.client.renderer.item.ItemStackRenderState;
import net.minecraft.client.renderer.state.gui.pip.PictureInPictureRenderState;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.RegisterPictureInPictureRenderersEvent;

import java.util.*;

/**
 * Diorama 3D isolé du wiki : chaque page a sa propre petite scène qui joue la mécanique expliquée
 * (vrais modèles, PNJ, mobs, montures), en trois étapes animées. Rien n'est ajouté au monde.
 */
@EventBusSubscriber(modid = MMORPG.MODID, value = Dist.CLIENT)
public final class WikiScene {
    public record Piece(ItemStackRenderState item, double x, double y, double z, float size, float yaw, int glow) {}
    public record Actor(EntityRenderState state, double x, double y, double z, float scale) {}
    public record State(List<Piece> pieces, List<Actor> actors,
                        float yaw, float pitch, int x0, int y0, int x1, int y1, float scale) implements PictureInPictureRenderState {
        @Override public ScreenRectangle scissorArea() { return new ScreenRectangle(x0,y0,x1-x0,y1-y0); }
        @Override public ScreenRectangle bounds() { return scissorArea(); }
    }

    /** Les objets « posés » sont rendus à mi-taille par le jeu : on les agrandit pour qu'ils se lisent. */
    private static final float ITEM = 1.8f;
    private final Map<String, ItemStackRenderState> models = new HashMap<>();
    private final Map<String, Entity> entities = new HashMap<>();
    private net.minecraft.client.multiplayer.ClientLevel world;

    /** Libère les modèles et les acteurs : tout est reconstruit à la demande à la prochaine page illustrée. */
    public void release() { models.clear(); entities.clear(); world = null; }

    private ItemStackRenderState model(String id, boolean block) {
        return models.computeIfAbsent(id + block, ignored -> {
            var item = com.mmorpg.crafting.ForgeRecipes.resolveItem(id);
            if (item == net.minecraft.world.item.Items.AIR) item = net.minecraft.world.item.Items.AMETHYST_SHARD;
            var state = new ItemStackRenderState(); var mc = Minecraft.getInstance();
            mc.getItemModelResolver().updateForTopItem(state, new ItemStack(item), block ? ItemDisplayContext.NONE : ItemDisplayContext.FIXED, mc.level, mc.player, 0);
            return state;
        });
    }

    /** Entité de démonstration, une par emplacement : « npc:3 » = PNJ apparence 3, « mascot », sinon identifiant de type. */
    private Entity entity(String key, int slot) {
        return entities.computeIfAbsent(key + "#" + slot, ignored -> {
            var mc = Minecraft.getInstance();
            Entity e;
            try {
                if (key.startsWith("npc:")) {
                    var npc = new com.mmorpg.entity.NpcEntity(com.mmorpg.registry.ModEntities.NPC.get(), world);
                    npc.setup(com.mmorpg.entity.NpcEntity.Role.MUET, "", Integer.parseInt(key.substring(4)), "");
                    e = npc;
                } else if (key.equals("mascot")) {
                    var m = new com.mmorpg.entity.MascotEntity(com.mmorpg.registry.ModEntities.MASCOT.get(), world);
                    m.setOwnerId(mc.player.getId()); e = m;
                } else {
                    var type = net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE.getValue(net.minecraft.resources.Identifier.parse(key));
                    e = type == null ? null : type.create(world, net.minecraft.world.entity.EntitySpawnReason.COMMAND);
                }
            } catch (RuntimeException ex) { e = null; }
            if (e != null) e.setId(-160100 - entities.size());
            return e;
        });
    }

    /**
     * Petit langage de mise en scène. Repère « vu de face » : X vers la droite de l'écran, Y vers le haut,
     * Z vers le spectateur ; le sol fait 7 × 5 cases (X -3..3, Z -2..2), surface à Y = 0.
     */
    private final class Stage {
        final List<Piece> pieces = new ArrayList<>();
        final List<Actor> actors = new ArrayList<>();
        final float p; int slot;
        Stage(float p) { this.p = p; }
        /** Bloc posé : (X, Z) = centre de la case, Y = hauteur de sa base. */
        void block(String id, double x, double y, double z, float size) { pieces.add(new Piece(model(id, true), -x, y + .5 * size, -z, size, 0, 0)); }
        void block(String id, double x, double y, double z) { block(id, x, y, z, 1); }
        /** Objet flottant centré en (X, Y, Z) ; il tourne doucement sur lui-même. */
        void item(String id, double x, double y, double z, float size) { pieces.add(new Piece(model(id, false), -x, y, -z, size * ITEM, p * 360, 0)); }
        void itemFixed(String id, double x, double y, double z, float size, float yaw) { pieces.add(new Piece(model(id, false), -x, y, -z, size * ITEM, yaw, 0)); }
        /** Objet qui saute de A à B en arc pendant la fraction [a, b] de l'étape (caché avant, posé en B après). */
        void fly(String id, double ax, double ay, double az, double bx, double by, double bz, float a, float b, float size, boolean keep) {
            if (p < a) return; float f = ease(t(a, b)); if (f >= 1 && !keep) return;
            item(id, lerp(ax, bx, f), lerp(ay, by, f) + Math.sin(f * Math.PI) * 1.2, lerp(az, bz, f), size);
        }
        /** Étincelles en couronne autour d'un point. */
        void sparkle(double x, double y, double z, double r) {
            for (int k = 0; k < 5; k++) { double a = p * Math.PI * 4 + k * Math.PI * 2 / 5;
                pieces.add(new Piece(model("minecraft:glowstone_dust", false), -(x + Math.cos(a) * r), y + Math.sin(a * 1.5) * .25, -(z + Math.sin(a) * r), .55f, (float) Math.toDegrees(a), 0)); }
        }
        /** Personnage : regarde vers (lx, lz) ; s'il se déplace, ses jambes marchent ; held = objet en main ou null. */
        void actor(String key, double x, double z, double y, double lx, double lz, float scale, String held, boolean walking) {
            if (scale <= .02f) { slot++; return; }
            Entity e = entity(key, slot++); if (e == null) return;
            float yaw = (float) Math.toDegrees(Math.atan2(lx - x, -(lz - z)));
            e.tickCount = (int) (p * 120);
            e.setYRot(yaw); e.yRotO = yaw; e.setXRot(0);
            if (e instanceof LivingEntity le) {
                le.yBodyRot = le.yBodyRotO = le.yHeadRot = le.yHeadRotO = yaw;
                le.setItemSlot(EquipmentSlot.MAINHAND, held == null ? ItemStack.EMPTY : new ItemStack(com.mmorpg.crafting.ForgeRecipes.resolveItem(held)));
                le.walkAnimation.stop();
                if (walking) le.walkAnimation.update(1f, 1f, p * 40f);
            }
            try {
                var st = Minecraft.getInstance().getEntityRenderDispatcher().getRenderer(e).createRenderState(e, 1);
                st.shadowPieces.clear(); st.lightCoords = 0xF000F0; st.nameTag = null;
                actors.add(new Actor(st, -x, y, -z, scale));
            } catch (RuntimeException ignored) { }
        }
        void actor(String key, double x, double z, double lx, double lz, String held) { actor(key, x, z, 0, lx, lz, 1, held, false); }
        void actor(String key, double x, double z, double lx, double lz, String held, boolean walking) { actor(key, x, z, 0, lx, lz, 1, held, walking); }
        float t(float a, float b) { return Math.clamp((p - a) / (b - a), 0f, 1f); }
    }
    private static float ease(float f) { return f * f * (3 - 2 * f); }
    private static double lerp(double a, double b, float f) { return a + (b - a) * f; }

    public void draw(GuiGraphicsExtractor g, String page, WikiStories.Story story, int step, float progress, float yaw, float pitch, float zoom, int x, int y, int w, int h) {
        var mc = Minecraft.getInstance(); if (mc.level == null || mc.player == null) return;
        if (world != mc.level) { world = mc.level; models.clear(); entities.clear(); }
        var s = new Stage(progress);
        String floor = switch (story.theme()) { case "mine" -> "minecraft:deepslate_tiles"; case "arena" -> "minecraft:polished_blackstone_bricks";
            case "water" -> "minecraft:mud_bricks"; case "guild" -> "minecraft:moss_block"; case "market" -> "minecraft:spruce_planks"; default -> "minecraft:polished_deepslate"; };
        for (int bx = -3; bx <= 3; bx++) for (int bz = -2; bz <= 2; bz++) {
            boolean water = story.theme().equals("water") && bz >= 0;
            s.pieces.add(new Piece(model(water ? "minecraft:light_blue_stained_glass" : (bx + bz) % 2 == 0 ? floor : "minecraft:stone_bricks", true), -bx, -.5, bz, 1, 0, 0));
        }
        build(page, step, s);
        float ui = Ui.renderScale;
        g.submitPictureInPictureRenderState(new State(List.copyOf(s.pieces), List.copyOf(s.actors), yaw + 35, pitch + 25,
                Math.round(x * ui), Math.round(y * ui), Math.round((x + w) * ui), Math.round((y + h) * ui), Math.min(w / 8f, h / 4.7f) * zoom * ui));
    }

    /** Mise en scène de chaque page : trois étapes qui montrent le geste expliqué dans la légende. */
    private void build(String page, int step, Stage s) {
        float p = s.p;
        final String HERO = "npc:4";
        switch (page) {
            case "premiers-pas" -> {
                s.block("minecraft:lectern", 2.2, 0, -1.4);
                double hx = step == 0 ? lerp(-2.6, -.6, s.t(0, .7f)) : -.6;
                s.actor("mascot", 1.3, -.4, 0, hx, .3, .8f, null, false);
                s.actor(HERO, hx, .3, 0, 1.3, -.4, 1, null, step == 0 && p < .7f);
                if (step == 0 && p > .7f) s.item("minecraft:writable_book", 1.3, 2.1, -.4, .7f);          // « ! » : Flammèche a une mission
                if (step == 1) { s.fly("mmorpg:cle_quete", 1.3, 1.6, -.4, -.6, 2.3, .3, 0, .5f, .7f, true); if (p > .5f) s.sparkle(-.6, 2.3, .3, .5); }
                if (step == 2) for (int i = 0; i < 3; i++) s.fly("mmorpg:piece_or", 1.3, 1.4, -.4, -.6, 1.2, .3, i * .15f, .45f + i * .15f, .6f, false);
                if (step == 2 && p > .8f) s.sparkle(-.6, 1.3, .3, .6);
            }
            case "forge" -> {
                s.block("mmorpg:forge_arcanique", .6, 0, -1, 1.2f);
                if (step == 0) {
                    s.actor(HERO, -1.8, .6, .6, -1, null);
                    String[] mats = {"mmorpg:ferraille_gobeline", "mmorpg:lingot_argentite", "mmorpg:parchemin_forge_1"};
                    for (int i = 0; i < 3; i++) if (p > i * .25f) s.item(mats[i], -2.4 + i * .9, .4 + Math.max(0, 2.5 - (p - i * .25f) * 10), 1.4, .7f);
                } else if (step == 1) {
                    s.actor(HERO, -.6, .3, .6, -1, null);
                    s.fly("mmorpg:ferraille_gobeline", -.6, 1.2, .3, .6, 1.5, -1, 0, .35f, .6f, false);
                    s.fly("mmorpg:lingot_argentite", -.6, 1.2, .3, .6, 1.5, -1, .2f, .55f, .6f, false);
                    if (p > .4f) s.sparkle(.6, 1.6, -1, .7);
                } else {
                    s.actor(HERO, -.6, .3, .6, -1, p > .75f ? "mmorpg:epee_recrue" : null);
                    if (p < .75f) s.item("mmorpg:epee_recrue", .6, 1.4 + s.t(0, .4f) * 1.0, -1, 1.1f);
                    if (p < .75f) s.sparkle(.6, 2.2, -1, .6);
                }
            }
            case "classes", "catalogue-competences" -> {
                String[] weapons = {"mmorpg:epee_recrue", "mmorpg:baton_apprenti", "mmorpg:arc_chasseur"};
                for (int i = 0; i < 3; i++) {
                    double mx = -2 + i * 2;
                    s.block("minecraft:chiseled_stone_bricks", mx, 0, -1.2);
                    s.actor("npc:" + (i + 1), mx, -1.2, 1, mx, 2, 1, weapons[i], false);
                }
                double hx = step == 0 ? lerp(-2.6, 2.4, s.t(0, 1)) : 0;
                int focus = step == 0 ? (int) Math.min(2, (hx + 3) / 2) : step == 1 ? Math.min(2, (int) (p * 3)) : 1;
                s.actor(HERO, hx, 1.1, -2 + focus * 2, -1.2, step == 2 && p > .6f ? weapons[1] : null, step == 0);
                if (step >= 1 && !(step == 2 && p > .6f)) s.item(weapons[focus], -2 + focus * 2, 3.5 + Math.sin(p * 12) * .1, -1.2, .8f);
                if (step == 1) s.sparkle(-2 + focus * 2, 2.6, -1.2, .7);
                if (page.equals("catalogue-competences") && step >= 1) {
                    String[] spells = {"minecraft:blaze_powder", "minecraft:snowball", "minecraft:glowstone_dust", "minecraft:ender_pearl"};
                    for (int k = 0; k < 4; k++) {
                        double sx = -1.2 + k * .8;
                        if (step == 1) { double a = p * Math.PI * 2 + k * Math.PI / 2; s.item(spells[k], Math.cos(a) * 1.1, 1.4 + Math.sin(a) * .2, 1.1 + Math.sin(a) * .6, .45f); }
                        else { s.block("minecraft:black_stained_glass", sx, 0, 1.8, .7f); if (p > k * .2f) s.item(spells[k], sx, 1.05, 1.8, .55f); }
                    }
                }
            }
            case "competences" -> {
                s.actor(HERO, -2, 0, 2, 0, "mmorpg:baton_apprenti");
                s.actor("mmorpg:mannequin_entrainement", 2, 0, -2, 0, null);
                String[] bar = {"minecraft:blaze_powder", "mmorpg:potion_mana_mineure", "minecraft:snowball"};
                for (int k = 0; k < 3; k++) s.block("minecraft:black_stained_glass", -.9 + k * .9, 0, 1.6, .7f);
                if (step == 0) { s.item("minecraft:blaze_powder", -2, 2.6, 0, .7f); s.sparkle(-2, 2.6, 0, .45); }
                if (step == 1) { s.fly("minecraft:blaze_powder", -2, 2.4, 0, -.9, 1.05, 1.6, 0, .5f, .55f, true);
                    s.fly("mmorpg:potion_mana_mineure", -2, 2.4, 0, 0, 1.05, 1.6, .3f, .8f, .55f, true); }
                if (step == 2) {
                    for (int k = 0; k < 2; k++) s.item(bar[k], -.9 + k * .9, 1.05, 1.6, .55f);
                    float f = s.t(0, .45f);
                    if (p < .45f) s.item("minecraft:fire_charge", lerp(-1.5, 1.8, f), 1.4, 0, .6f);
                    else { s.sparkle(2, 1.3, 0, .5); s.itemFixed("minecraft:clock", -.9, 1.9, 1.6, .5f, 0); }   // recharge
                }
            }
            case "combat", "recompenses-pvp" -> {
                boolean pvp = page.equals("recompenses-pvp");
                if (pvp && step >= 1) {
                    s.block("minecraft:chest", 2.2, 0, -1.3);
                    s.actor("npc:6", 1.4, -1.3, -2, 1, null);
                    double hx = step == 1 ? lerp(-2.6, -.6, s.t(0, .7f)) : -.6;
                    s.actor(HERO, hx, .6, 1.4, -1.3, null, step == 1 && p < .7f);
                    if (step == 1 && p > .7f) { s.item("mmorpg:masse_garde", 1.4, 2.6, -1.3, .7f); s.item("mmorpg:apprenti_plastron", 2.2, 1.7, -1.3, .7f); }
                    if (step == 2) { for (int i = 0; i < 3; i++) s.fly("mmorpg:piece_or", -.6, 1.3, .6, 1.4, 1.3, -1.3, i * .1f, .3f + i * .1f, .5f, false);
                        s.fly("mmorpg:masse_garde", 1.4, 1.5, -1.3, -.6, 1.4, .6, .55f, .9f, .9f, true); }
                    break;
                }
                double lunge = step == 1 ? Math.max(0, Math.sin(p * Math.PI * 6)) * .7 : 0;
                double foe = step == 1 ? 1.2 + s.t(.6f, 1) * .8 : 1.2;
                s.actor(HERO, -1.2 + lunge, 0, 0, 2, 0, 1, pvp ? "mmorpg:masse_garde" : "mmorpg:epee_recrue", step == 1);
                float foeScale = step == 2 ? 1 - s.t(0, .25f) : 1;
                s.actor(pvp ? "npc:2" : "mmorpg:gobelin", foe, 0, 0, -2, 0, foeScale, pvp ? "mmorpg:epee_recrue" : null, false);
                if (step == 0) s.item("mmorpg:potion_soin_mineure", -2.2, .5, 1.2, .5f);
                if (step == 1 && Math.sin(p * Math.PI * 6) > .7) s.sparkle(foe - .3, 1.3, 0, .4);
                if (step == 2) { s.fly("mmorpg:piece_or", 1.2, .6, 0, -1.2, 1.2, 0, .25f, .6f, .55f, false);
                    s.fly(pvp ? "minecraft:amethyst_shard" : "mmorpg:ferraille_gobeline", 1.2, .6, 0, -1.2, 1.2, 0, .4f, .8f, .55f, false); }
            }
            case "inventaire" -> {
                s.actor(HERO, -1.6, -.2, 2, 1, null);
                String[] gear = {"mmorpg:apprenti_casque", "mmorpg:apprenti_plastron", "mmorpg:epee_recrue", "mmorpg:apprenti_bottes"};
                for (int k = 0; k < 3; k++) s.block("minecraft:black_stained_glass", .6 + k * .9, 0, 1.3, .7f);
                if (step == 0) for (int k = 0; k < 4; k++) { double a = p * Math.PI * 2 + k * Math.PI / 2; s.item(gear[k], -1.6 + Math.cos(a) * .9, 1.2 + Math.sin(a * 2) * .15, -.2 + Math.sin(a) * .9, .55f); }
                if (step == 1) for (int k = 0; k < 3; k++) s.fly("mmorpg:sac_a_dos_" + k, -1.6, 1.4, -.2, .6 + k * .9, 1.05, 1.3, k * .2f, .4f + k * .2f, .6f, true);
                if (step == 2) {
                    for (int k = 0; k < 3; k++) s.item("mmorpg:sac_a_dos_" + k, .6 + k * .9, 1.05, 1.3, .6f);
                    String[] loot = {"mmorpg:potion_soin_mineure", "mmorpg:ferraille_gobeline", "mmorpg:piece_or"};
                    for (int k = 0; k < 3; k++) s.fly(loot[k], -1.6, 1.4, -.2, .6 + k * .9, 1.05, 1.3, k * .25f, .3f + k * .25f, .5f, false);
                }
            }
            case "quetes-hebdomadaires" -> {
                for (int bx = -1; bx <= 1; bx++) for (int by = 0; by < 2; by++) s.block("minecraft:dark_oak_planks", bx, by, -1.8);
                for (int k = 0; k < 3; k++) if (!(step >= 1 && k == 1 && p > .1f)) s.itemFixed("minecraft:paper", -.8 + k * .8, 1.2, -1.2, .6f, 0);
                double hx = step == 0 ? lerp(-2.6, 0, s.t(0, .7f)) : 0;
                s.actor(HERO, hx, .9, 0, -1.8, null, step == 0 && p < .7f);
                if (step == 1) { s.fly("minecraft:paper", 0, 1.2, -1.2, 0, 2.4, .9, .1f, .5f, .6f, true); if (p > .5f) s.sparkle(0, 2.4, .9, .5); }
                if (step == 2) { s.fly("minecraft:gold_ingot", 0, 1.2, -1.2, 0, 1.3, .9, 0, .5f, .6f, false); s.fly("minecraft:experience_bottle", 0, 1.2, -1.2, 0, 1.3, .9, .3f, .8f, .6f, false); }
            }
            case "donjons" -> {
                for (int a = -1; a <= 1; a++) for (int b = 0; b <= 3; b++) if (Math.abs(a) == 1 || b == 3) s.block("minecraft:crying_obsidian", 1.6 + a, b, -1.6);
                for (int b = 0; b < 3; b++) s.block("minecraft:purple_stained_glass", 1.6, b, -1.6, .95f);
                if (step < 2) for (int k = 0; k < 3; k++) {
                    double sx = -2.4 + k * .7, sz = .4 - k * .5;
                    float f = step == 1 ? s.t(k * .2f, .5f + k * .2f) : 0;
                    s.actor(k == 0 ? HERO : "npc:" + (k + 1), lerp(sx, 1.6, f), lerp(sz, -1.6, f), 0, 1.6, -1.6, 1 - Math.max(0, (f - .8f) * 5), k == 0 ? "mmorpg:epee_recrue" : null, step == 1 && f > 0 && f < 1);
                }
                if (step == 0) { s.item("mmorpg:potion_soin_mineure", -2.4, 2.3, .4, .5f); s.sparkle(-1.7, 2.4, -.1, .8); }
                if (step == 2) {
                    float boss = 1 - s.t(.45f, .6f);
                    s.actor("mmorpg:roi_gobelin", 1.2, .2, 0, -2, .4, 1.3f * boss, null, false);
                    for (int k = 0; k < 3; k++) s.actor(k == 0 ? HERO : "npc:" + (k + 1), -1.8 + Math.max(0, Math.sin(p * 18 + k)) * .4 * boss, -.6 + k * .6, 0, 1.2, .2, 1, k == 0 ? "mmorpg:epee_recrue" : null, false);
                    if (p > .6f) { s.block("mmorpg:caisse_epique_bloc", 1.2, 0, .2, .9f); s.item("mmorpg:excalibur_celeste", 1.2, 1.4 + s.t(.6f, 1) * .8, .2, .9f); s.sparkle(1.2, 1.9, .2, .6); }
                }
            }
            case "arenes" -> {
                for (int bz = -2; bz <= 2; bz++) { s.block("minecraft:blue_concrete", -3, -.02, bz, 1); s.block("minecraft:red_concrete", 3, -.02, bz, 1); }
                boolean captured = step == 2 && p > .55f;
                s.block(captured ? "minecraft:blue_concrete" : "minecraft:white_concrete", 0, 0, 0, .9f);
                s.block("minecraft:amethyst_block", 0, .9, 0, .7f);
                if (step == 0) { s.block("minecraft:lectern", -2, 0, -1.5); s.actor(HERO, -2, -.4, -2, -1.5, null);
                    s.fly("minecraft:paper", -2, 1.4, -1.5, -2, 2.4, -.4, .2f, .6f, .5f, true); }
                else {
                    float in = step == 1 ? s.t(0, .4f) : 1, run = step == 2 ? s.t(0, .5f) : 0;
                    for (int k = 0; k < 2; k++) {
                        double bz = -1 + k * 2;
                        s.actor(k == 0 ? HERO : "npc:2", lerp(-2.6, -1, run), bz, 0, 0, 0, in, "mmorpg:epee_recrue", run > 0 && run < 1);
                        s.actor("npc:" + (5 + k), lerp(2.6, 2.2, run), bz, 0, 0, 0, in, "mmorpg:epee_recrue", false);
                    }
                    if (step == 1) s.item("minecraft:paper", -2.6, 2.6, -1, .5f);
                    if (captured) { s.sparkle(0, 2.1, 0, .8); s.item("mmorpg:piece_or", 0, 2.9, 0, .6f); }
                }
            }
            case "metiers" -> {
                s.block("mmorpg:minerai_argentite", 2, 0, -1.2); s.block("minecraft:deepslate", 2, 1, -1.2);
                boolean mined = step == 1 && p > .55f;
                s.block(mined ? "minecraft:deepslate" : "minecraft:diamond_ore", 1, 0, -1.2, mined ? .02f : 1);
                if (step == 2) s.block("mmorpg:forge_arcanique", -2.2, 0, -1.2, 1.1f);
                double hx = step == 2 ? -1 : step == 1 ? 0.1 : -1.5;
                s.actor(HERO, hx, -.1, step == 2 ? -2.2 : 1, -1.2, step == 0 && p < .4f ? null : "mmorpg:pioche_debutant", false);
                if (step == 0) s.fly("mmorpg:pioche_debutant", -2.6, 2.4, 1.2, -1.5, 1.3, -.1, 0, .4f, .7f, false);
                if (step == 1) { if (!mined && Math.sin(p * 40) > .3) s.sparkle(1, .6, -1.2, .4);
                    if (mined) s.item("mmorpg:ferraille_gobeline", 1, .4 + Math.abs(Math.sin(p * 20)) * .3, -.6, .55f); }
                if (step == 2) { s.fly("mmorpg:ferraille_gobeline", -1, 1.3, -.1, -2.2, 1.5, -1.2, 0, .4f, .55f, false);
                    if (p > .45f) { s.item("mmorpg:epee_recrue", -2.2, 1.6 + s.t(.45f, 1) * .7, -1.2, .8f); s.sparkle(-2.2, 2, -1.2, .5); } }
            }
            case "peche" -> {
                s.block("minecraft:spruce_slab", -1, 0, -1, 1); s.block("minecraft:spruce_slab", 0, 0, -1, 1);
                s.actor(HERO, -.5, -1.1, .5, 0, .5, 1, "minecraft:fishing_rod", false);
                double by = step == 1 && p > .7f ? -.15 : .05 + Math.sin(p * 20) * .05;
                if (step >= 1) s.item("minecraft:red_dye", .9, by, 1.2, .35f);                                  // flotteur
                if (step == 1 && p > .7f) s.sparkle(.9, .1, 1.2, .35);
                if (step == 0) s.fly("minecraft:fishing_rod", -2.6, 2.2, -1.5, -.5, 1.4, -1.1, 0, .4f, .7f, false);
                if (step == 2) { s.fly("mmorpg:truite_arc_en_ciel", .9, 0, 1.2, -.5, 1.3, -1.1, 0, .5f, .7f, false);
                    s.fly("mmorpg:carpe_doree", .9, 0, 1.2, -.5, 1.3, -1.1, .4f, .9f, .7f, false); }
            }
            case "economie" -> {
                s.block("minecraft:barrel", 1.4, 0, -1.4); s.block("minecraft:chest", 2.4, 0, -1.4);
                s.actor("npc:7", 1.9, -.5, -1, 1, null);
                if (step == 0) { s.actor("mmorpg:gobelin", -1, .4, 0, -2, .4, 1 - s.t(0, .2f), null, false); s.actor(HERO, -2.2, .4, -1, .4, "mmorpg:epee_recrue");
                    for (int i = 0; i < 4; i++) s.fly("mmorpg:piece_or", -1, .5, .4, -2.6 + i * .25, .15, 1.3, .2f + i * .12f, .45f + i * .12f, .45f, true); }
                if (step == 1) { s.actor(HERO, lerp(-2.2, .4, s.t(0, .6f)), .6, 1.9, -.5, null, p < .6f);
                    s.item("mmorpg:ferraille_gobeline", 1.4, 1.6, -1.4, .55f); s.item("mmorpg:piece_or", 1.4, 2.2, -1.4, .4f);
                    s.item("mmorpg:potion_soin_mineure", 2.4, 1.6, -1.4, .55f); s.item("minecraft:emerald", 2.4, 2.2, -1.4, .4f); }
                if (step == 2) { s.actor(HERO, .4, .6, 1.9, -.5, null);
                    s.fly("mmorpg:ferraille_gobeline", .4, 1.3, .6, 1.9, 1.6, -.5, 0, .4f, .55f, false);
                    for (int i = 0; i < 3; i++) s.fly("mmorpg:piece_or", 1.9, 1.6, -.5, .4, 1.2, .6, .45f + i * .1f, .75f + i * .1f, .5f, false); }
            }
            case "echanges" -> {
                s.actor(HERO, -1.6, 0, 2, 0, null);
                s.actor("npc:3", 1.6, 0, -2, 0, null);
                s.block("minecraft:black_stained_glass", -.6, 0, 1.2, .7f); s.block("minecraft:black_stained_glass", .6, 0, 1.2, .7f);
                if (step == 0) { s.fly("minecraft:paper", -1.6, 1.6, 0, 1.6, 2.4, 0, 0, .6f, .5f, true); if (p > .6f) s.sparkle(1.6, 2.4, 0, .4); }
                if (step == 1) { s.fly("mmorpg:epee_recrue", -1.6, 1.3, 0, -.6, 1.05, 1.2, 0, .4f, .6f, true); s.fly("minecraft:emerald", 1.6, 1.3, 0, .6, 1.05, 1.2, .3f, .7f, .6f, true); }
                if (step == 2) {
                    if (p < .3f) { s.item("mmorpg:epee_recrue", -.6, 1.05, 1.2, .6f); s.item("minecraft:emerald", .6, 1.05, 1.2, .6f);
                        s.itemFixed("minecraft:lime_dye", -.6, 1.8, 1.2, .4f, 0); s.itemFixed("minecraft:lime_dye", .6, 1.8, 1.2, .4f, 0); }
                    s.fly("mmorpg:epee_recrue", -.6, 1.05, 1.2, 1.6, 1.3, 0, .3f, .8f, .6f, false);
                    s.fly("minecraft:emerald", .6, 1.05, 1.2, -1.6, 1.3, 0, .3f, .8f, .6f, false);
                }
            }
            case "guildes-groupes" -> {
                s.block("minecraft:white_banner", 0, 0, -1.6);
                for (int k = 0; k < 3; k++) {
                    double ax = -1.6 + k * 1.6, az = .9;
                    float f = step == 0 ? s.t(k * .15f, .5f + k * .15f) : 1;
                    s.actor(k == 0 ? HERO : "npc:" + (k + 1), lerp(ax * 1.8, ax, f), lerp(1.8, az, f), 0, 0, -1.6, 1, null, f > 0 && f < 1);
                    if (step == 2) s.item("minecraft:glowstone_dust", ax + Math.cos(p * 9 + k) * .5, 1 + Math.sin(p * 9 + k) * .2, az + Math.sin(p * 9 + k) * .5, .35f);
                }
                if (step == 1) { s.block("minecraft:chest", -2.2, 0, -1.5);
                    for (int k = 0; k < 3; k++) s.fly("minecraft:gold_ingot", -1.6 + k * 1.6, 1.4, .9, -2.2, 1.1, -1.5, k * .15f, .4f + k * .15f, .5f, false);
                    float grow = s.t(.4f, 1); s.block("minecraft:oak_log", 2.2, 0, -1.4, Math.max(.02f, grow)); s.block("minecraft:oak_leaves", 2.2, grow, -1.4, Math.max(.02f, 1.6f * grow)); }
                if (step == 2) { s.block("minecraft:beacon", 0, 0, -.4, .8f); s.sparkle(0, 1.2, -.4, .5); }
            }
            case "coffres-boutique" -> {
                String[] chests = {"mmorpg:caisse_commune_bloc", "mmorpg:caisse_epique_bloc", "mmorpg:caisse_legendaire_bloc"};
                for (int k = 0; k < 3; k++) {
                    double wob = step == 1 && k == 1 && p > .45f ? Math.sin(p * 50) * .06 : 0;
                    if (!(step == 2 && k == 1 && p > .1f)) s.block(chests[k], -1.6 + k * 1.6 + wob, 0, -1, .5f);
                }
                s.actor(HERO, 0, 1.4, 0, -1, step == 1 && p < .2f ? "mmorpg:cle_epique" : null);
                if (step == 0) for (int k = 0; k < 3; k++) { s.item(new String[]{"mmorpg:potion_soin_mineure", "mmorpg:baton_archimage", "mmorpg:excalibur_celeste"}[k], -1.6 + k * 1.6, 1.6 + Math.sin(p * 8 + k) * .1, -1, .6f); }
                if (step == 1) s.fly("mmorpg:cle_epique", 0, 1.3, 1.4, 0, 1.1, -1, .2f, .45f, .6f, false);
                if (step == 2) { s.item("mmorpg:baton_archimage", 0, .6 + s.t(.1f, .6f) * 1.6, -1, .9f); s.sparkle(0, 1.6, -1, .7); }
            }
            case "montures-cosmetiques" -> {
                if (step == 0) { s.actor(HERO, -1.2, .3, 1, -.4, null); s.item("mmorpg:sceau_sanglier", 1, 1.2 + Math.sin(p * 8) * .1, -.4, .8f * (1 - s.t(.6f, 1)));
                    if (p > .6f) s.sparkle(1, 1.2, -.4, .6); }
                if (step == 1) { s.actor(HERO, -1.8, .6, 1, -.4, null); s.actor("mmorpg:monture_sanglier", 1, -.4, 0, -2, .6, .5f * ease(s.t(.1f, .6f)), null, false);
                    if (p < .7f) s.sparkle(1, .8, -.4, 1); }
                if (step == 2) { double mx = lerp(-2.2, 2.2, s.t(0, 1));
                    s.actor("mmorpg:monture_sanglier", mx, 0, 0, mx + 2, 0, .5f, null, true);
                    s.actor(HERO, mx, 0, .75, mx + 2, 0, 1, null, false); }
            }
            case "succes-titres" -> {
                String[] spots = {"minecraft:diamond_ore", "minecraft:light_blue_stained_glass", "minecraft:hay_block"};
                for (int k = 0; k < 3; k++) {
                    s.block(spots[k], -2 + k * 2, 0, -1.4, .8f);
                    boolean lit = step == 1 ? p > .2f + k * .25f : step == 2;
                    s.block(lit ? "minecraft:gold_block" : "minecraft:stone", -2 + k * 2, 0, 1.6, .5f);
                    if (step == 1 && lit) s.sparkle(-2 + k * 2, .8, 1.6, .3);
                }
                double hx = step == 0 ? lerp(-2.4, 2.2, s.t(0, 1)) : 0;
                s.actor(HERO, hx, -.3, hx + (step == 0 ? 2 : 0), step == 0 ? -.3 : 2, null);
                if (step == 2) { s.item("minecraft:name_tag", 0, 2.4 + s.t(0, .5f) * .2, -.3, .7f); s.sparkle(0, 2.5, -.3, .5); }
            }
            case "catalogue-armes" -> {
                String[] w = {"mmorpg:epee_recrue", "mmorpg:baton_archimage", "mmorpg:excalibur_celeste"};
                String[] base = {"minecraft:cobblestone", "minecraft:gold_block", "minecraft:amethyst_block"};
                for (int k = 0; k < 3; k++) {
                    double wx = -2 + k * 2; boolean cur = k == step;
                    s.block(base[k], wx, 0, -.4, .9f);
                    s.item(w[k], wx, 1.6 + (cur ? Math.sin(p * 8) * .15 + .2 : 0), -.4, cur ? 1.3f : .7f + k * .1f);
                    if (cur) s.sparkle(wx, 1.8, -.4, .6);
                }
                s.actor(HERO, -2 + step * 2, 1.6, -2 + step * 2, -.4, null);
            }
            case "commandes-aide" -> {
                s.actor(HERO, -1.8, .6, 0, 0, null);
                if (step == 0) { s.block("minecraft:lectern", .4, 0, -1); s.item("minecraft:book", .4, 1.7, -1, .7f); s.sparkle(.4, 1.7, -1, .5); }
                if (step == 1) {                                                                       // éléments d'interface qu'on déplace
                    double a = Math.sin(p * Math.PI * 2);
                    s.block("minecraft:purple_stained_glass", .2 + a * .8, 1.2, -1.2, .7f);
                    s.block("minecraft:yellow_stained_glass", 1.6, .6 + Math.max(0, a) * .8, -1, .5f + (float) Math.abs(a) * .3f);
                    s.block("minecraft:light_blue_stained_glass", -.2, .1, -1, .5f * (p < .7f ? 1 : 0.02f));
                }
                if (step == 2) { s.fly("minecraft:map", 1.6, 1.4, -1, -1.8, 2.4, .6, 0, .45f, .6f, true); s.fly("minecraft:compass", 1.6, 1.4, -1, -1.2, 2.4, .6, .3f, .75f, .5f, true); }
            }
            default -> s.actor(HERO, 0, 0, 0, 2, null);
        }
    }

    @SubscribeEvent public static void register(RegisterPictureInPictureRenderersEvent e) { e.register(State.class, Renderer::new); }
    public static final class Renderer extends PictureInPictureRenderer<State> {
        @Override public Class<State> getRenderStateClass() { return State.class; }
        @Override protected String getTextureLabel() { return "aeloria_wiki"; }
        @Override protected float getTranslateY(int h, int scale) { return h * .68f; }
        @Override protected void renderToTexture(State s, PoseStack p, SubmitNodeCollector out) {
            var mc = Minecraft.getInstance(); mc.gameRenderer.lighting().setupFor(Lighting.Entry.ENTITY_IN_UI);
            p.rotateDegrees(Axis.ZP, 180); p.rotateDegrees(Axis.XP, -s.pitch()); p.rotateDegrees(Axis.YP, s.yaw());
            for (var part : s.pieces()) { p.pushPose(); p.translate(part.x(), part.y(), part.z()); p.rotateDegrees(Axis.YP, part.yaw()); p.scale(part.size(), part.size(), part.size()); part.item().submit(p, out, 0xF000F0, OverlayTexture.NO_OVERLAY, part.glow()); p.popPose(); }
            for (var a : s.actors()) {
                p.pushPose(); p.translate(a.x(), a.y(), a.z()); p.scale(a.scale(), a.scale(), a.scale());
                mc.getEntityRenderDispatcher().submit(a.state(), new CameraRenderState(), 0, 0, 0, p, out); p.popPose();
            }
        }
    }
}
