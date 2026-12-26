package com.mmorpg.client.model.gobelin;

import com.mmorpg.MMORPG;
import com.mmorpg.entity.gobelin.GobelinChefDeGuerreAnims;
import com.mmorpg.entity.gobelin.GobelinChefDeGuerreEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.client.renderer.entity.layers.LivingEntityEmissiveLayer;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;

/**
 * Rendu du Chef de guerre gobelin (boss) : modele anime commun des gobelins, animations lues dans celles du boss
 * ({@code RpgBoss.animStates}), runes de la hache qui s'embrasent pendant la montee des attaques.
 */
public class GobelinChefDeGuerreRenderer extends MobRenderer<GobelinChefDeGuerreEntity, GoblinCreatureRenderState, GoblinCreatureModel> {
    private static final Identifier TEXTURE = MMORPG.id("textures/entity/gobelin_chef_de_guerre/gobelin_chef_de_guerre.png");
    private static final Identifier GLOW = MMORPG.id("textures/entity/gobelin_chef_de_guerre/gobelin_chef_de_guerre_emissive.png");

    public GobelinChefDeGuerreRenderer(EntityRendererProvider.Context c) {
        super(c, new GoblinCreatureModel(c.bakeLayer(GobelinChefDeGuerreModel.LAYER), GobelinChefDeGuerreModel.animations(),
                GobelinChefDeGuerreAnims.LENGTH_TICKS, GoblinCreatureModel.Move.WALK, "tete", 0.5F), 1.1F);
        this.addLayer(new LivingEntityEmissiveLayer<>(this, state -> GLOW,
                (state, age) -> state.deathTime > 0 ? Math.max(0.0F, 1.0F - state.deathTime / 40.0F)
                        : Mth.clamp(0.72F + 0.14F * Mth.sin(age * 0.1F) + 0.3F * state.charge, 0.0F, 1.0F),
                this.getModel(), RenderTypes::entityTranslucentEmissive, false));
    }

    @Override
    public GoblinCreatureRenderState createRenderState() {
        return new GoblinCreatureRenderState(GobelinChefDeGuerreAnims.COUNT);
    }

    @Override
    public void extractRenderState(GobelinChefDeGuerreEntity e, GoblinCreatureRenderState s, float partial) {
        super.extractRenderState(e, s, partial);
        for (int i = 0; i < GobelinChefDeGuerreAnims.COUNT; i++) s.anims[i].copyFrom(e.animStates[i]);
        float charge = 0.0F;
        int a = e.clientAttack();
        if (a >= 0) {
            float ms = e.animStates[a].getTimeInMillis(s.ageInTicks), strike = Math.max(1, GobelinChefDeGuerreAnims.STRIKE_TICKS[a]) * 50.0F;
            charge = ms < strike ? ms / strike : Math.max(0.0F, 1.0F - (ms - strike) / 500.0F);
        }
        s.charge = charge;
        s.alert = true;
        s.hasRedOverlay = e.hurtTime > 0;
    }

    @Override
    protected void scale(GoblinCreatureRenderState state, PoseStack poseStack) {
        poseStack.scale(GobelinChefDeGuerreEntity.RENDER_SCALE, GobelinChefDeGuerreEntity.RENDER_SCALE, GobelinChefDeGuerreEntity.RENDER_SCALE);
    }

    @Override
    protected float getFlipDegrees() {
        return 0.0F;
    }

    @Override
    public Identifier getTextureLocation(GoblinCreatureRenderState state) {
        return TEXTURE;
    }
}
