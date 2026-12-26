package com.mmorpg.client.model.gobelin;

import com.mmorpg.MMORPG;
import com.mmorpg.entity.gobelin.GobelinCogneurAnims;
import com.mmorpg.entity.gobelin.GobelinArcherAnims;
import com.mmorpg.entity.gobelin.GobelinArtificierAnims;
import com.mmorpg.entity.gobelin.GobelinChamanAnims;
import com.mmorpg.entity.gobelin.GobelinSurineurAnims;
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
        event.registerEntityRenderer(GoblinRegistry.SURINEUR.get(), c -> new GoblinCreatureRenderer<>(c,
                new GoblinCreatureModel(c.bakeLayer(GobelinSurineurModel.LAYER), GobelinSurineurModel.animations(), GobelinSurineurAnims.LENGTH_TICKS,
                        GoblinCreatureModel.Move.WALK, "tete", 0.6F),
                "gobelin_surineur", GobelinSurineurAnims.COUNT, 0.5F, 0.55F));
        event.registerEntityRenderer(GoblinRegistry.ARCHER.get(), c -> new GoblinCreatureRenderer<>(c,
                new GoblinCreatureModel(c.bakeLayer(GobelinArcherModel.LAYER), GobelinArcherModel.animations(), GobelinArcherAnims.LENGTH_TICKS,
                        GoblinCreatureModel.Move.WALK, "tete", 0.6F),
                "gobelin_archer", GobelinArcherAnims.COUNT, 0.5F, 0.56F));
        event.registerEntityRenderer(GoblinRegistry.CHAMAN.get(), c -> new GoblinCreatureRenderer<>(c,
                new GoblinCreatureModel(c.bakeLayer(GobelinChamanModel.LAYER), GobelinChamanModel.animations(), GobelinChamanAnims.LENGTH_TICKS,
                        GoblinCreatureModel.Move.WALK, "tete", 0.6F),
                "gobelin_chaman", GobelinChamanAnims.COUNT, 0.5F, 0.56F));
        event.registerEntityRenderer(GoblinRegistry.ARTIFICIER.get(), c -> new GoblinCreatureRenderer<>(c,
                new GoblinCreatureModel(c.bakeLayer(GobelinArtificierModel.LAYER), GobelinArtificierModel.animations(), GobelinArtificierAnims.LENGTH_TICKS,
                        GoblinCreatureModel.Move.WALK, "tete", 0.6F),
                "gobelin_artificier", GobelinArtificierAnims.COUNT, 0.52F, 0.57F));
        event.registerEntityRenderer(GoblinRegistry.CHEF.get(), GobelinChefDeGuerreRenderer::new);
        event.registerEntityRenderer(GoblinRegistry.SHOT.get(), GoblinShotRenderer::new);
        event.registerEntityRenderer(GoblinRegistry.HAZARD.get(), GoblinHazardRenderer::new);
    }

    @SubscribeEvent
    public static void layers(EntityRenderersEvent.RegisterLayerDefinitions event) {
        event.registerLayerDefinition(GobelinCogneurModel.LAYER, GobelinCogneurModel::createBodyLayer);
        event.registerLayerDefinition(GobelinSurineurModel.LAYER, GobelinSurineurModel::createBodyLayer);
        event.registerLayerDefinition(GobelinArcherModel.LAYER, GobelinArcherModel::createBodyLayer);
        event.registerLayerDefinition(GobelinChamanModel.LAYER, GobelinChamanModel::createBodyLayer);
        event.registerLayerDefinition(GobelinArtificierModel.LAYER, GobelinArtificierModel::createBodyLayer);
        event.registerLayerDefinition(GobelinChefDeGuerreModel.LAYER, GobelinChefDeGuerreModel::createBodyLayer);
    }

    @SubscribeEvent
    public static void particles(RegisterParticleProvidersEvent event) {
        event.registerSpriteSet(GoblinRegistry.DEBRIS.get(), GoblinParticles.DebrisProvider::new);
        event.registerSpriteSet(GoblinRegistry.EMBER.get(), GoblinParticles.EmberProvider::new);
        event.registerSpriteSet(GoblinRegistry.SHADOW.get(), GoblinParticles.ShadowProvider::new);
        event.registerSpriteSet(GoblinRegistry.SMOKE.get(), GoblinParticles.SmokeProvider::new);
        event.registerSpriteSet(GoblinRegistry.SPARK.get(), GoblinParticles.ShadowProvider::new);
        event.registerSpriteSet(GoblinRegistry.ZAP.get(), GoblinParticles.EmberProvider::new);
        event.registerSpriteSet(GoblinRegistry.GAS.get(), GoblinParticles.SmokeProvider::new);
    }
}
