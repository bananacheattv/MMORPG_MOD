package com.mmorpg.client.model.desert;

import com.mmorpg.MMORPG;
import com.mmorpg.entity.desert.ChacalosAnims;
import com.mmorpg.entity.desert.DesertFamilyRegistry;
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
        event.registerEntityRenderer(DesertFamilyRegistry.CHACALOS.get(), c -> new DesertCreatureRenderer<>(c,
                new DesertCreatureModel(c.bakeLayer(ChacalosModel.LAYER), ChacalosModel.animations(), ChacalosAnims.LENGTH_TICKS,
                        DesertCreatureModel.Move.WALK, "tete", 0.6F),
                "chacalos", ChacalosAnims.COUNT, 0.5F));
    }

    @SubscribeEvent
    public static void layers(EntityRenderersEvent.RegisterLayerDefinitions event) {
        event.registerLayerDefinition(ChacalosModel.LAYER, ChacalosModel::createBodyLayer);
    }

    @SubscribeEvent
    public static void particles(RegisterParticleProvidersEvent event) {
        event.registerSpriteSet(DesertFamilyRegistry.SOUL_WISP.get(), DesertParticles.SoulWispProvider::new);
        event.registerSpriteSet(DesertFamilyRegistry.SAND_PUFF.get(), DesertParticles.SandPuffProvider::new);
        event.registerSpriteSet(DesertFamilyRegistry.BONE_CHIP.get(), DesertParticles.BoneChipProvider::new);
    }
}
