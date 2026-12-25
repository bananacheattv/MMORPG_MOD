package com.mmorpg.client.model.pallastre;

import com.mmorpg.MMORPG;
import com.mmorpg.entity.pallastre.PallastreRegistry;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.neoforge.client.event.RegisterParticleProvidersEvent;

/** Enregistrements client du Pallastre : rendus, couche de modele, particules. */
@EventBusSubscriber(modid = MMORPG.MODID, value = Dist.CLIENT)
public final class PallastreClient {
    private PallastreClient() {
    }

    @SubscribeEvent
    public static void renderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(PallastreRegistry.PALLASTRE.get(), PallastreRenderer::new);
        event.registerEntityRenderer(PallastreRegistry.ACID_BALL.get(), AcidBallRenderer::new);
        event.registerEntityRenderer(PallastreRegistry.ACID_POOL.get(), AcidPoolRenderer::new);
    }

    @SubscribeEvent
    public static void layers(EntityRenderersEvent.RegisterLayerDefinitions event) {
        event.registerLayerDefinition(PallastreModel.LAYER, PallastreModel::createBodyLayer);
    }

    @SubscribeEvent
    public static void particles(RegisterParticleProvidersEvent event) {
        event.registerSpriteSet(PallastreRegistry.ACID_DROP.get(), AcidParticles.DropProvider::new);
        event.registerSpriteSet(PallastreRegistry.ACID_BUBBLE.get(), AcidParticles.BubbleProvider::new);
        event.registerSpriteSet(PallastreRegistry.ACID_GLOW.get(), AcidParticles.GlowProvider::new);
        event.registerSpriteSet(PallastreRegistry.ACID_SPLASH.get(), AcidParticles.SplashProvider::new);
    }
}
