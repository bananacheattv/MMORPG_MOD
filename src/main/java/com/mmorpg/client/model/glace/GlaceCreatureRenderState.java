package com.mmorpg.client.model.glace;

import net.minecraft.client.renderer.entity.state.LivingEntityRenderState;
import net.minecraft.world.entity.AnimationState;

/** Etat de rendu des mobs de la famille des glaces : animations copiees de l'entite. */
public class GlaceCreatureRenderState extends LivingEntityRenderState {
    public final AnimationState[] anims;
    /** 0..1 : montee de l'attaque en cours jusqu'a sa frappe (couche lumineuse plus vive). */
    public float charge;
    public boolean alert;
    /** Effet propre au mob (ex. intensite du souffle de l'Oursigel), 0 = aucun. */
    public float fx;
    public float bodyYaw;
    /** Effets supplementaires propres au mob, 0 = aucun. */
    public float fx2, fx3;

    public GlaceCreatureRenderState(int count) {
        anims = new AnimationState[count];
        for (int i = 0; i < count; i++) anims[i] = new AnimationState();
    }
}
