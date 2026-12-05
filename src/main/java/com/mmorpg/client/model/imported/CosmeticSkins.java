package com.mmorpg.client.model.imported;

import com.mmorpg.MMORPG;
import com.mmorpg.client.ClientData;
import com.mmorpg.cosmetic.Cosmetic;
import com.mmorpg.cosmetic.WeaponSkins;
import com.mmorpg.registry.ModAttachments;
import com.mmorpg.registry.ModItems;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.Minecraft;
import net.minecraft.client.entity.ClientAvatarEntity;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.player.PlayerModel;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import net.minecraft.client.renderer.entity.state.HumanoidRenderState;
import net.minecraft.client.renderer.rendertype.RenderType;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.util.context.ContextKey;
import net.minecraft.world.entity.Avatar;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.neoforge.client.renderstate.AvatarRenderStateModifier;
import net.neoforged.neoforge.client.renderstate.RegisterRenderStateModifiersEvent;

import java.util.Collection;
import java.util.EnumMap;
import java.util.List;
import java.util.Map;

/**
 * Apparences d'arme et d'armure (cosmetiques des categories Armes et Armures).
 * Armure : la panoplie 3D (bbmodels/armor_skins, os du HumanoidModel) est dessinee a la place de l'armure portee, qui est masquee.
 * Arme : le modele en main (troisieme personne) est celui de l'objet d'apparence ; la premiere personne passe par FirstPersonSkinMixin.
 */
@EventBusSubscriber(modid = MMORPG.MODID, value = Dist.CLIENT)
public final class CosmeticSkins extends RenderLayer<AvatarRenderState, PlayerModel> {
    private static final ContextKey<Cosmetic> ARMOR = new ContextKey<>(MMORPG.id("armor_skin"));
    private final Map<Cosmetic, Skin> skins = new EnumMap<>(Cosmetic.class);

    private record Skin(HumanoidModel<HumanoidRenderState> model, RenderType type, HumanoidModel<HumanoidRenderState> glow, RenderType glowType) {
    }

    private CosmeticSkins(RenderLayerParent<AvatarRenderState, PlayerModel> parent) {
        super(parent);
        for (var c : Cosmetic.values()) {
            if (c.category != Cosmetic.Category.ARMURES) continue;
            var imported = new ImportedModel("armor_skins", c.id);
            var glow = new ImportedModel("armor_skins", c.id, true);
            skins.put(c, new Skin(new HumanoidModel<>(imported.root()), imported.modelType(), glow.hasGeometry ? new HumanoidModel<>(glow.root()) : null, RenderTypes.eyes(glow.texture)));
        }
    }

    /** Apparence equipee (ou apercue dans la garde-robe) pour ce joueur et cette categorie. */
    public static Cosmetic equipped(Avatar entity, Cosmetic.Category category) {
        boolean self = entity == Minecraft.getInstance().player;
        var preview = ImportedCosmetics.preview;
        if (self && preview != null && preview.category == category) return preview;
        Collection<String> ids;
        if (self) ids = ClientData.DATA.equippedCosmetics.values();
        else {
            var pub = entity.getExistingDataOrNull(ModAttachments.PUBLIC);
            ids = pub == null ? List.of() : pub.cosmetics;
        }
        for (var id : ids) {
            var c = Cosmetic.byId(id);
            if (c != null && c.category == category) return c;
        }
        return null;
    }

    /** Pile a dessiner a la place de l'arme tenue, ou null si aucune apparence ne s'y applique. */
    public static ItemStack weaponSkin(Cosmetic skin, ItemStack held) {
        if (!WeaponSkins.appliesTo(skin, held)) return null;
        var item = ModItems.WEAPON_SKINS.get(skin);
        return item == null ? null : new ItemStack(item.get());
    }

    @SubscribeEvent
    public static void layers(EntityRenderersEvent.AddLayers event) {
        for (var skin : event.getSkins()) {
            var renderer = event.getPlayerRenderer(skin);
            if (renderer != null) renderer.addLayer(new CosmeticSkins(renderer));
        }
    }

    @SubscribeEvent
    public static void states(RegisterRenderStateModifiersEvent event) {
        event.registerAvatarEntityModifier(new AvatarRenderStateModifier() {
            @Override
            public <T extends Avatar & ClientAvatarEntity> void accept(T entity, AvatarRenderState state) {
                Cosmetic armor = equipped(entity, Cosmetic.Category.ARMURES);
                state.setRenderData(ARMOR, armor);
                if (armor != null) {                       // l'armure portee est masquee : la panoplie la remplace
                    state.headEquipment = ItemStack.EMPTY;
                    state.chestEquipment = ItemStack.EMPTY;
                    state.legsEquipment = ItemStack.EMPTY;
                    state.feetEquipment = ItemStack.EMPTY;
                }
                Cosmetic weapon = equipped(entity, Cosmetic.Category.ARMES);
                if (weapon != null && entity instanceof LivingEntity living) {
                    var resolver = Minecraft.getInstance().getItemModelResolver();
                    var right = weaponSkin(weapon, living.getItemHeldByArm(HumanoidArm.RIGHT));
                    if (right != null) resolver.updateForLiving(state.rightHandItemState, right, ItemDisplayContext.THIRD_PERSON_RIGHT_HAND, living);
                    var left = weaponSkin(weapon, living.getItemHeldByArm(HumanoidArm.LEFT));
                    if (left != null) resolver.updateForLiving(state.leftHandItemState, left, ItemDisplayContext.THIRD_PERSON_LEFT_HAND, living);
                }
            }
        });
    }

    @Override
    public void submit(PoseStack pose, SubmitNodeCollector collector, int light, AvatarRenderState state, float yaw, float pitch) {
        if (state.isInvisible || state.isSpectator) return;
        var c = state.getRenderData(ARMOR);
        var skin = c == null ? null : skins.get(c);
        if (skin == null) return;
        collector.submitModel(skin.model(), state, pose, skin.type(), light, OverlayTexture.NO_OVERLAY, state.outlineColor);
        if (skin.glow() != null)
            collector.order(1).submitModel(skin.glow(), state, pose, skin.glowType(), 0xF000F0, OverlayTexture.NO_OVERLAY, 0xFFFFFFFF, null, state.outlineColor);
    }
}
