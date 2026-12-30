package com.mmorpg.client;

import com.mmorpg.client.ui.MmoScreen;
import com.mmorpg.client.ui.Ui;
import com.mmorpg.entity.NpcEntity;
import net.minecraft.client.gui.GuiGraphicsExtractor;

import java.util.ArrayList;
import java.util.List;

/** Gros plan d'un PNJ de quête sous quatre angles (vitrine pnj_perso=<indice>). Outil de développement. */
public final class DevQuestNpcGallery extends MmoScreen {
    private final List<NpcEntity> actors = new ArrayList<>();
    private final int index;

    public DevQuestNpcGallery(int index) {
        super("PNJ");
        this.index = index;
    }

    @Override protected int panelWidth() { return width - 12; }
    @Override protected int panelHeight() { return height - 12; }

    @Override protected void renderContent(GuiGraphicsExtractor g, int mx, int my, float a) {
        if (actors.isEmpty() && minecraft.level != null) for (int i = 0; i < 4; i++) {
            var actor = com.mmorpg.registry.ModEntities.NPC.get().create(minecraft.level, net.minecraft.world.entity.EntitySpawnReason.COMMAND);
            actor.setup(NpcEntity.Role.QUETES, NpcEntity.QUEST_NAMES[index], NpcEntity.questSkin(index), "");
            actor.setId(150000 + i);
            actor.setCustomNameVisible(false);
            actors.add(actor);
        }
        Ui.panel(g, left, top, pw, ph);
        Ui.title(g, left + pw / 2, top + 8, NpcEntity.QUEST_NAMES[index], Ui.GOLD);
        int w = (pw - 16) / 4;
        float[] turn = {0, 45, -90, 180};
        for (int i = 0; i < actors.size(); i++) {
            var e = actors.get(i);
            e.yBodyRot = e.yBodyRotO = 180 + turn[i];
            e.setYRot(180 + turn[i]);
            e.yHeadRot = e.yHeadRotO = 180 + turn[i];
            int x = left + 8 + i * w;
            var pose = new org.joml.Quaternionf().rotationZ((float) Math.PI);
            int size = (int) ((ph - 50) / 2.35F);
            var state = net.minecraft.client.Minecraft.getInstance().getEntityRenderDispatcher().extractEntity(e, 1F);
            g.entity(state, size, new org.joml.Vector3f(0, 1.05F, 0), pose, null, x, top + 24, x + w, top + ph - 6);
        }
    }
}
