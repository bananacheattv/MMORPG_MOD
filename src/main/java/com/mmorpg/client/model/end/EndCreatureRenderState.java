package com.mmorpg.client.model.end;

import net.minecraft.client.renderer.entity.state.LivingEntityRenderState;
import net.minecraft.world.entity.AnimationState;

/** Etat de rendu des mobs de la famille de l'End : animations copiees de l'entite. */
public class EndCreatureRenderState extends LivingEntityRenderState {
    public final AnimationState[] anims;
    /** 0..1 : montee de l'attaque en cours jusqu'a sa frappe (couche lumineuse plus vive). */
    public float charge;
    public boolean alert;
    /** Nihilarque : derniere forme (ailes), egide levee (couche d'energie). */
    public boolean alt, shield;
    /** Boss de donjon : pas encore d'animation d'apparition (premiers ticks apres le spawn), on ne dessine rien. */
    public boolean hidden;

    public EndCreatureRenderState(int count) {
        anims = new AnimationState[count];
        for (int i = 0; i < count; i++) anims[i] = new AnimationState();
    }
}
