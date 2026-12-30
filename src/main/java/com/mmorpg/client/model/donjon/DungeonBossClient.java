package com.mmorpg.client.model.donjon;

import com.mmorpg.MMORPG;
import com.mmorpg.client.model.end.EndCreatureModel;
import com.mmorpg.entity.donjon.DungeonBossRegistry;
import com.mmorpg.entity.donjon.GeodraxAnims;
import com.mmorpg.entity.donjon.GeodraxEntity;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.neoforge.client.event.RegisterParticleProvidersEvent;

/** Enregistrements client des boss de donjon : rendus, couches de modele, particules. */
@EventBusSubscriber(modid = MMORPG.MODID, value = Dist.CLIENT)
public final class DungeonBossClient {
    private DungeonBossClient() {
    }

    @SubscribeEvent
    public static void renderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(DungeonBossRegistry.HAZARD.get(), DungeonHazardRenderer::new);
        event.registerEntityRenderer(DungeonBossRegistry.SHOT.get(), DungeonShotRenderer::new);
        event.registerEntityRenderer(DungeonBossRegistry.WEAK_POINT.get(), DungeonWeakPointRenderer::geode);
        event.registerEntityRenderer(DungeonBossRegistry.WEAK_POINT_BELL.get(), DungeonWeakPointRenderer::bell);
        event.registerEntityRenderer(DungeonBossRegistry.WEAK_POINT_SPORE.get(), DungeonWeakPointRenderer::spore);
        event.registerEntityRenderer(DungeonBossRegistry.WEAK_POINT_LILY.get(), DungeonWeakPointRenderer::lily);
        event.registerEntityRenderer(DungeonBossRegistry.GEODRAX.get(), c -> new DungeonBossRenderer<>(c,
                new EndCreatureModel(c.bakeLayer(GeodraxModel.LAYER), GeodraxModel.animations(), GeodraxAnims.LENGTH_TICKS,
                        EndCreatureModel.Move.WALK, "tete", 0.3F),
                "geodrax", GeodraxAnims.COUNT, GeodraxEntity.RENDER_SCALE, 2.2F, 60, GeodraxEntity.AME));
        event.registerEntityRenderer(DungeonBossRegistry.MORVRAN.get(), c -> new DungeonBossRenderer<>(c,
                new EndCreatureModel(c.bakeLayer(MorvranModel.LAYER), MorvranModel.animations(), com.mmorpg.entity.donjon.MorvranAnims.LENGTH_TICKS,
                        EndCreatureModel.Move.WALK, "tete", 0.4F),
                "morvran", com.mmorpg.entity.donjon.MorvranAnims.COUNT, com.mmorpg.entity.donjon.MorvranEntity.RENDER_SCALE, 1.3F, 68,
                com.mmorpg.entity.donjon.MorvranEntity.GHOST));
        event.registerEntityRenderer(DungeonBossRegistry.MYCORHIZE.get(), c -> new DungeonBossRenderer<>(c,
                new EndCreatureModel(c.bakeLayer(MycorhizeModel.LAYER), MycorhizeModel.animations(), com.mmorpg.entity.donjon.MycorhizeAnims.LENGTH_TICKS,
                        EndCreatureModel.Move.WALK, "tete", 0.4F),
                "mycorhize", com.mmorpg.entity.donjon.MycorhizeAnims.COUNT, com.mmorpg.entity.donjon.MycorhizeEntity.RENDER_SCALE, 1.5F, 72,
                com.mmorpg.entity.donjon.MycorhizeEntity.GLOW));
        event.registerEntityRenderer(DungeonBossRegistry.RONCERAINE.get(), c -> new DungeonBossRenderer<>(c,
                new EndCreatureModel(c.bakeLayer(RonceraineModel.LAYER), RonceraineModel.animations(), com.mmorpg.entity.donjon.RonceraineAnims.LENGTH_TICKS,
                        EndCreatureModel.Move.WALK, "tete", 0.4F),
                "ronceraine", com.mmorpg.entity.donjon.RonceraineAnims.COUNT, com.mmorpg.entity.donjon.RonceraineEntity.RENDER_SCALE, 1.4F, 72,
                com.mmorpg.entity.donjon.RonceraineEntity.POLLEN));
        event.registerEntityRenderer(DungeonBossRegistry.WEAK_POINT_PIPE.get(), DungeonWeakPointRenderer::pipe);
        event.registerEntityRenderer(DungeonBossRegistry.VESPERAL.get(), c -> new DungeonBossRenderer<>(c,
                new EndCreatureModel(c.bakeLayer(VesperalModel.LAYER), VesperalModel.animations(), com.mmorpg.entity.donjon.VesperalAnims.LENGTH_TICKS,
                        EndCreatureModel.Move.WALK, "tete", 0.4F),
                "vesperal", com.mmorpg.entity.donjon.VesperalAnims.COUNT, com.mmorpg.entity.donjon.VesperalEntity.RENDER_SCALE, 1.4F, 72,
                com.mmorpg.entity.donjon.VesperalEntity.SOUL));
        event.registerEntityRenderer(DungeonBossRegistry.WEAK_POINT_ANVIL.get(), DungeonWeakPointRenderer::anvil);
        event.registerEntityRenderer(DungeonBossRegistry.FORNAX.get(), c -> new DungeonBossRenderer<>(c,
                new EndCreatureModel(c.bakeLayer(FornaxModel.LAYER), FornaxModel.animations(), com.mmorpg.entity.donjon.FornaxAnims.LENGTH_TICKS,
                        EndCreatureModel.Move.WALK, "tete", 0.4F),
                "fornax", com.mmorpg.entity.donjon.FornaxAnims.COUNT, com.mmorpg.entity.donjon.FornaxEntity.RENDER_SCALE, 1.4F, 72,
                com.mmorpg.entity.donjon.FornaxEntity.EMBER));
        event.registerEntityRenderer(DungeonBossRegistry.WEAK_POINT_SEAL.get(), DungeonWeakPointRenderer::jadeSeal);
        event.registerEntityRenderer(DungeonBossRegistry.JADEON.get(), c -> new DungeonBossRenderer<>(c,
                new EndCreatureModel(c.bakeLayer(JadeonModel.LAYER), JadeonModel.animations(), com.mmorpg.entity.donjon.JadeonAnims.LENGTH_TICKS,
                        EndCreatureModel.Move.WALK, "tete", 0.3F),
                "jadeon", com.mmorpg.entity.donjon.JadeonAnims.COUNT, com.mmorpg.entity.donjon.JadeonEntity.RENDER_SCALE, 1.6F, 72,
                com.mmorpg.entity.donjon.JadeonEntity.SPIRIT));
        event.registerEntityRenderer(DungeonBossRegistry.ALCHIMERE.get(), c -> new DungeonBossRenderer<>(c,
                new EndCreatureModel(c.bakeLayer(AlchimereModel.LAYER), AlchimereModel.animations(), com.mmorpg.entity.donjon.AlchimereAnims.LENGTH_TICKS,
                        EndCreatureModel.Move.WALK, "tete", 0.3F),
                "alchimere", com.mmorpg.entity.donjon.AlchimereAnims.COUNT, com.mmorpg.entity.donjon.AlchimereEntity.RENDER_SCALE, 1.8F, 72,
                com.mmorpg.entity.donjon.AlchimereEntity.ACID));
        event.registerEntityRenderer(DungeonBossRegistry.WEAK_POINT_BUBBLE.get(), DungeonWeakPointRenderer::abyssBubble);
        event.registerEntityRenderer(DungeonBossRegistry.THALASSAR.get(), c -> new DungeonBossRenderer<>(c,
                new EndCreatureModel(c.bakeLayer(ThalassarModel.LAYER), ThalassarModel.animations(), com.mmorpg.entity.donjon.ThalassarAnims.LENGTH_TICKS,
                        EndCreatureModel.Move.WALK, "tete", 0.3F),
                "thalassar", com.mmorpg.entity.donjon.ThalassarAnims.COUNT, com.mmorpg.entity.donjon.ThalassarEntity.RENDER_SCALE, 2.0F, 72,
                com.mmorpg.entity.donjon.ThalassarEntity.CYAN));
        event.registerEntityRenderer(DungeonBossRegistry.PALIMPSESTE.get(), c -> new DungeonBossRenderer<>(c,
                new EndCreatureModel(c.bakeLayer(PalimpsesteModel.LAYER), PalimpsesteModel.animations(), com.mmorpg.entity.donjon.PalimpsesteAnims.LENGTH_TICKS,
                        EndCreatureModel.Move.WALK, "tete", 0.3F),
                "palimpseste", com.mmorpg.entity.donjon.PalimpsesteAnims.COUNT, com.mmorpg.entity.donjon.PalimpsesteEntity.RENDER_SCALE, 1.8F, 72,
                com.mmorpg.entity.donjon.PalimpsesteEntity.ARCANE));
        event.registerEntityRenderer(DungeonBossRegistry.INVICTUS.get(), c -> new DungeonBossRenderer<>(c,
                new EndCreatureModel(c.bakeLayer(InvictusModel.LAYER), InvictusModel.animations(), com.mmorpg.entity.donjon.InvictusAnims.LENGTH_TICKS,
                        EndCreatureModel.Move.WALK, "tete", 0.3F),
                "invictus", com.mmorpg.entity.donjon.InvictusAnims.COUNT, com.mmorpg.entity.donjon.InvictusEntity.RENDER_SCALE, 2.0F, 72,
                com.mmorpg.entity.donjon.InvictusEntity.GOLD));
        event.registerEntityRenderer(DungeonBossRegistry.CADRAN.get(), c -> new DungeonBossRenderer<>(c,
                new EndCreatureModel(c.bakeLayer(CadranModel.LAYER), CadranModel.animations(), com.mmorpg.entity.donjon.CadranAnims.LENGTH_TICKS,
                        EndCreatureModel.Move.WALK, "tete", 0.3F),
                "cadran", com.mmorpg.entity.donjon.CadranAnims.COUNT, com.mmorpg.entity.donjon.CadranEntity.RENDER_SCALE, 2.0F, 72,
                com.mmorpg.entity.donjon.CadranEntity.AMBER));
        event.registerEntityRenderer(DungeonBossRegistry.CYCLONE.get(), c -> new DungeonBossRenderer<com.mmorpg.entity.donjon.CycloneEntity>(c,
                new EndCreatureModel(c.bakeLayer(CycloneModel.LAYER), CycloneModel.animations(), com.mmorpg.entity.donjon.CycloneAnims.LENGTH_TICKS,
                        EndCreatureModel.Move.WALK, "tete", 0.3F),
                "cyclone", com.mmorpg.entity.donjon.CycloneAnims.COUNT, com.mmorpg.entity.donjon.CycloneEntity.RENDER_SCALE, 2.0F, 72,
                com.mmorpg.entity.donjon.CycloneEntity.BOLT).withExtra((st, ps, o) -> DungeonHazardRenderer.cycloneFunnel(st.ageInTicks, com.mmorpg.entity.donjon.CycloneEntity.RENDER_SCALE, ps, o)));
        event.registerEntityRenderer(DungeonBossRegistry.SILENCE.get(), c -> new DungeonBossRenderer<>(c,
                new EndCreatureModel(c.bakeLayer(SilenceModel.LAYER), SilenceModel.animations(), com.mmorpg.entity.donjon.SilenceAnims.LENGTH_TICKS,
                        EndCreatureModel.Move.WALK, "tete", 0.3F),
                "silence", com.mmorpg.entity.donjon.SilenceAnims.COUNT, com.mmorpg.entity.donjon.SilenceEntity.RENDER_SCALE, 1.8F, 72,
                com.mmorpg.entity.donjon.SilenceEntity.TEAL));
        event.registerEntityRenderer(DungeonBossRegistry.WEAK_POINT_DOUBLE.get(), DungeonWeakPointRenderer::ysoldeDouble);
        event.registerEntityRenderer(DungeonBossRegistry.YSOLDE.get(), c -> new DungeonBossRenderer<>(c,
                new EndCreatureModel(c.bakeLayer(YsoldeModel.LAYER), YsoldeModel.animations(), com.mmorpg.entity.donjon.YsoldeAnims.LENGTH_TICKS,
                        EndCreatureModel.Move.WALK, "tete", 0.4F),
                "ysolde", com.mmorpg.entity.donjon.YsoldeAnims.COUNT, com.mmorpg.entity.donjon.YsoldeEntity.RENDER_SCALE, 1.4F, 72,
                com.mmorpg.entity.donjon.YsoldeEntity.SPECTRE) {
            @Override
            public void extractRenderState(com.mmorpg.entity.donjon.YsoldeEntity e, com.mmorpg.client.model.end.EndCreatureRenderState s, float partial) {
                super.extractRenderState(e, s, partial);
                if (e.balling()) {                                  // au bal, rien ne doit la distinguer de ses doubles
                    s.shield = false;
                    s.charge = 0.0F;
                    s.hasRedOverlay = false;
                    s.walkAnimationSpeed = 0.0F;
                }
            }
        });
    }

    @SubscribeEvent
    public static void layers(EntityRenderersEvent.RegisterLayerDefinitions event) {
        event.registerLayerDefinition(GeodraxModel.LAYER, GeodraxModel::createBodyLayer);
        event.registerLayerDefinition(PyloneGeodeModel.LAYER, PyloneGeodeModel::createBodyLayer);
        event.registerLayerDefinition(MorvranModel.LAYER, MorvranModel::createBodyLayer);
        event.registerLayerDefinition(ClocheBrumeModel.LAYER, ClocheBrumeModel::createBodyLayer);
        event.registerLayerDefinition(MycorhizeModel.LAYER, MycorhizeModel::createBodyLayer);
        event.registerLayerDefinition(BulbeSporeModel.LAYER, BulbeSporeModel::createBodyLayer);
        event.registerLayerDefinition(RonceraineModel.LAYER, RonceraineModel::createBodyLayer);
        event.registerLayerDefinition(LysSolaireModel.LAYER, LysSolaireModel::createBodyLayer);
        event.registerLayerDefinition(VesperalModel.LAYER, VesperalModel::createBodyLayer);
        event.registerLayerDefinition(TuyauOrgueModel.LAYER, TuyauOrgueModel::createBodyLayer);
        event.registerLayerDefinition(FornaxModel.LAYER, FornaxModel::createBodyLayer);
        event.registerLayerDefinition(EnclumeRuniqueModel.LAYER, EnclumeRuniqueModel::createBodyLayer);
        event.registerLayerDefinition(YsoldeModel.LAYER, YsoldeModel::createBodyLayer);
        event.registerLayerDefinition(YsoldeDoubleModel.LAYER, YsoldeDoubleModel::createBodyLayer);
        event.registerLayerDefinition(JadeonModel.LAYER, JadeonModel::createBodyLayer);
        event.registerLayerDefinition(AlchimereModel.LAYER, AlchimereModel::createBodyLayer);
        event.registerLayerDefinition(SceauJadeModel.LAYER, SceauJadeModel::createBodyLayer);
        event.registerLayerDefinition(ThalassarModel.LAYER, ThalassarModel::createBodyLayer);
        event.registerLayerDefinition(PalimpsesteModel.LAYER, PalimpsesteModel::createBodyLayer);
        event.registerLayerDefinition(InvictusModel.LAYER, InvictusModel::createBodyLayer);
        event.registerLayerDefinition(CadranModel.LAYER, CadranModel::createBodyLayer);
        event.registerLayerDefinition(CycloneModel.LAYER, CycloneModel::createBodyLayer);
        event.registerLayerDefinition(SilenceModel.LAYER, SilenceModel::createBodyLayer);
        event.registerLayerDefinition(BulleAbysseModel.LAYER, BulleAbysseModel::createBodyLayer);
    }

    @SubscribeEvent
    public static void particles(RegisterParticleProvidersEvent event) {
        event.registerSpriteSet(DungeonBossRegistry.SHARD.get(), DungeonParticles.ShardProvider::new);
        event.registerSpriteSet(DungeonBossRegistry.GLINT.get(), DungeonParticles.GlintProvider::new);
        event.registerSpriteSet(DungeonBossRegistry.DUST.get(), DungeonParticles.DustProvider::new);
        event.registerSpriteSet(DungeonBossRegistry.SPARK.get(), DungeonParticles.SparkProvider::new);
    }
}
