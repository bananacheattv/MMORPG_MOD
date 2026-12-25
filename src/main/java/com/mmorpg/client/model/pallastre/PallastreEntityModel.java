package com.mmorpg.client.model.pallastre;

import com.mmorpg.entity.pallastre.PallastreAnims;
import net.minecraft.client.animation.AnimationDefinition;
import net.minecraft.client.animation.KeyframeAnimation;
import net.minecraft.client.model.EntityModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.rendertype.RenderTypes;

/**
 * Modele anime du Pallastre : repos et marche melanges selon la vitesse, attaques jouees par-dessus (la tete ne suit plus
 * le regard pendant une attaque), mort pilotee par deathTime et figee sur la derniere pose.
 */
public class PallastreEntityModel extends EntityModel<PallastreRenderState> {
    private static final float DEG = (float) (Math.PI / 180.0);
    private final KeyframeAnimation[] anims;
    private final ModelPart head;

    public PallastreEntityModel(ModelPart root) {
        super(root, RenderTypes::entityCutout);
        AnimationDefinition[] defs = PallastreModel.animations();
        this.anims = new KeyframeAnimation[defs.length];
        for (int i = 0; i < defs.length; i++) anims[i] = defs[i].bake(root);
        this.head = root.createPartLookup().apply("tete");
    }

    @Override
    public void setupAnim(PallastreRenderState s) {
        super.setupAnim(s);
        if (s.deathTime > 0.0F) {
            anims[PallastreAnims.MORT].apply((long) Math.min(s.deathTime * 50.0F, PallastreAnims.LENGTH_TICKS[PallastreAnims.MORT] * 50.0F - 1.0F), 1.0F);
            return;
        }
        boolean busy = s.anims[PallastreAnims.CRACHAT].isStarted() || s.anims[PallastreAnims.CRACHAT_CHARGE].isStarted();
        float damp = busy ? 0.3F : 1.0F;
        float walk = Math.min(1.0F, s.walkAnimationSpeed * 2.2F);
        anims[PallastreAnims.REPOS].apply((long) (s.ageInTicks * 50.0F), (1.0F - walk) * damp);
        if (walk > 0.01F) anims[PallastreAnims.MARCHE].apply((long) (s.walkAnimationPos * 50.0F * 0.9F), walk * damp);
        if (!busy && head != null) {
            head.yRot += s.yRot * DEG * 0.5F;
            head.xRot += s.xRot * DEG * 0.4F;
        }
        anims[PallastreAnims.CRACHAT].apply(s.anims[PallastreAnims.CRACHAT], s.ageInTicks);
        anims[PallastreAnims.CRACHAT_CHARGE].apply(s.anims[PallastreAnims.CRACHAT_CHARGE], s.ageInTicks);
    }
}
