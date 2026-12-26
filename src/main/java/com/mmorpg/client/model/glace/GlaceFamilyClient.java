package com.mmorpg.client.model.glace;

import com.mmorpg.MMORPG;
import com.mmorpg.entity.glace.CervigelAnims;
import com.mmorpg.entity.glace.GlaceFamilyRegistry;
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
    }

    @SubscribeEvent
    public static void layers(EntityRenderersEvent.RegisterLayerDefinitions event) {
        event.registerLayerDefinition(CervigelModel.LAYER, CervigelModel::createBodyLayer);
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
