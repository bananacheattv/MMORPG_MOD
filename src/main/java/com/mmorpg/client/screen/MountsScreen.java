package com.mmorpg.client.screen;

import com.mmorpg.client.ClientData;
import com.mmorpg.client.ClientNet;
import com.mmorpg.client.ui.Ui;
import com.mmorpg.mount.MountType;
import com.mmorpg.network.Payloads;
import com.mmorpg.entity.MountEntity;
import com.mmorpg.registry.ModEntities;
import net.minecraft.client.gui.GuiGraphicsExtractor;

public class MountsScreen extends MenuScreen {
    @Override protected String backdrop() { return "mounts_pets_header"; }

    private MountType selected = MountType.SANGLIER;
    private int scroll;
    private boolean confirm;
    private final java.util.Map<MountType, MountEntity> previews = new java.util.EnumMap<>(MountType.class);
    public MountsScreen() { super(Tab.MONTURES); }

    /** Selection d'une monture (tests de la vitrine). */
    public void select(MountType type) {
        selected = type;
    }
    @Override protected void renderTab(GuiGraphicsExtractor g, int mx, int my, float a) {
        if (AuctionScreen.previewNoHover) { mouseX = -10000; mouseY = -10000; }
        var d = ClientData.DATA;
        int x = left + 8, y = contentTop, lw = Math.min(190, pw * 36 / 100), bottom = top + ph - 8;
        MountType[] all = MountType.values();
        Ui.inset(g, x, y, lw, bottom - y);
        Ui.header(g, x + 6, y + 6, lw - 12, "MONTURES  " + d.mounts.size() + " / " + all.length);
        int rowH = 22, ly = y + 20, rows = Math.max(1, (bottom - 4 - ly) / rowH);
        scroll = Math.max(0, Math.min(scroll, all.length - rows));
        for (int i = 0; i < Math.min(rows, all.length - scroll); i++) {
            var type = all[i + scroll];
            int ry = ly + i * rowH, rx = x + 3, rw = lw - 6 - (all.length > rows ? 4 : 0);
            boolean owned = d.mounts.contains(type.id), on = type == selected, hov = hovered(rx, ry, rw, rowH - 2);
            int rc = type.rarity.color;
            Ui.rounded(g, rx, ry, rw, rowH - 2, 5, on ? 0xE0382550 : hov ? 0xC02C1F42 : owned ? 0x80221738 : 0x50221738);
            if (on) Ui.roundedOutline(g, rx, ry, rw, rowH - 2, 5, Ui.GOLD);
            g.fill(rx + 1, ry + 4, rx + 3, ry + rowH - 6, rc);
            Ui.smallItem(g, new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.SADDLE), rx + 6, ry + 3, 14);
            if (!owned) Ui.rounded(g, rx + 6, ry + 3, 14, 14, 3, 0x90100B18);
            g.text(font, Ui.fit(type.label, rw - 44), rx + 25, ry + 6, owned ? rc : 0xFF8A7FA0, false);
            if (owned) Ui.diamond(g, rx + rw - 9, ry + (rowH - 2) / 2, 3, 0xFF7CE08A);
            click(rx, ry, rw, rowH - 2, () -> { selected = type; confirm = false; });
        }
        if (all.length > rows) {
            int bx = x + lw - 5, track = bottom - 4 - ly;
            g.fill(bx, ly, bx + 2, ly + track, 0x60100B20);
            int th = Math.max(12, track * rows / all.length), ty = ly + (track - th) * scroll / Math.max(1, all.length - rows);
            Ui.rounded(g, bx - 1, ty, 4, th, 2, Ui.GOLD);
        }
        // fiche
        int dx = x + lw + 6, dw = left + pw - 8 - dx;
        int rc = selected.rarity.color;
        Ui.inset(g, dx, y, dw, bottom - y);
        int pvH = Math.max(60, (bottom - y) / 2);
        Ui.rounded(g, dx + 4, y + 4, dw - 8, pvH, 7, Ui.withAlpha(rc, 0x22));
        Ui.roundedOutline(g, dx + 4, y + 4, dw - 8, pvH, 7, Ui.withAlpha(rc, 0x70));
        g.fill(dx + 14, y + 4, dx + dw - 14, y + 6, rc);
        if (minecraft.level != null) {
            var entity = previews.computeIfAbsent(selected, t -> {
                var m = new MountEntity(ModEntities.MOUNTS.get(t).get(), minecraft.level);
                m.setId(-200 - t.ordinal());
                m.setTamed(true);
                m.setItemSlot(net.minecraft.world.entity.EquipmentSlot.SADDLE, MountEntity.permanentSaddle());
                return m;
            });
            var state = minecraft.getEntityRenderDispatcher().getRenderer(entity).createRenderState(entity, 1f);
            state.shadowPieces.clear();
            float ew = selected.width * selected.scale(), eh = selected.height * selected.scale();           // la monture est affichee a son echelle reelle (x2)
            float[] spin = spinZone("mount:" + selected, dx + 6, y + 8, dw - 12, pvH - 8);
            float size = (pvH - 20) * .45f / Math.max(1f, Math.max(ew, eh) * .8f);
            com.mmorpg.client.ui.Ui.entity(g, state, size, new org.joml.Vector3f(0, eh / 2, 0), new org.joml.Quaternionf().rotateZ((float) Math.PI).rotateX(spin[1]).rotateY((float) Math.PI + spin[0]), null, dx + 6, y + 8, dx + dw - 6, y + pvH);
        }
        g.text(font, "Glisser pour tourner", dx + dw - 10 - font.width("Glisser pour tourner"), y + pvH - 6, 0xFF6E6486, false);
        int ty = y + pvH + 10;
        Ui.scaledText(g, selected.label, dx + 8, ty, 1.25f, rc, false);
        ty += 14;
        String rl = selected.rarity.label;
        int tw = font.width(rl) + 12;
        Ui.rounded(g, dx + 8, ty, tw, 12, 5, Ui.withAlpha(rc, 0x40));
        Ui.roundedOutline(g, dx + 8, ty, tw, 12, 5, rc);
        g.text(font, rl, dx + 14, ty + 2, rc, false);
        if (selected.flies) {
            int fx = dx + 12 + tw;
            Ui.rounded(g, fx, ty, font.width("Volante") + 12, 12, 5, 0x4062A8FF);
            Ui.roundedOutline(g, fx, ty, font.width("Volante") + 12, 12, 5, 0xFF62A8FF);
            g.text(font, "Volante", fx + 6, ty + 2, 0xFF62A8FF, false);
        }
        ty += 18;
        int speed = (int) Math.round(selected.speed / .225 * 100);
        g.text(font, "Vitesse", dx + 8, ty, Ui.MUTED, false);
        Ui.bar(g, dx + 60, ty, dw - 70 - 36, 8, Math.min(1f, speed / 200f), 0xFFE2B85A, 0, null);
        g.text(font, speed + " %", dx + dw - 40, ty, Ui.GOLD_LIGHT, false);
        ty += 14;
        Ui.wrap(g, selected.flies ? "Vole ! Avancez en regardant vers le haut pour décoller, vers le bas pour descendre ; saut = battement d'ailes."
                : "Clic droit pour monter, Maj pour descendre. Selle incluse. Collection permanente.", dx + 8, ty, dw - 16, 0xFF8A7FA0);
        boolean owned = d.mounts.contains(selected.id), active = selected.id.equals(d.activeMount);
        int by = bottom - 26;
        if (owned) {
            goldButton(g, dx + 6, by, dw - 12, 20, active ? "Renvoyer la monture" : "Invoquer", true, active ? 0xFF9A7A3A : Ui.GOLD, () -> {
                ClientNet.send(new Payloads.MountAction(active ? Payloads.MountAction.DISMISS : Payloads.MountAction.SUMMON, selected.id));
                minecraft.gui.setScreen(null);
            });
        } else {
            Ui.rounded(g, dx + 6, by, dw - 12, 20, 6, 0x60150F22);
            Ui.roundedOutline(g, dx + 6, by, dw - 12, 20, 6, 0xFF3A3448);
            g.centeredText(font, net.minecraft.network.chat.Component.literal(Ui.fit("Caisses et Lucky Blocks (Sceau de monture)", dw - 20)), dx + dw / 2, by + 6, Ui.GOLD);
        }
    }

    @Override public boolean mouseScrolled(double x, double y, double sx, double sy) {
        scroll = Math.max(0, scroll - (int) Math.signum(sy));
        return true;
    }
}
