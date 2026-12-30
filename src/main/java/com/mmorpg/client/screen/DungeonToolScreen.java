package com.mmorpg.client.screen;

import com.mmorpg.client.ClientNet;
import com.mmorpg.client.ui.MmoScreen;
import com.mmorpg.client.ui.Ui;
import com.mmorpg.network.Payloads;
import com.mmorpg.registry.ModEntities;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.nbt.CompoundTag;

/** Menu de l'outil de donjon : quoi poser (monstres seuls ou en groupe, coffres) et saut de salle en salle. */
public final class DungeonToolScreen extends MmoScreen {
    private static final int ROWS = 6, ROW = 17;
    private static int page;
    private CompoundTag data;

    public DungeonToolScreen(CompoundTag data) {
        super("Outil de donjon");
        this.data = data;
    }

    public void update(CompoundTag data) {
        this.data = data;
    }

    @Override
    protected boolean compact() {
        return true;
    }

    @Override
    protected int panelWidth() {
        return Math.min(width - 12, 340);
    }

    @Override
    protected int panelHeight() {
        return Math.min(height - 12, 236);
    }

    private static void send(String what, String key, int add, String mode) {
        CompoundTag t = new CompoundTag();
        t.putString("do", what);
        t.putString("key", key);
        t.putInt("add", add);
        t.putString("mode", mode);
        ClientNet.send(new Payloads.DungeonSetupAction(t));
    }

    private static String mobName(String key) {
        var h = ModEntities.SPAWNABLE.get(key);
        return h == null ? key : h.get().getDescription().getString();
    }

    @Override
    protected void renderContent(GuiGraphicsExtractor g, int mx, int my, float a) {
        Ui.panel(g, left, top, pw, ph);
        Ui.title(g, left + pw / 2, top + 8, "OUTIL · " + data.getStringOr("label", "").toUpperCase(), Ui.GOLD_LIGHT);
        String mode = data.getStringOr("mode", "mobs");
        String[][] modes = {{"mobs", "Monstres"}, {"chest", "Coffre"}, {"treasure", "Coffre trésor"}};
        int w = (pw - 24 - 8) / 3;
        for (int i = 0; i < 3; i++) {
            String id = modes[i][0];
            button(g, left + 12 + i * (w + 4), top + 24, w, 18, (mode.equals(id) ? "✔ " : "") + modes[i][1], true, mode.equals(id) ? 0xFF2E6A3A : 0xFF3A3436, () -> send("tool_mode", "", 0, id));
        }
        var keys = data.getListOrEmpty("keys");
        CompoundTag counts = data.getCompoundOrEmpty("counts");
        int total = 0;
        for (String k : counts.keySet()) total += counts.getIntOr(k, 0);
        int pages = Math.max(1, (keys.size() + ROWS - 1) / ROWS);
        page = Math.clamp(page, 0, pages - 1);
        int own = data.getIntOr("own", 0);
        int y = top + 46;
        for (int i = page * ROWS; i < Math.min(keys.size(), (page + 1) * ROWS); i++, y += ROW) {
            String key = keys.getStringOr(i, "");
            int n = counts.getIntOr(key, 0);
            Ui.inset(g, left + 12, y, pw - 24, ROW - 2);
            g.text(Ui.font(), mobName(key), left + 17, y + 4, n > 0 ? 0xFF90E0A0 : i < own ? 0xFFFFE0A0 : 0xFFB8B0C8, false);
            click(left + 12, y, pw - 100, ROW - 2, () -> send("tool_only", key, 0, ""));
            button(g, left + pw - 80, y, 18, ROW - 2, "-", n > 0, 0xFF6A2E2E, () -> send("tool_count", key, -1, ""));
            g.text(Ui.font(), String.valueOf(n), left + pw - 52 - Ui.font().width(String.valueOf(n)) / 2, y + 4, 0xFFFFFFFF, false);
            button(g, left + pw - 30, y, 18, ROW - 2, "+", true, 0xFF2E6A3A, () -> send("tool_count", key, 1, ""));
        }
        y = top + 46 + ROWS * ROW + 2;
        button(g, left + 12, y, 24, 16, "<", page > 0, 0xFF3A3436, () -> page--);
        g.text(Ui.font(), (page + 1) + "/" + pages, left + 42, y + 4, 0xFF8C8498, false);
        button(g, left + 68, y, 24, 16, ">", page < pages - 1, 0xFF3A3436, () -> page++);
        String sel = total <= 1 ? "1 monstre au point cliqué" : "Groupe de " + total + " monstres";
        g.text(Ui.font(), mode.equals("mobs") ? sel : "Coffre au point cliqué", left + 100, y + 4, Ui.GOLD_LIGHT, false);
        y += 20;
        String room = data.getStringOr("room", "");
        button(g, left + 12, y, 24, 18, "<", true, 0xFF3A3436, () -> send("tool_room", "", -1, ""));
        button(g, left + 40, y, pw - 80, 18, room.isEmpty() ? "Aller à une salle" : "Salle : " + room, true, 0xFF4A3A6A, () -> send("tool_room", "", 1, ""));
        button(g, left + pw - 36, y, 24, 18, ">", true, 0xFF3A3436, () -> send("tool_room", "", 1, ""));
        y += 22;
        Ui.wrap(g, "Clic droit : poser · clic gauche : retirer · enregistré aussitôt (" + data.getIntOr("mobs", 0) + " points de monstres, "
                + data.getIntOr("chests", 0) + " coffres).", left + 12, y, pw - 24, 0xFF8C8498);
    }
}
