package com.mmorpg.client;

import com.mmorpg.client.ui.MmoScreen;
import com.mmorpg.client.ui.Ui;
import com.mmorpg.entity.NpcEntity;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.network.chat.Component;

import java.util.ArrayList;
import java.util.List;

/** Planche de six PNJ de quête à partir de l'indice donné (vitrine pnj_persos). Outil de développement. */
public final class DevQuestNpcGallery extends MmoScreen {
    private final List<NpcEntity> actors = new ArrayList<>();
    private final int first;

    public DevQuestNpcGallery(int first) {
        super("PNJ");
        this.first = first;
    }

    @Override protected int panelWidth() { return width - 12; }
    @Override protected int panelHeight() { return height - 12; }

    @Override protected void renderContent(GuiGraphicsExtractor g, int mx, int my, float a) {
        if (actors.isEmpty() && minecraft.level != null) for (int i = first; i < Math.min(first + 6, NpcEntity.QUEST_IDS.length); i++) {
            var actor = com.mmorpg.registry.ModEntities.NPC.get().create(minecraft.level, net.minecraft.world.entity.EntitySpawnReason.COMMAND);
            actor.setup(NpcEntity.Role.QUETES, NpcEntity.QUEST_NAMES[i], NpcEntity.questSkin(i), "");
            actor.setId(150000 + i);
            actor.setCustomNameVisible(false);
            actors.add(actor);
        }
        Ui.panel(g, left, top, pw, ph);
        int w = (pw - 16) / 3, h = (ph - 16) / 2;
        for (int i = 0; i < actors.size(); i++) {
            var e = actors.get(i);
            e.yBodyRot = e.yBodyRotO = 200;
            e.setYRot(200);
            e.yHeadRot = e.yHeadRotO = 200;
            int x = left + 8 + i % 3 * w, y = top + 8 + i / 3 * h;
            g.centeredText(font, Component.literal(NpcEntity.QUEST_NAMES[first + i]), x + w / 2, y + 2, Ui.GOLD);
            var state = net.minecraft.client.Minecraft.getInstance().getEntityRenderDispatcher().extractEntity(e, 1F);
            Ui.entity(g, state, (h - 12) / 2.9F, new org.joml.Vector3f(0, 1.2F, 0),
                    new org.joml.Quaternionf().rotationZ((float) Math.PI), null, x, y + 12, x + w, y + h);
        }
    }
}
