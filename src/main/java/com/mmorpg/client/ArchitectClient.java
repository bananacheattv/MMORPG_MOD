package com.mmorpg.client;

import com.mmorpg.MMORPG;
import com.mmorpg.client.ui.Ui;
import com.mmorpg.network.Payloads;
import com.mmorpg.registry.ModItems;
import com.mmorpg.server.ArchitectTool;
import com.mojang.blaze3d.platform.InputConstants;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.commands.arguments.blocks.BlockStateParser;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.InputEvent;
import net.neoforged.neoforge.client.event.RegisterGuiLayersEvent;
import net.neoforged.neoforge.client.event.SubmitCustomGeometryEvent;

import java.util.HashMap;
import java.util.Map;

/**
 * Cote client de l'atelier d'architecte : clics de la baguette a longue portee, molette (taille / outil),
 * apercu 3D (selection, pinceau, collage) et petit panneau d'etat. Le serveur fait et verifie toutes les modifications.
 */
@EventBusSubscriber(modid = MMORPG.MODID, value = Dist.CLIENT)
public final class ArchitectClient {
    public enum Tool {
        SELECTION("Sélection", 0xFF62D8FF, "Clic gauche : coin 1 · Clic droit : coin 2"),
        PINCEAU("Pinceau", 0xFF6AE06A, "Clic droit : ajouter · Clic gauche : effacer"),
        GOMME("Gomme", 0xFFFF6B6B, "Clic droit ou gauche : effacer"),
        PEINTURE("Peinture", 0xFFE2B85A, "Clic droit : peindre · Clic gauche : effacer"),
        COLLER("Coller", 0xFFC08CFF, "Clic droit : coller · Clic gauche : tourner");
        public final String label, hint;
        public final int color;

        Tool(String label, int color, String hint) {
            this.label = label;
            this.color = color;
            this.hint = hint;
        }
    }

    public static final String[] SHAPE_LABELS = {"Sphère", "Cube", "Cylindre"};
    public static final KeyMapping KEY = new KeyMapping("key.mmorpg.architect", InputConstants.KEY_O, Keys.CATEGORY);
    public static final int RANGE = 128;

    public static Tool tool = Tool.PINCEAU;
    public static ArchitectTool.Shape shape = ArchitectTool.Shape.SPHERE;
    public static int radius = 2;
    public static String block = "minecraft:stone";
    public static String filter = "minecraft:grass_block";
    public static int rotation;
    public static boolean skipAir = true, surface = true;

    // état renvoyé par le serveur
    public static BlockPos a, b;
    public static int clipX, clipY, clipZ, undo, redo;
    public static String undoLabel = "", message = "";
    private static long messageAt, lastAttack = -10, lastUse = -10;

    private ArchitectClient() {
    }

    public static boolean holding() {
        var mc = Minecraft.getInstance();
        return mc.player != null && mc.level != null && mc.player.getMainHandItem().is(ModItems.ARCHITECT_WAND.get());
    }

    public static void receive(CompoundTag t) {
        a = t.contains("a") ? BlockPos.of(t.getLongOr("a", 0)) : null;
        b = t.contains("b") ? BlockPos.of(t.getLongOr("b", 0)) : null;
        clipX = t.getIntOr("cx", 0);
        clipY = t.getIntOr("cy", 0);
        clipZ = t.getIntOr("cz", 0);
        undo = t.getIntOr("undo", 0);
        redo = t.getIntOr("redo", 0);
        undoLabel = t.getStringOr("undoLabel", "");
        String m = t.getStringOr("message", "");
        if (!m.isEmpty()) {
            message = m;
            messageAt = System.currentTimeMillis();
        }
    }

    public static void send(String action, CompoundTag extra) {
        CompoundTag t = extra == null ? new CompoundTag() : extra;
        t.putString("action", action);
        ClientNet.send(new Payloads.SocialAction("architect", t));
    }

    private static CompoundTag pos(BlockPos p) {
        CompoundTag t = new CompoundTag();
        t.putInt("x", p.getX());
        t.putInt("y", p.getY());
        t.putInt("z", p.getZ());
        return t;
    }

    /** Bloc vise a longue portee (128 blocs), ou null. */
    public static BlockHitResult target(float partial) {
        var mc = Minecraft.getInstance();
        if (mc.player == null) return null;
        HitResult hit = mc.player.pick(RANGE, partial, false);
        return hit instanceof BlockHitResult bh && hit.getType() == HitResult.Type.BLOCK ? bh : null;
    }

    public static BlockState blockState() {
        var mc = Minecraft.getInstance();
        if (mc.level == null) return null;
        try {
            return BlockStateParser.parseForBlock(mc.level.registryAccess().lookupOrThrow(Registries.BLOCK), block, false).blockState();
        } catch (Exception e) {
            return null;
        }
    }

    public static ItemStack icon(String id) {
        var mc = Minecraft.getInstance();
        if (mc.level == null || id.isEmpty()) return ItemStack.EMPTY;
        try {
            return new ItemStack(BlockStateParser.parseForBlock(mc.level.registryAccess().lookupOrThrow(Registries.BLOCK), id, false).blockState().getBlock().asItem());
        } catch (Exception e) {
            return ItemStack.EMPTY;
        }
    }

    public static String name(String id) {
        var mc = Minecraft.getInstance();
        if (mc.level == null || id.isEmpty()) return "—";
        try {
            return BlockStateParser.parseForBlock(mc.level.registryAccess().lookupOrThrow(Registries.BLOCK), id, false).blockState().getBlock().getName().getString();
        } catch (Exception e) {
            return id;
        }
    }

    // ------------------------------------------------------------------ entrées

    @SubscribeEvent(priority = EventPriority.HIGH)
    public static void onInteraction(InputEvent.InteractionKeyMappingTriggered event) {
        if (!holding()) return;
        event.setCanceled(true);
        event.setSwingHand(false);
        if (event.getHand() != InteractionHand.MAIN_HAND) return;
        var mc = Minecraft.getInstance();
        long t = mc.level.getGameTime();
        if (event.isPickBlock()) {
            var hit = target(1f);
            if (hit != null) {
                block = BlockStateParser.serialize(mc.level.getBlockState(hit.getBlockPos()));
                flash("Bloc actif : " + name(block));
            }
            return;
        }
        boolean use = event.isUseItem();
        boolean fresh;
        if (use) {
            fresh = t - lastUse > 5;
            lastUse = t;
        } else {
            fresh = t - lastAttack > 1;
            lastAttack = t;
        }
        boolean brush = tool == Tool.PINCEAU || tool == Tool.GOMME || tool == Tool.PEINTURE;
        // pinceaux : clic droit maintenu = trait continu ; le reste n'agit qu'a l'appui
        if (!fresh && !(brush && use)) return;
        perform(use);
    }

    /** Effet d'un clic de la baguette (droit si {@code use}, sinon gauche) sur le bloc vise. */
    public static void perform(boolean use) {
        if (tool == Tool.COLLER && !use) {
            rotation = (rotation + 1) & 3;
            flash("Rotation du collage : " + rotation * 90 + "°");
            return;
        }
        var hit = target(1f);
        if (hit == null) {
            flash("Vise un bloc (portée " + RANGE + ").");
            return;
        }
        BlockPos on = hit.getBlockPos(), out = on.relative(hit.getDirection());
        CompoundTag d = new CompoundTag();
        switch (tool) {
            case SELECTION -> {
                d.putBoolean("second", use);
                d.put("pos", pos(on));
                send("corner", d);
            }
            case PINCEAU, GOMME, PEINTURE -> {
                String mode = tool == Tool.GOMME || !use ? "erase" : tool == Tool.PINCEAU ? "place" : "paint";
                d.putString("mode", mode);
                d.putString("shape", shape.name());
                d.putInt("radius", radius);
                d.putString("block", block);
                d.putBoolean("surface", surface);
                d.put("pos", pos(mode.equals("place") ? out : on));
                send("brush", d);
            }
            case COLLER -> {
                d.put("pos", pos(out));
                d.putInt("rotation", rotation);
                d.putBoolean("skipAir", skipAir);
                send("paste", d);
            }
        }
    }

    @SubscribeEvent(priority = EventPriority.HIGH)
    public static void onScroll(InputEvent.MouseScrollingEvent event) {
        var mc = Minecraft.getInstance();
        if (!holding() || mc.gui.screen() != null) return;
        int dir = (int) Math.signum(event.getScrollDeltaY());
        if (dir == 0) return;
        if (mc.hasControlDown()) {
            radius = Math.max(0, Math.min(ArchitectTool.MAX_RADIUS, radius + dir));
            flash("Taille : " + radius);
            event.setCanceled(true);
        } else if (mc.hasShiftDown()) {
            var all = Tool.values();
            tool = all[Math.floorMod(tool.ordinal() - dir, all.length)];
            flash("Outil : " + tool.label);
            event.setCanceled(true);
        }
    }

    @SubscribeEvent
    public static void tick(ClientTickEvent.Post event) {
        var mc = Minecraft.getInstance();
        while (KEY.consumeClick())
            if (mc.player != null && mc.gui.screen() == null && holding()) mc.gui.setScreen(new com.mmorpg.client.screen.ArchitectScreen());
    }

    public static void flash(String text) {
        message = text;
        messageAt = System.currentTimeMillis();
    }

    // ------------------------------------------------------------------ aperçu 3D

    /** Fil de fer du pinceau (cercles), en coordonnees relatives au centre du bloc vise. */
    static java.util.List<float[]> brushWire(ArchitectTool.Shape shape, int r) {
        var out = new java.util.ArrayList<float[]>();
        float R = r + .5f;
        int n = 48;
        java.util.function.BiConsumer<float[], Integer> ring = (spec, plane) -> {
            float rad = spec[0], off = spec[1];
            for (int i = 0; i < n; i++) {
                double t0 = 2 * Math.PI * i / n, t1 = 2 * Math.PI * (i + 1) / n;
                float c0 = (float) Math.cos(t0) * rad, s0 = (float) Math.sin(t0) * rad, c1 = (float) Math.cos(t1) * rad, s1 = (float) Math.sin(t1) * rad;
                switch (plane) {
                    case 0 -> out.add(new float[]{c0, off, s0, c1, off, s1});   // horizontal
                    case 1 -> out.add(new float[]{c0, s0, off, c1, s1, off});   // vertical nord-sud
                    default -> out.add(new float[]{off, s0, c0, off, s1, c1});  // vertical est-ouest
                }
            }
        };
        if (shape == ArchitectTool.Shape.SPHERE) {
            ring.accept(new float[]{R, 0}, 0);
            ring.accept(new float[]{R, 0}, 1);
            ring.accept(new float[]{R, 0}, 2);
            ring.accept(new float[]{R * .8f, R * .6f}, 0);
            ring.accept(new float[]{R * .8f, -R * .6f}, 0);
        } else {
            ring.accept(new float[]{R, R}, 0);
            ring.accept(new float[]{R, -R}, 0);
            ring.accept(new float[]{R, 0}, 0);
            for (int i = 0; i < 8; i++) {
                float x = (float) Math.cos(Math.PI * i / 4) * R, z = (float) Math.sin(Math.PI * i / 4) * R;
                out.add(new float[]{x, -R, z, x, R, z});
            }
        }
        return out;
    }

    private static final Map<String, java.util.List<float[]>> WIRES = new HashMap<>();

    private static void wire(SubmitCustomGeometryEvent event, Vec3 cam, java.util.List<float[]> segments, double x, double y, double z, int color) {
        PoseStack pose = event.getPoseStack();
        pose.pushPose();
        pose.translate(x - cam.x, y - cam.y, z - cam.z);
        float width = Minecraft.getInstance().gameRenderer.gameRenderState().windowRenderState.appropriateLineWidth * 1.6f;
        event.getSubmitNodeCollector().submitCustomGeometry(pose, RenderTypes.linesTranslucent(), (p, buffer) -> {
            var normal = new org.joml.Vector3f();
            for (float[] s : segments) {
                normal.set(s[3] - s[0], s[4] - s[1], s[5] - s[2]).normalize();
                buffer.addVertex(p, s[0], s[1], s[2]).setColor(color).setNormal(p, normal).setLineWidth(width);
                buffer.addVertex(p, s[3], s[4], s[5]).setColor(color).setNormal(p, normal).setLineWidth(width);
            }
        });
        pose.popPose();
    }

    private static void outline(SubmitCustomGeometryEvent event, Vec3 cam, VoxelShape shape, double x, double y, double z, double sx, double sy, double sz, int color) {
        PoseStack pose = event.getPoseStack();
        pose.pushPose();
        pose.translate(x - cam.x, y - cam.y, z - cam.z);
        pose.scale((float) sx, (float) sy, (float) sz);
        float width = Minecraft.getInstance().gameRenderer.gameRenderState().windowRenderState.appropriateLineWidth * 1.6f;
        event.getSubmitNodeCollector().submitShapeOutline(pose, shape, RenderTypes.linesTranslucent(), color, width, false);
        pose.popPose();
    }

    @SubscribeEvent
    public static void render(SubmitCustomGeometryEvent event) {
        if (!holding()) return;
        Vec3 cam = event.getLevelRenderState().cameraRenderState.pos;
        if (a != null || b != null) {
            BlockPos p1 = a != null ? a : b, p2 = b != null ? b : a;
            BlockPos min = BlockPos.min(p1, p2), max = BlockPos.max(p1, p2);
            outline(event, cam, Shapes.block(), min.getX() - .01, min.getY() - .01, min.getZ() - .01,
                    max.getX() - min.getX() + 1.02, max.getY() - min.getY() + 1.02, max.getZ() - min.getZ() + 1.02, 0xFF62D8FF);
            if (a != null) outline(event, cam, Shapes.block(), a.getX(), a.getY(), a.getZ(), 1, 1, 1, 0xFFFFE6A0);
            if (b != null) outline(event, cam, Shapes.block(), b.getX(), b.getY(), b.getZ(), 1, 1, 1, 0xFFC08CFF);
        }
        var hit = target(1f);
        if (hit == null) return;
        BlockPos on = hit.getBlockPos(), out = on.relative(hit.getDirection());
        switch (tool) {
            case SELECTION -> outline(event, cam, Shapes.block(), on.getX(), on.getY(), on.getZ(), 1, 1, 1, Ui.alpha(tool.color, .9f));
            case PINCEAU, GOMME, PEINTURE -> {
                BlockPos c = tool == Tool.PINCEAU ? out : on;
                int size = 2 * radius + 1;
                if (shape == ArchitectTool.Shape.CUBE)
                    outline(event, cam, Shapes.block(), c.getX() - radius, c.getY() - radius, c.getZ() - radius, size, size, size, tool.color);
                else wire(event, cam, WIRES.computeIfAbsent(shape.name() + radius, k -> brushWire(shape, radius)), c.getX() + .5, c.getY() + .5, c.getZ() + .5, tool.color);
                outline(event, cam, Shapes.block(), c.getX(), c.getY(), c.getZ(), 1, 1, 1, Ui.alpha(tool.color, .7f));
            }
            case COLLER -> {
                if (clipX <= 0) return;
                int sx = (rotation & 1) == 1 ? clipZ : clipX, sz = (rotation & 1) == 1 ? clipX : clipZ;
                outline(event, cam, Shapes.block(), out.getX(), out.getY(), out.getZ(), sx, clipY, sz, tool.color);
            }
        }
    }

    // ------------------------------------------------------------------ panneau d'état

    @SubscribeEvent
    public static void layers(RegisterGuiLayersEvent event) {
        event.registerAboveAll(MMORPG.id("architect"), ArchitectClient::hud);
    }

    private static void hud(GuiGraphicsExtractor g, net.minecraft.client.DeltaTracker delta) {
        var mc = Minecraft.getInstance();
        if (!holding() || mc.gui.screen() != null || mc.gui.hud.isHidden()) return;
        var f = mc.font;
        int w = mc.getWindow().getGuiScaledWidth(), h = mc.getWindow().getGuiScaledHeight();
        int pw = 176, x = w - pw - 6, y = h / 2 - 62, lh = 11;
        String brush = tool == Tool.PINCEAU || tool == Tool.GOMME || tool == Tool.PEINTURE ? " · " + SHAPE_LABELS[shape.ordinal()] + " " + radius : "";
        String sel = a != null && b != null ? (Math.abs(a.getX() - b.getX()) + 1) + "×" + (Math.abs(a.getY() - b.getY()) + 1) + "×" + (Math.abs(a.getZ() - b.getZ()) + 1)
                : a != null || b != null ? "1 coin" : "aucune";
        String clip = clipX > 0 ? clipX + "×" + clipY + "×" + clipZ + (tool == Tool.COLLER ? " · " + rotation * 90 + "°" : "") : "vide";
        int rows = 6;
        g.fill(x, y, x + pw, y + 16 + rows * lh + 4, 0xC419142B);
        Ui.border(g, x, y, pw, 16 + rows * lh + 4, 0xFF3B3350);
        g.fill(x, y, x + 3, y + 16 + rows * lh + 4, tool.color);
        g.text(f, "ATELIER D'ARCHITECTE", x + 8, y + 5, Ui.GOLD, false);
        int ty = y + 18;
        g.text(f, tool.label + brush, x + 8, ty, tool.color, false);
        ty += lh;
        g.item(icon(block), x + 6, ty - 3);
        g.text(f, Ui.fit(name(block), pw - 32), x + 26, ty + 1, Ui.TEXT, false);
        ty += lh + 4;
        g.text(f, "Sélection : " + sel, x + 8, ty, Ui.MUTED, false);
        ty += lh;
        g.text(f, "Presse-papiers : " + clip, x + 8, ty, Ui.MUTED, false);
        ty += lh;
        g.text(f, "Annuler " + undo + " · Refaire " + redo, x + 8, ty, Ui.MUTED, false);
        ty += lh + 6;
        g.text(f, Ui.fit(tool.hint, pw), x, ty, 0xFFD8D0E8, true);
        ty += lh;
        g.text(f, "Ctrl+molette : taille · Maj+molette : outil", x, ty, 0xFFB9ABCF, true);
        ty += lh;
        g.text(f, "Molette (clic) : prendre un bloc · O : menu", x, ty, 0xFFB9ABCF, true);
        if (!message.isEmpty() && System.currentTimeMillis() - messageAt < 5000) {
            ty += lh + 4;
            int mw = Math.min(pw + 40, f.width(message) + 8);
            g.fill(x + pw - mw, ty - 2, x + pw, ty + 10, 0xC419142B);
            g.text(f, Ui.fit(message, mw - 6), x + pw - mw + 4, ty, Ui.GOLD_LIGHT, false);
        }
    }
}
