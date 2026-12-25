package com.mmorpg.client.model.acide;

import com.mmorpg.MMORPG;
import com.mmorpg.entity.acide.AcidFamilyRegistry;
import com.mmorpg.entity.acide.AilestreAnims;
import com.mmorpg.entity.acide.BourdastreAnims;
import com.mmorpg.entity.acide.ScolastreAnims;
import com.mmorpg.entity.acide.VenefloreAnims;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.neoforge.client.event.RegisterParticleProvidersEvent;

/** Enregistrements client de la famille du Pallastre : rendus, couches de modele, particules. */
@EventBusSubscriber(modid = MMORPG.MODID, value = Dist.CLIENT)
public final class AcidFamilyClient {
    private AcidFamilyClient() {
    }

    @SubscribeEvent
    public static void renderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(AcidFamilyRegistry.ACID_SHOT.get(), AcidShotRenderer::new);
        event.registerEntityRenderer(AcidFamilyRegistry.ACID_HAZARD.get(), AcidHazardRenderer::new);
        event.registerEntityRenderer(AcidFamilyRegistry.VENEFLORE.get(), c -> new AcidCreatureRenderer<>(c,
                new AcidCreatureModel(c.bakeLayer(VenefloreModel.LAYER), VenefloreModel.animations(), VenefloreAnims.LENGTH_TICKS,
                        AcidCreatureModel.Move.ALERT, "tete", 0.6F),
                "veneflore", VenefloreAnims.COUNT, 0.7F));
        event.registerEntityRenderer(AcidFamilyRegistry.AILESTRE.get(), c -> new AcidCreatureRenderer<>(c,
                new AcidCreatureModel(c.bakeLayer(AilestreModel.LAYER), AilestreModel.animations(), AilestreAnims.LENGTH_TICKS,
                        AcidCreatureModel.Move.WALK, "tete", 0.5F),
                "ailestre", AilestreAnims.COUNT, 0.5F));
        event.registerEntityRenderer(AcidFamilyRegistry.BOURDASTRE.get(), c -> new AcidCreatureRenderer<>(c,
                new AcidCreatureModel(c.bakeLayer(BourdastreModel.LAYER), BourdastreModel.animations(), BourdastreAnims.LENGTH_TICKS,
                        AcidCreatureModel.Move.WALK, "tete", 0.5F),
                "bourdastre", BourdastreAnims.COUNT, 0.45F));
        event.registerEntityRenderer(AcidFamilyRegistry.SCOLASTRE.get(), c -> new AcidCreatureRenderer<>(c,
                new AcidCreatureModel(c.bakeLayer(ScolastreModel.LAYER), ScolastreModel.animations(), ScolastreAnims.LENGTH_TICKS,
                        AcidCreatureModel.Move.WALK, "tete", 0.4F),
                "scolastre", ScolastreAnims.COUNT, 0.8F));
        event.registerEntityRenderer(AcidFamilyRegistry.MATRIASTRE.get(), MatriastreRenderer::new);
    }

    @SubscribeEvent
    public static void layers(EntityRenderersEvent.RegisterLayerDefinitions event) {
        event.registerLayerDefinition(VenefloreModel.LAYER, VenefloreModel::createBodyLayer);
        event.registerLayerDefinition(AilestreModel.LAYER, AilestreModel::createBodyLayer);
        event.registerLayerDefinition(BourdastreModel.LAYER, BourdastreModel::createBodyLayer);
        event.registerLayerDefinition(ScolastreModel.LAYER, ScolastreModel::createBodyLayer);
        event.registerLayerDefinition(MatriastreModel.LAYER, MatriastreModel::createBodyLayer);
    }

    @SubscribeEvent
    public static void particles(RegisterParticleProvidersEvent event) {
        event.registerSpriteSet(AcidFamilyRegistry.SPORE.get(), FamilyParticles.SporeProvider::new);
        event.registerSpriteSet(AcidFamilyRegistry.SCALE_DUST.get(), FamilyParticles.ScaleProvider::new);
    }
}
