package com.mmorpg.client.ui;

import com.mmorpg.entity.NpcEntity;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;

/** Aperçu 3D d'une apparence de PNJ, animé et tournable à la souris (voir {@link MmoScreen#spinZone}). */
public final class NpcPreview {
    private static final int ID = 150_100;
    private NpcEntity actor;

    public void render(GuiGraphicsExtractor g, int x, int y, int w, int h, int skin, int pose, float[] spin) {
        var level = Minecraft.getInstance().level;
        if (level == null || w < 20 || h < 30) return;
        if (actor == null || actor.level() != level) {
            actor = com.mmorpg.registry.ModEntities.NPC.get().create(level, net.minecraft.world.entity.EntitySpawnReason.COMMAND);
            if (actor == null) return;
            actor.setId(ID);
            actor.setPos(0, -10_000, 0);                 // loin du joueur : il ne se tourne pas vers lui
            actor.setCustomNameVisible(false);
        }
        if (actor.skin() != skin) actor.setup(NpcEntity.Role.QUETES, "", skin, "");
        actor.setPoseStyle(pose);
        actor.tickCount = (int) (System.currentTimeMillis() / 50 % 100_000);
        Ui.rounded(g, x, y, w, h, 8, 0x80120C1E);
        Ui.roundedOutline(g, x, y, w, h, 8, Ui.withAlpha(Ui.GOLD, 0x90));
        Ui.entitySpin(g, x + 2, y + 2, x + w - 2, y + h - 2, Math.round(Math.min((h - 8) / 2.9f, (w - 4) / 1.9f)), .22f, spin[0] - .35f, spin[1], actor);
    }
}
