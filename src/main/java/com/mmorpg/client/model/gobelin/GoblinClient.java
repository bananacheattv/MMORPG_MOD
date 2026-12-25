package com.mmorpg.client.model.gobelin;

import com.mmorpg.MMORPG;
import com.mmorpg.entity.gobelin.GobelinCogneurAnims;
import com.mmorpg.entity.gobelin.GoblinRegistry;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.neoforge.client.event.RegisterParticleProvidersEvent;

/** Enregistrements client de la famille des gobelins : rendus, couches de modele, particules. */
@EventBusSubscriber(modid = MMORPG.MODID, value = Dist.CLIENT)
public final class GoblinClient {
    private GoblinClient() {
    }

    @SubscribeEvent
    public static void renderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(GoblinRegistry.COGNEUR.get(), c -> new GoblinCreatureRenderer<>(c,
                new GoblinCreatureModel(c.bakeLayer(GobelinCogneurModel.LAYER), GobelinCogneurModel.animations(), GobelinCogneurAnims.LENGTH_TICKS,
                        GoblinCreatureModel.Move.WALK, "tete", 0.6F),
                "gobelin_cogneur", GobelinCogneurAnims.COUNT, 0.55F, 0.58F));
    }

    @SubscribeEvent
    public static void layers(EntityRenderersEvent.RegisterLayerDefinitions event) {
        event.registerLayerDefinition(GobelinCogneurModel.LAYER, GobelinCogneurModel::createBodyLayer);
    }

    @SubscribeEvent
    public static void particles(RegisterParticleProvidersEvent event) {
        event.registerSpriteSet(GoblinRegistry.DEBRIS.get(), GoblinParticles.DebrisProvider::new);
        event.registerSpriteSet(GoblinRegistry.EMBER.get(), GoblinParticles.EmberProvider::new);
    }
}
