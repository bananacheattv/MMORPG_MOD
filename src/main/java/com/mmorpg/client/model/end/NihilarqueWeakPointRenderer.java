package com.mmorpg.client.model.end;

import com.mmorpg.MMORPG;
import com.mmorpg.entity.end.AncreNeantAnims;
import com.mmorpg.entity.end.NihilarqueWeakPoint;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.client.renderer.entity.layers.LivingEntityEmissiveLayer;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;

/**
 * Rendu des points faibles du Nihilarque : le cristal d'ancrage (modele anime art/famille_end/ancre_neant, lueur qui
 * s'emballe a mesure qu'il se fissure, bris anime) ; le coeur expose n'a pas de modele propre (c'est le coeur du boss qui
 * se voit, signale par ses particules).
 */
public class NihilarqueWeakPointRenderer extends MobRenderer<NihilarqueWeakPoint, EndCreatureRenderState, EndCreatureModel> {
    private static final Identifier TEXTURE = MMORPG.id("textures/entity/ancre_neant/ancre_neant.png");
    private static final Identifier GLOW = MMORPG.id("textures/entity/ancre_neant/ancre_neant_emissive.png");

    public NihilarqueWeakPointRenderer(EntityRendererProvider.Context c) {
        super(c, new EndCreatureModel(c.bakeLayer(AncreNeantModel.LAYER), AncreNeantModel.animations(), AncreNeantAnims.LENGTH_TICKS,
                EndCreatureModel.Move.WALK, "racine", 0.0F), 0.8F);
        this.addLayer(new LivingEntityEmissiveLayer<>(this, state -> GLOW,
                (state, age) -> state.deathTime > 0 ? Math.max(0.0F, 1.0F - state.deathTime / 15.0F)
                        : Mth.clamp(0.7F + 0.3F * state.charge * Mth.sin(age * (0.2F + state.charge * 0.8F)) + 0.2F * state.charge, 0.0F, 1.0F),
                this.getModel(), RenderTypes::entityTranslucentEmissive, false));
    }

    @Override
    public boolean shouldRender(NihilarqueWeakPoint e, Frustum frustum, double x, double y, double z, float partial) {
        return e.kind() == NihilarqueWeakPoint.ANCHOR && super.shouldRender(e, frustum, x, y, z, partial);
    }

    @Override
    public EndCreatureRenderState createRenderState() {
        return new EndCreatureRenderState(AncreNeantAnims.COUNT);
    }

    @Override
    public void extractRenderState(NihilarqueWeakPoint e, EndCreatureRenderState s, float partial) {
        super.extractRenderState(e, s, partial);
        for (int i = 0; i < AncreNeantAnims.COUNT; i++) s.anims[i].copyFrom(e.animStates[i]);
        s.charge = e.damageFraction();
        s.deathTime = e.broken() ? e.brokenTicks() + partial : 0.0F;
        s.hasRedOverlay = false;
        s.walkAnimationSpeed = 0.0F;
    }

    @Override
    protected void scale(EndCreatureRenderState state, PoseStack poseStack) {
        poseStack.scale(0.7F, 0.7F, 0.7F);
    }

    @Override
    protected float getFlipDegrees() {
        return 0.0F;
    }

    @Override
    public Identifier getTextureLocation(EndCreatureRenderState state) {
        return TEXTURE;
    }
}
