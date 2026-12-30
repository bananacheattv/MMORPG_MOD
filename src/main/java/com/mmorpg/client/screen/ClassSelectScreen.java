package com.mmorpg.client.screen;

import com.mmorpg.client.ClientNet;
import com.mmorpg.client.ui.MmoScreen;
import com.mmorpg.client.ui.Ui;
import com.mmorpg.network.Payloads;
import com.mmorpg.rpg.PlayerClass;
import com.mmorpg.skill.Skill;
import com.mmorpg.skill.Skills;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.network.chat.Component;

import java.util.List;

/** Choix de la classe : quatre cartes detaillees (role, description, notes, evolutions, competences). */
public class ClassSelectScreen extends MmoScreen {
    @Override protected boolean hasNav() { return false; }

    private static final PlayerClass[] CLASSES = {PlayerClass.GUERRIER, PlayerClass.MAGE, PlayerClass.ARCHER, PlayerClass.TANK};
    private static final String[] RATINGS = {"Attaque", "Défense", "Magie", "Mobilité", "Difficulté"};
    private PlayerClass chosen;
    private final java.util.Map<PlayerClass, net.minecraft.client.player.RemotePlayer> previews = new java.util.EnumMap<>(PlayerClass.class);
    private float dragYaw;

    /** Joueur factice tenant l'arme typique de la classe, montre en rotation dans la carte choisie ou survolee. */
    private net.minecraft.client.player.RemotePlayer preview(PlayerClass c) {
        var mc = net.minecraft.client.Minecraft.getInstance();
        if (mc.level == null || mc.player == null) return null;
        return previews.computeIfAbsent(c, k -> {
            var p = new net.minecraft.client.player.RemotePlayer(mc.level, mc.player.getGameProfile());
            p.setId(-3000 - k.ordinal());                       // sans id, le rendu leve une erreur
            net.minecraft.world.item.Item main = switch (k) {
                case GUERRIER -> net.minecraft.world.item.Items.IRON_SWORD;
                case MAGE -> net.minecraft.world.item.Items.BLAZE_ROD;
                case ARCHER -> net.minecraft.world.item.Items.BOW;
                default -> net.minecraft.world.item.Items.IRON_AXE;
            };
            p.setItemSlot(net.minecraft.world.entity.EquipmentSlot.MAINHAND, new net.minecraft.world.item.ItemStack(main));
            if (k == PlayerClass.TANK) p.setItemSlot(net.minecraft.world.entity.EquipmentSlot.OFFHAND, new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.SHIELD));
            return p;
        });
    }

    public ClassSelectScreen() {
        super("Choix de la classe");
    }


    @Override
    protected int designHeight(){return 300;}

    @Override
    protected void renderContent(GuiGraphicsExtractor g, int mx, int my, float a) {
        if (AuctionScreen.previewNoHover) { mouseX = -10000; mouseY = -10000; mx = my = -10000; if (chosen == null) chosen = CLASSES[1]; }
        Ui.panel(g, left, top, pw, ph);
        Ui.screenHeader(g, left, top, pw, 30, "CHOISISSEZ VOTRE DESTINÉE", "Quatre voies, une seule aventure");
        int gap = 6;
        int cw = (pw - 16 - gap * 3) / 4;
        int ch = ph - 36 - 32;
        for (int i = 0; i < CLASSES.length; i++) {
            PlayerClass c = CLASSES[i];
            int cx = left + 8 + i * (cw + gap);
            int cy = top + 36;
            boolean hover = hovered(cx, cy, cw, ch);
            boolean sel = c == chosen;
            Ui.rounded(g, cx, cy, cw, ch, 8, sel ? 0xD0281C40 : hover ? 0xC0241A38 : 0xB01C1430);
            Ui.rounded(g, cx + 1, cy + 1, cw - 2, 60, 8, Ui.withAlpha(c.color, 0x30));
            int by0 = cy + ch - 24;
            int portraitH = Math.max(40, Math.min(84, ch / 4));
            Ui.classPortrait(g, i, cx + 2, cy + 2, cw - 4, portraitH);
            if (sel || (hover && chosen == null)) {                // apercu 3D tournant (glisser pour tourner)
                var pv = preview(c);
                if (pv != null) {
                    g.fill(cx + 2, cy + 2, cx + cw - 2, cy + 2 + portraitH, Ui.withAlpha(Ui.darker(c.color, 0.35f), 0xF0));
                    float yaw = (float) Math.toRadians((System.currentTimeMillis() / 20) % 360) + dragYaw;
                    Ui.entitySpin(g, cx + 2, cy + 2, cx + cw - 2, cy + 2 + portraitH, Math.max(16, portraitH / 2 - 4), .0625f, yaw, 0f, pv);
                }
            }
            g.fillGradient(cx + 2, cy + 2 + portraitH - 18, cx + cw - 2, cy + 2 + portraitH, 0x00000000, 0xB0080410);
            Ui.roundedOutline(g, cx, cy, cw, ch, 8, sel ? Ui.GOLD : Ui.withAlpha(c.color, hover ? 0xFF : 0xA0));
            if (sel) Ui.diamond(g, cx + cw / 2, cy + 1, 4, Ui.GOLD_LIGHT);
            int ty = cy + 6 + portraitH;
            Ui.scaledText(g, c.label.toUpperCase(java.util.Locale.ROOT), cx + cw / 2f, ty, 1.3f, Ui.lighter(c.color | 0xFF000000, 0.25f), true);
            ty += 13;
            int ratingsH = RATINGS.length * 10;
            int roleLines = Math.max(1, Math.min(3, (by0 - ty - ratingsH - 2) / 10));
            java.util.List<net.minecraft.util.FormattedCharSequence> role = font.split(net.minecraft.network.chat.FormattedText.of(c.role), cw - 10);
            for (int l = 0; l < Math.min(roleLines, role.size()); l++) {
                g.text(font, role.get(l), cx + 5, ty, Ui.MUTED, false);
                ty += 10;
            }
            ty += 2;
            for (int r = 0; r < RATINGS.length && ty + 9 <= by0; r++) {
                g.text(font, RATINGS[r], cx + 6, ty, 0xFFD8CFE8, false);
                int segW = 7, sx0 = cx + cw - 8 - 5 * (segW + 1);
                for (int p = 0; p < 5; p++) {
                    int px = sx0 + p * (segW + 1);
                    boolean on = p < c.ratings[r];
                    Ui.rounded(g, px, ty + 1, segW, 6, 2, on ? (r == 4 ? 0xFFFF7050 : (c.color | 0xFF000000)) : 0x80201832);
                }
                ty += 10;
            }
            ty += 3;
            if (ty + 19 <= by0) {
                g.text(font, "Évolutions", cx + 6, ty, Ui.GOLD, false);
                g.fill(cx + 10 + font.width("Évolutions"), ty + 4, cx + cw - 8, ty + 5, Ui.withAlpha(Ui.GOLD, 0x50));
                ty += 10;
                for (int e = 1; e < 5 && ty + 9 <= by0; e++) {
                    g.text(font, font.plainSubstrByWidth("Niv. " + PlayerClass.EVOLUTION_LEVELS[e] + " " + c.evolutions[e], cw - 10), cx + 5, ty, 0xFFC8C0B0, false);
                    ty += 9;
                }
            }
            int by = cy + ch - 22;
            goldButton(g, cx + 6, by, cw - 12, 17, sel ? "Sélectionnée ✓" : "Choisir", true, sel ? Ui.GOLD : 0xFF4A3A6A, () -> chosen = c);
            click(cx, cy, cw, ch - 24, () -> chosen = c);
            if (hover && my < by) {
                List<Skill> skills = Skills.forClass(c);
                java.util.ArrayList<Component> tip = new java.util.ArrayList<>();
                tip.add(Component.literal(c.label).withColor(c.color));
                for (String line : c.description.split("(?<=\\.) ")) tip.add(Component.literal(line).withColor(Ui.TEXT));
                tip.add(Component.literal("Compétences :").withColor(Ui.GOLD));
                for (Skill s : skills) {
                    tip.add(Component.literal(" • " + s.name + " (niv. " + s.unlockLevel + ", " + s.typeLabel().toLowerCase(java.util.Locale.ROOT) + ")").withColor(0xFFC8C0B0));
                }
                tooltip(g, tip);
            }
        }
        int by = top + ph - 26;
        if (chosen != null) {
            goldButton(g, left + pw / 2 - 90, by, 180, 19, "Devenir " + chosen.label, true, 0xFF3A8A4A, () -> {
                ClientNet.send(new Payloads.SelectClass(chosen.ordinal()));
                onClose();
            });
        } else {
            g.centeredText(font, Component.literal("Survolez une classe pour voir ses compétences, puis choisissez-la."), left + pw / 2, by + 5, Ui.MUTED);
        }
    }
}
