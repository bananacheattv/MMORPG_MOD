package com.mmorpg.entity.end;

import com.mmorpg.MMORPG;
import com.mmorpg.entity.RpgMonster;
import com.mmorpg.registry.ModEntities;
import net.minecraft.core.particles.ParticleType;
import net.minecraft.core.particles.SimpleParticleType;
import net.minecraft.core.registries.Registries;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraft.world.item.SpawnEggItem;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.BuildCreativeModeTabContentsEvent;
import net.neoforged.neoforge.event.entity.EntityAttributeCreationEvent;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

/**
 * Famille de l'End (obsidienne etoilee, pierre de l'End, purpur, cristaux de chorus, energie du neant) : entites, projectiles,
 * zones au sol, sons, particules et oeufs. MMORPG appelle {@link #register(IEventBus)}.
 */
public final class EndFamilyRegistry {
    public static final DeferredRegister.Entities ENTITIES = DeferredRegister.createEntities(MMORPG.MODID);
    public static final DeferredRegister<SoundEvent> SOUNDS = DeferredRegister.create(Registries.SOUND_EVENT, MMORPG.MODID);
    public static final DeferredRegister<ParticleType<?>> PARTICLES = DeferredRegister.create(Registries.PARTICLE_TYPE, MMORPG.MODID);
    public static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(MMORPG.MODID);

    // ---------------------------------------------------------------------------------------------- commun
    public static final DeferredHolder<EntityType<?>, EntityType<EndHazardEntity>> END_HAZARD =
            ENTITIES.registerEntityType("zone_end", EndHazardEntity::new, MobCategory.MISC,
                    b -> b.sized(1.0F, 0.25F).clientTrackingRange(16).updateInterval(10).fireImmune().noSave());
    public static final DeferredHolder<EntityType<?>, EntityType<EndShotEntity>> END_SHOT =
            ENTITIES.registerEntityType("tir_end", EndShotEntity::new, MobCategory.MISC,
                    b -> b.sized(0.4F, 0.4F).clientTrackingRange(16).updateInterval(1).noSave());
    /** Flammeche de neant violette qui monte en ondulant et s'eteint. */
    public static final DeferredHolder<ParticleType<?>, SimpleParticleType> VOID_WISP = PARTICLES.register("end_neant", () -> new SimpleParticleType(false));
    /** Eclat d'obsidienne qui saute, tournoie et rebondit au sol. */
    public static final DeferredHolder<ParticleType<?>, SimpleParticleType> OBSIDIAN_CHIP = PARTICLES.register("end_eclat", () -> new SimpleParticleType(false));
    /** Poussiere de pierre de l'End qui s'etale et retombe. */
    public static final DeferredHolder<ParticleType<?>, SimpleParticleType> END_DUST = PARTICLES.register("end_poussiere", () -> new SimpleParticleType(false));
    /** Etincelle d'etoile qui scintille (croix lumineuse) et s'eteint sur place. */
    public static final DeferredHolder<ParticleType<?>, SimpleParticleType> STAR_SPARK = PARTICLES.register("end_etincelle", () -> new SimpleParticleType(false));
    /** Grosse flamme de neant (souffle) : enfle, roule et se dissipe. */
    public static final DeferredHolder<ParticleType<?>, SimpleParticleType> VOID_FLAME = PARTICLES.register("end_flamme", () -> new SimpleParticleType(false));
    /** Le corps d'un mob de la famille se brise et son neant se dissipe. */
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_VOID_COLLAPSE = sound("end.dissipation");

    // ---------------------------------------------------------------------------------------------- Dracith
    public static final DeferredHolder<EntityType<?>, EntityType<DracithEntity>> DRACITH =
            ENTITIES.registerEntityType("dracith", DracithEntity::new, MobCategory.MONSTER, b -> b.sized(1.1F, 0.9F).clientTrackingRange(16));
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_DRAC_FLAP = sound("dracith.battement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_DRAC_HURT = sound("dracith.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_DRAC_INHALE = sound("dracith.inspire");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_DRAC_BREATH = sound("dracith.souffle");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_DRAC_ORB = sound("dracith.boule");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_DRAC_BURST = sound("dracith.eclat");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_DRAC_POOL = sound("dracith.nappe");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_DRAC_DASH = sound("dracith.ruee");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_DRAC_BITE = sound("dracith.morsure");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_DRAC_DEATH = sound("dracith.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_DRAC_AMBIENT = sound("dracith.ambiance");
    public static final DeferredItem<SpawnEggItem> DRACITH_EGG = ITEMS.registerItem("dracith_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(DRACITH.get())));

    // ---------------------------------------------------------------------------------------------- Necrith
    public static final DeferredHolder<EntityType<?>, EntityType<NecrithEntity>> NECRITH =
            ENTITIES.registerEntityType("necrith", NecrithEntity::new, MobCategory.MONSTER, b -> b.sized(0.8F, 2.2F).clientTrackingRange(16));
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_NEC_ORB = sound("necrith.orbe");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_NEC_IMPACT = sound("necrith.impact");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_NEC_CHANT = sound("necrith.incantation");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_NEC_RIFT = sound("necrith.faille");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_NEC_SPIKES = sound("necrith.pointes");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_NEC_VANISH = sound("necrith.disparition");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_NEC_APPEAR = sound("necrith.apparition");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_NEC_NOVA = sound("necrith.nova");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_NEC_DRIFT = sound("necrith.flottement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_NEC_HURT = sound("necrith.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_NEC_DEATH = sound("necrith.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_NEC_AMBIENT = sound("necrith.ambiance");
    public static final DeferredItem<SpawnEggItem> NECRITH_EGG = ITEMS.registerItem("necrith_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(NECRITH.get())));

    // ---------------------------------------------------------------------------------------------- Golith
    public static final DeferredHolder<EntityType<?>, EntityType<GolithEntity>> GOLITH =
            ENTITIES.registerEntityType("golith", GolithEntity::new, MobCategory.MONSTER, b -> b.sized(1.6F, 2.7F).clientTrackingRange(16));
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GOL_STEP = sound("golith.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GOL_FISTS = sound("golith.poings");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GOL_WAVE = sound("golith.onde");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GOL_TEAR = sound("golith.arrache");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GOL_THROW = sound("golith.lancer");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GOL_ROCK = sound("golith.rocher");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GOL_SPIKES = sound("golith.pics");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GOL_RUMBLE = sound("golith.grondement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GOL_HURT = sound("golith.degats");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GOL_DEATH = sound("golith.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GOL_AMBIENT = sound("golith.ambiance");
    public static final DeferredItem<SpawnEggItem> GOLITH_EGG = ITEMS.registerItem("golith_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(GOLITH.get())));

    // ---------------------------------------------------------------------------------------------- Javelith
    public static final DeferredHolder<EntityType<?>, EntityType<JavelithEntity>> JAVELITH =
            ENTITIES.registerEntityType("javelith", JavelithEntity::new, MobCategory.MONSTER, b -> b.sized(0.7F, 2.2F).clientTrackingRange(16));
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_JAV_THROW = sound("javelith.javelot");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_JAV_IMPACT = sound("javelith.impact");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_JAV_FAN = sound("javelith.eventail");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_JAV_SHARD = sound("javelith.eclat");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_JAV_BEACON = sound("javelith.balise");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_JAV_BLINK = sound("javelith.saut");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_JAV_LAND = sound("javelith.reception");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_JAV_STEP = sound("javelith.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_JAV_HURT = sound("javelith.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_JAV_DEATH = sound("javelith.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_JAV_AMBIENT = sound("javelith.ambiance");
    public static final DeferredItem<SpawnEggItem> JAVELITH_EGG = ITEMS.registerItem("javelith_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(JAVELITH.get())));

    // ---------------------------------------------------------------------------------------------- Fendith
    public static final DeferredHolder<EntityType<?>, EntityType<FendithEntity>> FENDITH =
            ENTITIES.registerEntityType("fendith", FendithEntity::new, MobCategory.MONSTER, b -> b.sized(0.7F, 2.0F).clientTrackingRange(16));
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FEN_SLASH = sound("fendith.taillade");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FEN_HIT = sound("fendith.touche");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FEN_VANISH = sound("fendith.disparition");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FEN_THRUST = sound("fendith.estoc");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FEN_SPIN = sound("fendith.tourbillon");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FEN_STEP = sound("fendith.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FEN_HURT = sound("fendith.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FEN_DEATH = sound("fendith.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FEN_AMBIENT = sound("fendith.ambiance");
    public static final DeferredItem<SpawnEggItem> FENDITH_EGG = ITEMS.registerItem("fendith_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(FENDITH.get())));

    // ---------------------------------------------------------------------------------------------- Nihilarque (boss)
    public static final DeferredHolder<EntityType<?>, EntityType<NihilarqueEntity>> NIHILARQUE =
            ENTITIES.registerEntityType("nihilarque", NihilarqueEntity::new, MobCategory.MONSTER, b -> b.sized(3.6F, 9.2F).clientTrackingRange(32));
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARC_WAKE = sound("nihilarque.eveil");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARC_ROAR = sound("nihilarque.rugissement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARC_SWEEP = sound("nihilarque.fauchage");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARC_ORBS = sound("nihilarque.orbes");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARC_RIFTS = sound("nihilarque.failles");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARC_SPIKES = sound("nihilarque.pics");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARC_CALL = sound("nihilarque.appel");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARC_SINGULARITY = sound("nihilarque.singularite");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARC_IMPLODE = sound("nihilarque.implosion");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARC_FLOAT = sound("nihilarque.flottement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARC_HURT = sound("nihilarque.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARC_DEATH = sound("nihilarque.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARC_AMBIENT = sound("nihilarque.ambiance");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARC_BEAM = sound("nihilarque.rayon");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARC_METEORS = sound("nihilarque.meteores");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARC_STAR = sound("nihilarque.impact_etoile");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARC_AEGIS = sound("nihilarque.egide");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARC_AEGIS_HIT = sound("nihilarque.egide_coup");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARC_ANCHOR = sound("nihilarque.ancre");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARC_ANCHOR_BREAK = sound("nihilarque.ancre_brisee");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARC_COLLAPSE = sound("nihilarque.effondrement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARC_HEART = sound("nihilarque.coeur");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARC_CATACLYSM = sound("nihilarque.cataclysme");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARC_TRANSFORM = sound("nihilarque.transformation");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARC_ULTIMATE = sound("nihilarque.ultime");
    /** Points faibles du Nihilarque : cristaux d'ancrage de l'egide et coeur expose. */
    public static final DeferredHolder<EntityType<?>, EntityType<NihilarqueWeakPoint>> WEAK_POINT =
            ENTITIES.registerEntityType("nihilarque_point_faible", NihilarqueWeakPoint::new, MobCategory.MISC, b -> b.sized(1.6F, 3.6F).clientTrackingRange(24));
    public static final DeferredItem<SpawnEggItem> NIHILARQUE_EGG = ITEMS.registerItem("nihilarque_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(NIHILARQUE.get())));

    static {
        ModEntities.SPAWNABLE.put("dracith", DRACITH);
        ModEntities.SPAWNABLE.put("necrith", NECRITH);
        ModEntities.SPAWNABLE.put("golith", GOLITH);
        ModEntities.SPAWNABLE.put("javelith", JAVELITH);
        ModEntities.SPAWNABLE.put("fendith", FENDITH);
        ModEntities.SPAWNABLE.put("nihilarque", NIHILARQUE);
    }

    private EndFamilyRegistry() {
    }

    private static DeferredHolder<SoundEvent, SoundEvent> sound(String name) {
        return SOUNDS.register(name, () -> SoundEvent.createVariableRangeEvent(MMORPG.id(name)));
    }

    public static void register(IEventBus bus) {
        ENTITIES.register(bus);
        SOUNDS.register(bus);
        PARTICLES.register(bus);
        ITEMS.register(bus);
        bus.addListener(EndFamilyRegistry::attributes);
        bus.addListener(EndFamilyRegistry::golithAttributes);
        bus.addListener(EndFamilyRegistry::creativeTab);
    }

    private static void attributes(EntityAttributeCreationEvent event) {
        event.put(DRACITH.get(), RpgMonster.createAttributes()
                .add(Attributes.MAX_HEALTH, 55)
                .add(Attributes.MOVEMENT_SPEED, 0.3)
                .add(Attributes.FLYING_SPEED, 0.45)
                .add(Attributes.FOLLOW_RANGE, 32)
                .build());
        event.put(NECRITH.get(), RpgMonster.createAttributes()
                .add(Attributes.MAX_HEALTH, 48)
                .add(Attributes.MOVEMENT_SPEED, 0.26)
                .add(Attributes.FOLLOW_RANGE, 32)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.3)
                .build());
    }

    private static void golithAttributes(EntityAttributeCreationEvent event) {
        event.put(GOLITH.get(), RpgMonster.createAttributes()
                .add(Attributes.MAX_HEALTH, 110)
                .add(Attributes.MOVEMENT_SPEED, 0.2)
                .add(Attributes.FOLLOW_RANGE, 32)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.9)
                .add(Attributes.ARMOR, 6)
                .build());
        event.put(JAVELITH.get(), RpgMonster.createAttributes()
                .add(Attributes.MAX_HEALTH, 50)
                .add(Attributes.MOVEMENT_SPEED, 0.29)
                .add(Attributes.FOLLOW_RANGE, 32)
                .add(Attributes.ARMOR, 4)
                .build());
        event.put(NIHILARQUE.get(), com.mmorpg.entity.boss.RpgBoss.createBossAttributes()
                .add(Attributes.MAX_HEALTH, 2800)
                .add(Attributes.MOVEMENT_SPEED, 0.23)
                .add(Attributes.ARMOR, 10)
                .add(Attributes.KNOCKBACK_RESISTANCE, 1.0)
                .add(Attributes.STEP_HEIGHT, 1.0)
                .build());
        event.put(WEAK_POINT.get(), NihilarqueWeakPoint.createAttributes().build());
        event.put(FENDITH.get(), RpgMonster.createAttributes()
                .add(Attributes.MAX_HEALTH, 60)
                .add(Attributes.MOVEMENT_SPEED, 0.33)
                .add(Attributes.FOLLOW_RANGE, 32)
                .add(Attributes.ARMOR, 4)
                .build());
    }

    private static void creativeTab(BuildCreativeModeTabContentsEvent event) {
        if (event.getTabKey() == CreativeModeTabs.SPAWN_EGGS) {
            event.accept(DRACITH_EGG.get());
            event.accept(NECRITH_EGG.get());
            event.accept(GOLITH_EGG.get());
            event.accept(JAVELITH_EGG.get());
            event.accept(FENDITH_EGG.get());
            event.accept(NIHILARQUE_EGG.get());
        }
    }
}
