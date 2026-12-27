package com.mmorpg.client.model.donjonmob;

import net.minecraft.client.renderer.entity.state.LivingEntityRenderState;
import net.minecraft.world.entity.AnimationState;

/** Etat de rendu des mobs de donjon : animations copiees de l'entite, montee de l'attaque, alerte, mode propre au mob. */
public class DungeonMobRenderState extends LivingEntityRenderState {
    public final AnimationState[] anims;
    /** 0..1 : montee de l'attaque en cours jusqu'a sa frappe (couche lumineuse plus vive). */
    public float charge;
    public boolean alert;
    /** Etat propre au mob (roule en boule, enfoui, embrase...), lu par son rendu. */
    public int mode;

    public DungeonMobRenderState(int count) {
        anims = new AnimationState[count];
        for (int i = 0; i < count; i++) anims[i] = new AnimationState();
    }
}
