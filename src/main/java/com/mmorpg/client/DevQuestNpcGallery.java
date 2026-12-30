package com.mmorpg.client;

import com.mmorpg.client.ui.MmoScreen;
import com.mmorpg.client.ui.Ui;
import com.mmorpg.entity.NpcEntity;
import net.minecraft.client.gui.GuiGraphicsExtractor;

import java.util.ArrayList;
import java.util.List;

/** Planche des 20 PNJ de quête, dix par page (vitrine pnj_persos ; noms ajoutés au montage). Outil de développement. */
public final class DevQuestNpcGallery extends MmoScreen {
    private final List<NpcEntity> actors = new ArrayList<>();
    public int page;

    public DevQuestNpcGallery() {
        super("PNJ");
    }

    @Override protected int panelWidth() { return width - 12; }
    @Override protected int panelHeight() { return height - 12; }

    @Override protected void renderContent(GuiGraphicsExtractor g, int mx, int my, float a) {
        if (actors.isEmpty() && minecraft.level != null) for (int i = 0; i < NpcEntity.QUEST_IDS.length; i++) {
            var actor = com.mmorpg.registry.ModEntities.NPC.get().create(minecraft.level, net.minecraft.world.entity.EntitySpawnReason.COMMAND);
            actor.setup(NpcEntity.Role.QUETES, NpcEntity.QUEST_NAMES[i], NpcEntity.questSkin(i), "");
            actor.setId(150000 + i);
            actor.setCustomNameVisible(false);
            actors.add(actor);
        }
        Ui.panel(g, left, top, pw, ph);
        Ui.title(g, left + pw / 2, top + 8, "PERSONNAGES DE QUÊTE · " + (page + 1) + " / 2", Ui.GOLD);
        int w = (pw - 16) / 5, h = (ph - 36) / 2;
        for (int i = 0; i < 10 && page * 10 + i < actors.size(); i++) {
            int index = page * 10 + i, x = left + 8 + i % 5 * w, y = top + 28 + i / 5 * h;
            net.minecraft.client.gui.screens.inventory.InventoryScreen.extractEntityInInventoryFollowsMouse(g, x + 4, y + 16, x + w - 4, y + h - 8,
                    (int) ((h - 30) / 2.6f), .0625f, x + w / 2f + 18, y + h / 2f, actors.get(index));
        }
    }
}
