package com.mmorpg.client.model.desert;

import com.mmorpg.MMORPG;
import com.mmorpg.entity.desert.ChacalosAnims;
import com.mmorpg.entity.desert.DesertFamilyRegistry;
import com.mmorpg.entity.desert.SablarcosAnims;
import com.mmorpg.entity.desert.ScorpiosAnims;
import com.mmorpg.entity.desert.EmbaumosAnims;
import com.mmorpg.entity.desert.VautrosAnims;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.neoforge.client.event.RegisterParticleProvidersEvent;

/** Enregistrements client de la famille des squelettes du desert : rendus, couches de modele, particules. */
@EventBusSubscriber(modid = MMORPG.MODID, value = Dist.CLIENT)
public final class DesertFamilyClient {
    private DesertFamilyClient() {
    }

    @SubscribeEvent
    public static void renderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(DesertFamilyRegistry.BONE_HAZARD.get(), BoneHazardRenderer::new);
        event.registerEntityRenderer(DesertFamilyRegistry.BONE_SHOT.get(), BoneShotRenderer::new);
        event.registerEntityRenderer(DesertFamilyRegistry.CHACALOS.get(), c -> new DesertCreatureRenderer<>(c,
                new DesertCreatureModel(c.bakeLayer(ChacalosModel.LAYER), ChacalosModel.animations(), ChacalosAnims.LENGTH_TICKS,
                        DesertCreatureModel.Move.WALK, "tete", 0.6F),
                "chacalos", ChacalosAnims.COUNT, 0.5F));
        event.registerEntityRenderer(DesertFamilyRegistry.SABLARCOS.get(), c -> new DesertCreatureRenderer<>(c,
                new DesertCreatureModel(c.bakeLayer(SablarcosModel.LAYER), SablarcosModel.animations(), SablarcosAnims.LENGTH_TICKS,
                        DesertCreatureModel.Move.WALK, "tete", 0.5F),
                "sablarcos", SablarcosAnims.COUNT, 0.45F));
        event.registerEntityRenderer(DesertFamilyRegistry.SCORPIOS.get(), c -> new DesertCreatureRenderer<>(c,
                new DesertCreatureModel(c.bakeLayer(ScorpiosModel.LAYER), ScorpiosModel.animations(), ScorpiosAnims.LENGTH_TICKS,
                        DesertCreatureModel.Move.WALK, "cheliceres", 0.0F),
                "scorpios", ScorpiosAnims.COUNT, 0.8F));
        event.registerEntityRenderer(DesertFamilyRegistry.VAUTROS.get(), c -> new DesertCreatureRenderer<>(c,
                new DesertCreatureModel(c.bakeLayer(VautrosModel.LAYER), VautrosModel.animations(), VautrosAnims.LENGTH_TICKS,
                        DesertCreatureModel.Move.WALK, "tete", 0.4F),
                "vautros", VautrosAnims.COUNT, 0.6F));
        event.registerEntityRenderer(DesertFamilyRegistry.EMBAUMOS.get(), c -> new DesertCreatureRenderer<>(c,
                new DesertCreatureModel(c.bakeLayer(EmbaumosModel.LAYER), EmbaumosModel.animations(), EmbaumosAnims.LENGTH_TICKS,
                        DesertCreatureModel.Move.WALK, "tete", 0.5F),
                "embaumos", EmbaumosAnims.COUNT, 0.45F));
        event.registerEntityRenderer(DesertFamilyRegistry.PHARAOS.get(), PharaosRenderer::new);
    }

    @SubscribeEvent
    public static void layers(EntityRenderersEvent.RegisterLayerDefinitions event) {
        event.registerLayerDefinition(ChacalosModel.LAYER, ChacalosModel::createBodyLayer);
        event.registerLayerDefinition(SablarcosModel.LAYER, SablarcosModel::createBodyLayer);
        event.registerLayerDefinition(ScorpiosModel.LAYER, ScorpiosModel::createBodyLayer);
        event.registerLayerDefinition(VautrosModel.LAYER, VautrosModel::createBodyLayer);
        event.registerLayerDefinition(EmbaumosModel.LAYER, EmbaumosModel::createBodyLayer);
        event.registerLayerDefinition(PharaosModel.LAYER, PharaosModel::createBodyLayer);
    }

    @SubscribeEvent
    public static void particles(RegisterParticleProvidersEvent event) {
        event.registerSpriteSet(DesertFamilyRegistry.SOUL_WISP.get(), DesertParticles.SoulWispProvider::new);
        event.registerSpriteSet(DesertFamilyRegistry.SAND_PUFF.get(), DesertParticles.SandPuffProvider::new);
        event.registerSpriteSet(DesertFamilyRegistry.BONE_CHIP.get(), DesertParticles.BoneChipProvider::new);
        event.registerSpriteSet(DesertFamilyRegistry.VENOM_DROP.get(), DesertParticles.VenomDropProvider::new);
        event.registerSpriteSet(DesertFamilyRegistry.VENOM_BUBBLE.get(), DesertParticles.VenomBubbleProvider::new);
        event.registerSpriteSet(DesertFamilyRegistry.CURSE_DUST.get(), DesertParticles.CurseDustProvider::new);
    }
}
