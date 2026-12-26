package com.mmorpg.mixin;

import com.mmorpg.client.anim.PlayerAnimator;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.renderer.entity.state.HumanoidRenderState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Pose du corps entier des joueurs (corps, armures et cosmetiques humanoides) apres l'animation vanilla. */
@Mixin(HumanoidModel.class)
public abstract class HumanoidModelAnimMixin {
    @Inject(method = "setupAnim(Lnet/minecraft/client/renderer/entity/state/HumanoidRenderState;)V", at = @At("TAIL"))
    private void aeloria$bodyAnim(HumanoidRenderState state, CallbackInfo ci) {
        PlayerAnimator.apply((HumanoidModel<?>) (Object) this, state);
    }
}
