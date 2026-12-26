package com.mmorpg.client.model.end;

import com.mmorpg.MMORPG;
import com.mmorpg.entity.end.DracithAnims;
import com.mmorpg.entity.end.EndFamilyRegistry;
import com.mmorpg.entity.end.FendithAnims;
import com.mmorpg.entity.end.GolithAnims;
import com.mmorpg.entity.end.JavelithAnims;
import com.mmorpg.entity.end.NecrithAnims;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.neoforge.client.event.RegisterParticleProvidersEvent;

/** Enregistrements client de la famille de l'End : rendus, couches de modele, particules. */
@EventBusSubscriber(modid = MMORPG.MODID, value = Dist.CLIENT)
public final class EndFamilyClient {
    private EndFamilyClient() {
    }

    @SubscribeEvent
    public static void renderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(EndFamilyRegistry.END_HAZARD.get(), EndHazardRenderer::new);
        event.registerEntityRenderer(EndFamilyRegistry.END_SHOT.get(), EndShotRenderer::new);
        event.registerEntityRenderer(EndFamilyRegistry.DRACITH.get(), c -> new EndCreatureRenderer<>(c,
                new EndCreatureModel(c.bakeLayer(DracithModel.LAYER), DracithModel.animations(), DracithAnims.LENGTH_TICKS,
                        EndCreatureModel.Move.WALK, "tete", 0.4F),
                "dracith", DracithAnims.COUNT, 0.6F));
        event.registerEntityRenderer(EndFamilyRegistry.NECRITH.get(), c -> new EndCreatureRenderer<>(c,
                new EndCreatureModel(c.bakeLayer(NecrithModel.LAYER), NecrithModel.animations(), NecrithAnims.LENGTH_TICKS,
                        EndCreatureModel.Move.WALK, "tete", 0.4F),
                "necrith", NecrithAnims.COUNT, 0.5F));
        event.registerEntityRenderer(EndFamilyRegistry.GOLITH.get(), c -> new EndCreatureRenderer<>(c,
                new EndCreatureModel(c.bakeLayer(GolithModel.LAYER), GolithModel.animations(), GolithAnims.LENGTH_TICKS,
                        EndCreatureModel.Move.WALK, "tete", 0.3F),
                "golith", GolithAnims.COUNT, 1.1F));
        event.registerEntityRenderer(EndFamilyRegistry.JAVELITH.get(), c -> new EndCreatureRenderer<>(c,
                new EndCreatureModel(c.bakeLayer(JavelithModel.LAYER), JavelithModel.animations(), JavelithAnims.LENGTH_TICKS,
                        EndCreatureModel.Move.WALK, "tete", 0.4F),
                "javelith", JavelithAnims.COUNT, 0.5F));
        event.registerEntityRenderer(EndFamilyRegistry.FENDITH.get(), c -> new EndCreatureRenderer<>(c,
                new EndCreatureModel(c.bakeLayer(FendithModel.LAYER), FendithModel.animations(), FendithAnims.LENGTH_TICKS,
                        EndCreatureModel.Move.WALK, "tete", 0.4F),
                "fendith", FendithAnims.COUNT, 0.5F));
        event.registerEntityRenderer(EndFamilyRegistry.NIHILARQUE.get(), NihilarqueRenderer::new);
        event.registerEntityRenderer(EndFamilyRegistry.WEAK_POINT.get(), NihilarqueWeakPointRenderer::new);
    }

    @SubscribeEvent
    public static void layers(EntityRenderersEvent.RegisterLayerDefinitions event) {
        event.registerLayerDefinition(DracithModel.LAYER, DracithModel::createBodyLayer);
        event.registerLayerDefinition(NecrithModel.LAYER, NecrithModel::createBodyLayer);
        event.registerLayerDefinition(GolithModel.LAYER, GolithModel::createBodyLayer);
        event.registerLayerDefinition(JavelithModel.LAYER, JavelithModel::createBodyLayer);
        event.registerLayerDefinition(FendithModel.LAYER, FendithModel::createBodyLayer);
        event.registerLayerDefinition(NihilarqueModel.LAYER, NihilarqueModel::createBodyLayer);
        event.registerLayerDefinition(AncreNeantModel.LAYER, AncreNeantModel::createBodyLayer);
    }

    @SubscribeEvent
    public static void particles(RegisterParticleProvidersEvent event) {
        event.registerSpriteSet(EndFamilyRegistry.VOID_WISP.get(), EndParticles.VoidWispProvider::new);
        event.registerSpriteSet(EndFamilyRegistry.OBSIDIAN_CHIP.get(), EndParticles.ObsidianChipProvider::new);
        event.registerSpriteSet(EndFamilyRegistry.END_DUST.get(), EndParticles.EndDustProvider::new);
        event.registerSpriteSet(EndFamilyRegistry.STAR_SPARK.get(), EndParticles.StarSparkProvider::new);
        event.registerSpriteSet(EndFamilyRegistry.VOID_FLAME.get(), EndParticles.VoidFlameProvider::new);
    }
}
