package com.mmorpg.client.model.armor;

import com.mmorpg.MMORPG;
import com.mmorpg.item.RpgArmorItem;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.model.player.PlayerModel;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.ItemStack;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;

/**
 * Joyaux et runes lumineux des panoplies detaillees (cubes 'lueur' des modeles armor_sets) : repasse en pleine lumiere
 * par-dessus l'armure portee. Une armure masquee (apparence d'armure, armure cachee) a deja ete retiree de l'etat de rendu.
 */
@EventBusSubscriber(modid = MMORPG.MODID, value = Dist.CLIENT)
public final class ArmorGlowLayer extends RenderLayer<AvatarRenderState, PlayerModel> {
    private ArmorGlowLayer(RenderLayerParent<AvatarRenderState, PlayerModel> parent) {
        super(parent);
    }

    @SubscribeEvent
    public static void layers(EntityRenderersEvent.AddLayers event) {
        for (var skin : event.getSkins()) {
            var renderer = event.getPlayerRenderer(skin);
            if (renderer != null) renderer.addLayer(new ArmorGlowLayer(renderer));
        }
    }

    @Override
    public void submit(PoseStack pose, SubmitNodeCollector collector, int light, AvatarRenderState state, float yaw, float pitch) {
        if (state.isInvisible || state.isSpectator) return;
        glow(pose, collector, state, state.headEquipment, EquipmentSlot.HEAD);
        glow(pose, collector, state, state.chestEquipment, EquipmentSlot.CHEST);
        glow(pose, collector, state, state.legsEquipment, EquipmentSlot.LEGS);
        glow(pose, collector, state, state.feetEquipment, EquipmentSlot.FEET);
    }

    private static void glow(PoseStack pose, SubmitNodeCollector collector, AvatarRenderState state, ItemStack stack, EquipmentSlot slot) {
        if (stack.isEmpty() || !(stack.getItem() instanceof RpgArmorItem armor)) return;
        String set = armor.rpgDef().setId();
        var model = ArmorModels.detailedGlow(set, slot);
        if (model == null) return;
        collector.order(1).submitModel(model, state, pose, RenderTypes.eyes(ArmorModels.detailedTexture(set)), 0xF000F0,
                OverlayTexture.NO_OVERLAY, 0xFFFFFFFF, null, state.outlineColor);
    }
}
