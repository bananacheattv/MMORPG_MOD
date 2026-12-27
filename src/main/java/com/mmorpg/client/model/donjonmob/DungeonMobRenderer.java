package com.mmorpg.client.model.donjonmob;

import com.mmorpg.MMORPG;
import com.mmorpg.entity.donjonmob.DungeonMob;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.client.renderer.entity.layers.LivingEntityEmissiveLayer;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;

import java.util.function.ToIntFunction;

/**
 * Rendu commun des mobs de donjon : modele construit a l'echelle 2 (32 texels par bloc) dessine a {@code scale}, couche
 * lumineuse qui pulse et s'intensifie pendant la montee d'une attaque, mort animee sans bascule (le corps s'eteint).
 */
public class DungeonMobRenderer<E extends DungeonMob> extends MobRenderer<E, DungeonMobRenderState, DungeonMobModel> {
    private final Identifier texture;
    private final int count;
    private final float scale;
    private ToIntFunction<E> mode = e -> 0;

    /** scale : taille du modele (0,5 = 1 px du modele pour 1/32 de bloc). */
    public DungeonMobRenderer(EntityRendererProvider.Context c, DungeonMobModel model, String key, int count, float shadow, float scale) {
        super(c, model, shadow);
        this.scale = scale;
        this.texture = MMORPG.id("textures/entity/" + key + "/" + key + ".png");
        this.count = count;
        Identifier glow = MMORPG.id("textures/entity/" + key + "/" + key + "_emissive.png");
        this.addLayer(new LivingEntityEmissiveLayer<>(this, state -> glow,
                (state, age) -> state.deathTime > 0 ? Math.max(0.0F, 1.0F - state.deathTime / 30.0F)
                        : Mth.clamp(0.72F + 0.12F * Mth.sin(age * 0.12F) + 0.3F * state.charge, 0.0F, 1.0F),
                this.getModel(), RenderTypes::entityTranslucentEmissive, false));
    }

    /** Etat propre au mob, copie a chaque image dans {@link DungeonMobRenderState#mode}. */
    public DungeonMobRenderer<E> mode(ToIntFunction<E> f) {
        this.mode = f;
        return this;
    }

    @Override
    public DungeonMobRenderState createRenderState() {
        return new DungeonMobRenderState(count);
    }

    @Override
    public void extractRenderState(E e, DungeonMobRenderState s, float partial) {
        super.extractRenderState(e, s, partial);
        for (int i = 0; i < count; i++) s.anims[i].copyFrom(e.anims[i]);
        s.alert = e.alert();
        s.charge = e.clientCharge(s.ageInTicks);
        s.mode = mode.applyAsInt(e);
        s.hasRedOverlay = e.hurtTime > 0;
    }

    @Override
    protected void scale(DungeonMobRenderState state, PoseStack poseStack) {
        poseStack.scale(scale, scale, scale);
    }

    @Override
    protected float getFlipDegrees() {
        return 0.0F;
    }

    @Override
    public Identifier getTextureLocation(DungeonMobRenderState state) {
        return texture;
    }
}
