package com.mmorpg.client.model.glace;

import com.mmorpg.MMORPG;
import com.mmorpg.entity.glace.CervigelAnims;
import com.mmorpg.entity.glace.GlaceFamilyRegistry;
import com.mmorpg.entity.glace.HarfangelAnims;
import com.mmorpg.entity.glace.HermigelAnims;
import com.mmorpg.entity.glace.OursigelAnims;
import com.mmorpg.entity.glace.YetigelAnims;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.neoforge.client.event.RegisterParticleProvidersEvent;

/** Enregistrements client de la famille des glaces : rendus, couches de modele, particules. */
@EventBusSubscriber(modid = MMORPG.MODID, value = Dist.CLIENT)
public final class GlaceFamilyClient {
    private GlaceFamilyClient() {
    }

    @SubscribeEvent
    public static void renderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(GlaceFamilyRegistry.FROST_HAZARD.get(), FrostHazardRenderer::new);
        event.registerEntityRenderer(GlaceFamilyRegistry.CERVIGEL.get(), c -> new GlaceCreatureRenderer<>(c,
                new GlaceCreatureModel(c.bakeLayer(CervigelModel.LAYER), CervigelModel.animations(), CervigelAnims.LENGTH_TICKS,
                        GlaceCreatureModel.Move.WALK, "tete", 0.5F),
                "cervigel", CervigelAnims.COUNT, 0.7F));
        event.registerEntityRenderer(GlaceFamilyRegistry.FROST_SHOT.get(), FrostShotRenderer::new);
        event.registerEntityRenderer(GlaceFamilyRegistry.YETIGEL.get(), c -> new GlaceCreatureRenderer<>(c,
                new GlaceCreatureModel(c.bakeLayer(YetigelModel.LAYER), YetigelModel.animations(), YetigelAnims.LENGTH_TICKS,
                        GlaceCreatureModel.Move.WALK, "tete", 0.5F).prop("bloc", YetigelAnims.LANCER, 300.0F, 1060.0F),
                "yetigel", YetigelAnims.COUNT, 1.0F));
        event.registerEntityRenderer(GlaceFamilyRegistry.OURSIGEL.get(), c -> new OursigelRenderer(c,
                new GlaceCreatureModel(c.bakeLayer(OursigelModel.LAYER), OursigelModel.animations(), OursigelAnims.LENGTH_TICKS,
                        GlaceCreatureModel.Move.WALK, "tete", 0.5F)));
        event.registerEntityRenderer(GlaceFamilyRegistry.HERMIGEL.get(), c -> new GlaceCreatureRenderer<>(c,
                new GlaceCreatureModel(c.bakeLayer(HermigelModel.LAYER), HermigelModel.animations(), HermigelAnims.LENGTH_TICKS,
                        GlaceCreatureModel.Move.WALK, "tete", 0.6F),
                "hermigel", HermigelAnims.COUNT, 0.6F, 1.35F));
        event.registerEntityRenderer(GlaceFamilyRegistry.BOREALIS.get(), BorealisRenderer::new);
        event.registerEntityRenderer(GlaceFamilyRegistry.HARFANGEL.get(), c -> new HarfangelRenderer(c,
                new GlaceCreatureModel(c.bakeLayer(HarfangelModel.LAYER), HarfangelModel.animations(), HarfangelAnims.LENGTH_TICKS,
                        GlaceCreatureModel.Move.WALK, "tete", 0.4F)));
    }

    @SubscribeEvent
    public static void layers(EntityRenderersEvent.RegisterLayerDefinitions event) {
        event.registerLayerDefinition(CervigelModel.LAYER, CervigelModel::createBodyLayer);
        event.registerLayerDefinition(YetigelModel.LAYER, YetigelModel::createBodyLayer);
        event.registerLayerDefinition(OursigelModel.LAYER, OursigelModel::createBodyLayer);
        event.registerLayerDefinition(HermigelModel.LAYER, HermigelModel::createBodyLayer);
        event.registerLayerDefinition(HarfangelModel.LAYER, HarfangelModel::createBodyLayer);
        event.registerLayerDefinition(BorealisModel.LAYER, BorealisModel::createBodyLayer);
    }

    @SubscribeEvent
    public static void particles(RegisterParticleProvidersEvent event) {
        event.registerSpriteSet(GlaceFamilyRegistry.FLAKE.get(), GlaceParticles.FlakeProvider::new);
        event.registerSpriteSet(GlaceFamilyRegistry.SNOW_PUFF.get(), GlaceParticles.SnowPuffProvider::new);
        event.registerSpriteSet(GlaceFamilyRegistry.ICE_SHARD.get(), GlaceParticles.IceShardProvider::new);
        event.registerSpriteSet(GlaceFamilyRegistry.FROST_SPARK.get(), GlaceParticles.FrostSparkProvider::new);
        event.registerSpriteSet(GlaceFamilyRegistry.FROST_BREATH.get(), GlaceParticles.FrostBreathProvider::new);
    }
}
