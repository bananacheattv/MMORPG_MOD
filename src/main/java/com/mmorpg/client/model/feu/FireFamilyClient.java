package com.mmorpg.client.model.feu;

import com.mmorpg.MMORPG;
import com.mmorpg.entity.feu.DjinnarAnims;
import com.mmorpg.entity.feu.CorbraseAnims;
import com.mmorpg.entity.feu.CorbraseEntity;
import com.mmorpg.entity.feu.MagmasaureAnims;
import com.mmorpg.entity.feu.SerpyreAnims;
import com.mmorpg.entity.feu.MolossardAnims;
import com.mmorpg.entity.feu.MolossardEntity;
import com.mmorpg.entity.feu.MagmasaureEntity;
import com.mmorpg.entity.feu.FireFamilyRegistry;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.neoforge.client.event.RegisterParticleProvidersEvent;

/** Enregistrements client de la famille de feu : rendus, couches de modele, particules. */
@EventBusSubscriber(modid = MMORPG.MODID, value = Dist.CLIENT)
public final class FireFamilyClient {
    private FireFamilyClient() {
    }

    @SubscribeEvent
    public static void renderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(FireFamilyRegistry.FIRE_HAZARD.get(), FireHazardRenderer::new);
        event.registerEntityRenderer(FireFamilyRegistry.FIRE_SHOT.get(), FireShotRenderer::new);
        event.registerEntityRenderer(FireFamilyRegistry.DJINNAR.get(), c -> new FireCreatureRenderer<>(c,
                new FireCreatureModel(c.bakeLayer(DjinnarModel.LAYER), DjinnarModel.animations(), DjinnarAnims.LENGTH_TICKS,
                        FireCreatureModel.Move.WALK, "tete", 0.5F),
                "djinnar", DjinnarAnims.COUNT, 0.5F));
        event.registerEntityRenderer(FireFamilyRegistry.MAGMASAURE.get(), c -> new FireCreatureRenderer<>(c,
                new FireCreatureModel(c.bakeLayer(MagmasaureModel.LAYER), MagmasaureModel.animations(), MagmasaureAnims.LENGTH_TICKS,
                        FireCreatureModel.Move.WALK, "tete", 0.4F),
                "magmasaure", MagmasaureAnims.COUNT, 1.5F, MagmasaureEntity.RENDER_SCALE));
        event.registerEntityRenderer(FireFamilyRegistry.CORBRASE.get(), c -> new FireCreatureRenderer<>(c,
                new FireCreatureModel(c.bakeLayer(CorbraseModel.LAYER), CorbraseModel.animations(), CorbraseAnims.LENGTH_TICKS,
                        FireCreatureModel.Move.ALERT, "tete", 0.5F),
                "corbrase", CorbraseAnims.COUNT, 0.4F, CorbraseEntity.RENDER_SCALE));
        event.registerEntityRenderer(FireFamilyRegistry.SERPYRE.get(), c -> new SerpyreRenderer(c,
                new FireCreatureModel(c.bakeLayer(SerpyreModel.LAYER), SerpyreModel.animations(), SerpyreAnims.LENGTH_TICKS,
                        FireCreatureModel.Move.WALK, "tete", 0.5F)));
        event.registerEntityRenderer(FireFamilyRegistry.MOLOSSARD.get(), c -> new FireCreatureRenderer<>(c,
                new FireCreatureModel(c.bakeLayer(MolossardModel.LAYER), MolossardModel.animations(), MolossardAnims.LENGTH_TICKS,
                        FireCreatureModel.Move.WALK, "tete", 0.5F),
                "molossard", MolossardAnims.COUNT, 0.6F, MolossardEntity.RENDER_SCALE));
        event.registerEntityRenderer(FireFamilyRegistry.VOLCARION.get(), VolcarionRenderer::new);
    }

    @SubscribeEvent
    public static void layers(EntityRenderersEvent.RegisterLayerDefinitions event) {
        event.registerLayerDefinition(DjinnarModel.LAYER, DjinnarModel::createBodyLayer);
        event.registerLayerDefinition(MagmasaureModel.LAYER, MagmasaureModel::createBodyLayer);
        event.registerLayerDefinition(CorbraseModel.LAYER, CorbraseModel::createBodyLayer);
        event.registerLayerDefinition(SerpyreModel.LAYER, SerpyreModel::createBodyLayer);
        event.registerLayerDefinition(MolossardModel.LAYER, MolossardModel::createBodyLayer);
        event.registerLayerDefinition(VolcarionModel.LAYER, VolcarionModel::createBodyLayer);
    }

    @SubscribeEvent
    public static void particles(RegisterParticleProvidersEvent event) {
        event.registerSpriteSet(FireFamilyRegistry.EMBER.get(), FireParticles.EmberProvider::new);
        event.registerSpriteSet(FireFamilyRegistry.FLAME.get(), FireParticles.FlameProvider::new);
        event.registerSpriteSet(FireFamilyRegistry.SMOKE.get(), FireParticles.SmokeProvider::new);
        event.registerSpriteSet(FireFamilyRegistry.ASH.get(), FireParticles.AshProvider::new);
    }
}
