package com.mmorpg.mixin;

import com.mmorpg.client.model.imported.CosmeticSkins;
import com.mmorpg.cosmetic.Cosmetic;
import net.minecraft.client.player.FirstPersonHandsAndItems;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.renderer.state.level.FirstPersonHandsAndItemsRenderState;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.item.ItemDisplayContext;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Apparence d'arme a la premiere personne : seul le modele dessine change, la pile tenue (animations, usage) reste la vraie. */
@Mixin(FirstPersonHandsAndItems.class)
public abstract class FirstPersonSkinMixin {
    @Inject(method = "extractRenderState", at = @At("TAIL"))
    private void aeloria$weaponSkin(LocalPlayer player, float partialTicks, FirstPersonHandsAndItemsRenderState state, CallbackInfo ci) {
        Cosmetic skin = CosmeticSkins.equipped(player, Cosmetic.Category.ARMES);
        if (skin == null) return;
        boolean right = player.getMainArm() == HumanoidArm.RIGHT;
        var main = CosmeticSkins.weaponSkin(skin, state.mainHandItem);
        if (main != null) {
            var ctx = right ? ItemDisplayContext.FIRST_PERSON_RIGHT_HAND : ItemDisplayContext.FIRST_PERSON_LEFT_HAND;
            state.mainHandRenderState.clear();
            net.minecraft.client.Minecraft.getInstance().getItemModelResolver().updateForTopItem(state.mainHandRenderState, main, ctx, player.level(), player, player.getId() + ctx.ordinal());
        }
        var off = CosmeticSkins.weaponSkin(skin, state.offHandItem);
        if (off != null) {
            var ctx = right ? ItemDisplayContext.FIRST_PERSON_LEFT_HAND : ItemDisplayContext.FIRST_PERSON_RIGHT_HAND;
            state.offHandRenderState.clear();
            net.minecraft.client.Minecraft.getInstance().getItemModelResolver().updateForTopItem(state.offHandRenderState, off, ctx, player.level(), player, player.getId() + ctx.ordinal());
        }
    }
}
