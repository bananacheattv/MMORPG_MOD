package com.mmorpg.client.model.pallastre;

import com.mmorpg.entity.pallastre.PallastreAnims;
import net.minecraft.client.renderer.entity.state.LivingEntityRenderState;
import net.minecraft.world.entity.AnimationState;

/** Etat de rendu du Pallastre : animations ponctuelles copiees de l'entite. */
public class PallastreRenderState extends LivingEntityRenderState {
    public final AnimationState[] anims = new AnimationState[PallastreAnims.COUNT];
    /** 0..1 : intensite de la charge (cristaux plus lumineux). */
    public float charge;

    public PallastreRenderState() {
        for (int i = 0; i < anims.length; i++) anims[i] = new AnimationState();
    }
}
