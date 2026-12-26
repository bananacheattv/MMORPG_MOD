package com.mmorpg.client.model.feu;

import net.minecraft.client.renderer.entity.state.LivingEntityRenderState;
import net.minecraft.world.entity.AnimationState;

/** Etat de rendu des mobs de la famille de feu : animations copiees de l'entite. */
public class FireCreatureRenderState extends LivingEntityRenderState {
    public final AnimationState[] anims;
    /** 0..1 : montee de l'attaque en cours jusqu'a sa frappe (couche lumineuse plus vive). */
    public float charge;
    public boolean alert;

    public FireCreatureRenderState(int count) {
        anims = new AnimationState[count];
        for (int i = 0; i < count; i++) anims[i] = new AnimationState();
    }
}
