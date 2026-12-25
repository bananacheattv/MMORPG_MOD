package com.mmorpg.client.model.desert;

import net.minecraft.client.renderer.entity.state.LivingEntityRenderState;
import net.minecraft.world.entity.AnimationState;

/** Etat de rendu des mobs de la famille des squelettes du desert : animations copiees de l'entite. */
public class DesertCreatureRenderState extends LivingEntityRenderState {
    public final AnimationState[] anims;
    /** 0..1 : montee de l'attaque en cours jusqu'a sa frappe (couche lumineuse plus vive). */
    public float charge;
    public boolean alert;

    public DesertCreatureRenderState(int count) {
        anims = new AnimationState[count];
        for (int i = 0; i < count; i++) anims[i] = new AnimationState();
    }
}
