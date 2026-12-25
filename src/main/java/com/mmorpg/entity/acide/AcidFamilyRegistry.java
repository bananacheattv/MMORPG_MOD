package com.mmorpg.entity.acide;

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
 * Famille du Pallastre (meme style : roche fendue d'acide, cristaux lumineux, epines rayees) : entites, projectiles,
 * zones au sol, sons, particules et oeufs. MMORPG appelle {@link #register(IEventBus)}.
 */
public final class AcidFamilyRegistry {
    public static final DeferredRegister.Entities ENTITIES = DeferredRegister.createEntities(MMORPG.MODID);
    public static final DeferredRegister<SoundEvent> SOUNDS = DeferredRegister.create(Registries.SOUND_EVENT, MMORPG.MODID);
    public static final DeferredRegister<ParticleType<?>> PARTICLES = DeferredRegister.create(Registries.PARTICLE_TYPE, MMORPG.MODID);
    public static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(MMORPG.MODID);

    // ---------------------------------------------------------------------------------------------- commun
    public static final DeferredHolder<EntityType<?>, EntityType<AcidShotEntity>> ACID_SHOT =
            ENTITIES.registerEntityType("tir_acide", AcidShotEntity::new, MobCategory.MISC,
                    b -> b.sized(0.3F, 0.3F).clientTrackingRange(16).updateInterval(1).noSave());
    public static final DeferredHolder<EntityType<?>, EntityType<AcidHazardEntity>> ACID_HAZARD =
            ENTITIES.registerEntityType("zone_acide", AcidHazardEntity::new, MobCategory.MISC,
                    b -> b.sized(1.0F, 0.25F).clientTrackingRange(16).updateInterval(10).fireImmune().noSave());
    /** Spore duveteuse qui derive (nuage de la Veneflore, impacts de graines). */
    public static final DeferredHolder<ParticleType<?>, SimpleParticleType> SPORE = PARTICLES.register("acide_spore", () -> new SimpleParticleType(false));

    /** Ecaille d'aile irisee qui virevolte en tombant (poudre de l'Ailestre). */
    public static final DeferredHolder<ParticleType<?>, SimpleParticleType> SCALE_DUST = PARTICLES.register("acide_ecaille", () -> new SimpleParticleType(false));

    // ---------------------------------------------------------------------------------------------- Veneflore
    public static final DeferredHolder<EntityType<?>, EntityType<VenefloreEntity>> VENEFLORE =
            ENTITIES.registerEntityType("veneflore", VenefloreEntity::new, MobCategory.MONSTER, b -> b.sized(1.0F, 2.1F).clientTrackingRange(16));
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FLORE_SEEDS = sound("veneflore.graines");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FLORE_IMPACT = sound("veneflore.impact");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FLORE_CHARGE = sound("veneflore.charge");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FLORE_SPORES = sound("veneflore.spores");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FLORE_ROOTS = sound("veneflore.racines");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FLORE_HURT = sound("veneflore.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FLORE_DEATH = sound("veneflore.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FLORE_AMBIENT = sound("veneflore.ambiance");
    public static final DeferredItem<SpawnEggItem> VENEFLORE_EGG = ITEMS.registerItem("veneflore_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(VENEFLORE.get())));

    // ---------------------------------------------------------------------------------------------- Ailestre
    public static final DeferredHolder<EntityType<?>, EntityType<AilestreEntity>> AILESTRE =
            ENTITIES.registerEntityType("ailestre", AilestreEntity::new, MobCategory.MONSTER, b -> b.sized(1.1F, 0.8F).clientTrackingRange(16));
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_AILE_POWDER = sound("ailestre.poudre");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_AILE_SHOT = sound("ailestre.ecailles");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_AILE_IMPACT = sound("ailestre.impact");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_AILE_DIVE = sound("ailestre.plongeon");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_AILE_HURT = sound("ailestre.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_AILE_DEATH = sound("ailestre.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_AILE_AMBIENT = sound("ailestre.ambiance");
    public static final DeferredItem<SpawnEggItem> AILESTRE_EGG = ITEMS.registerItem("ailestre_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(AILESTRE.get())));

    // ---------------------------------------------------------------------------------------------- Bourdastre
    public static final DeferredHolder<EntityType<?>, EntityType<BourdastreEntity>> BOURDASTRE =
            ENTITIES.registerEntityType("bourdastre", BourdastreEntity::new, MobCategory.MONSTER, b -> b.sized(0.9F, 0.8F).clientTrackingRange(16));
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BEE_STING = sound("bourdastre.dard");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BEE_SHOT = sound("bourdastre.tir");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BEE_IMPACT = sound("bourdastre.impact");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BEE_BOMB = sound("bourdastre.bombe");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BEE_HONEY = sound("bourdastre.miel");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BEE_HURT = sound("bourdastre.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BEE_DEATH = sound("bourdastre.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BEE_AMBIENT = sound("bourdastre.ambiance");
    public static final DeferredItem<SpawnEggItem> BOURDASTRE_EGG = ITEMS.registerItem("bourdastre_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(BOURDASTRE.get())));

    // ---------------------------------------------------------------------------------------------- Scolastre
    public static final DeferredHolder<EntityType<?>, EntityType<ScolastreEntity>> SCOLASTRE =
            ENTITIES.registerEntityType("scolastre", ScolastreEntity::new, MobCategory.MONSTER, b -> b.sized(1.2F, 0.6F).clientTrackingRange(16));
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SCOLO_BITE = sound("scolastre.morsure");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SCOLO_IMPACT = sound("scolastre.impact");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SCOLO_CHARGE = sound("scolastre.charge");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SCOLO_SPRAY = sound("scolastre.gerbe");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SCOLO_SPLASH = sound("scolastre.eclabousse");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SCOLO_DIG = sound("scolastre.fouir");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SCOLO_EMERGE = sound("scolastre.surgir");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SCOLO_HURT = sound("scolastre.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SCOLO_DEATH = sound("scolastre.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SCOLO_AMBIENT = sound("scolastre.ambiance");
    public static final DeferredItem<SpawnEggItem> SCOLASTRE_EGG = ITEMS.registerItem("scolastre_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(SCOLASTRE.get())));

    // ---------------------------------------------------------------------------------------------- Matriastre (boss)
    public static final DeferredHolder<EntityType<?>, EntityType<MatriastreEntity>> MATRIASTRE =
            ENTITIES.registerEntityType("matriastre", MatriastreEntity::new, MobCategory.MONSTER, b -> b.sized(3.0F, 2.6F).clientTrackingRange(24).fireImmune());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MATRI_ROAR = sound("matriastre.rugissement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MATRI_SCYTHE = sound("matriastre.faux");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MATRI_SLAM = sound("matriastre.choc");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MATRI_CHARGE = sound("matriastre.charge");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MATRI_SPIT = sound("matriastre.crachat");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MATRI_TAIL = sound("matriastre.queue");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MATRI_WINGS = sound("matriastre.ailes");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MATRI_BROOD = sound("matriastre.ponte");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MATRI_RAIN = sound("matriastre.pluie");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MATRI_HURT = sound("matriastre.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MATRI_DEATH = sound("matriastre.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MATRI_AMBIENT = sound("matriastre.ambiance");
    public static final DeferredItem<SpawnEggItem> MATRIASTRE_EGG = ITEMS.registerItem("matriastre_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(MATRIASTRE.get())));

    static {
        ModEntities.SPAWNABLE.put("veneflore", VENEFLORE);
        ModEntities.SPAWNABLE.put("ailestre", AILESTRE);
        ModEntities.SPAWNABLE.put("bourdastre", BOURDASTRE);
        ModEntities.SPAWNABLE.put("scolastre", SCOLASTRE);
        ModEntities.SPAWNABLE.put("matriastre", MATRIASTRE);
    }

    private AcidFamilyRegistry() {
    }

    private static DeferredHolder<SoundEvent, SoundEvent> sound(String name) {
        return SOUNDS.register(name, () -> SoundEvent.createVariableRangeEvent(MMORPG.id(name)));
    }

    public static void register(IEventBus bus) {
        ENTITIES.register(bus);
        SOUNDS.register(bus);
        PARTICLES.register(bus);
        ITEMS.register(bus);
        bus.addListener(AcidFamilyRegistry::attributes);
        bus.addListener(AcidFamilyRegistry::creativeTab);
    }

    private static void attributes(EntityAttributeCreationEvent event) {
        event.put(VENEFLORE.get(), RpgMonster.createAttributes()
                .add(Attributes.MAX_HEALTH, 90)
                .add(Attributes.MOVEMENT_SPEED, 0.0)
                .add(Attributes.KNOCKBACK_RESISTANCE, 1.0)
                .add(Attributes.FOLLOW_RANGE, 20)
                .build());
        event.put(AILESTRE.get(), RpgMonster.createAttributes()
                .add(Attributes.MAX_HEALTH, 70)
                .add(Attributes.MOVEMENT_SPEED, 0.3)
                .add(Attributes.FLYING_SPEED, 0.5)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.2)
                .add(Attributes.FOLLOW_RANGE, 24)
                .build());
        event.put(BOURDASTRE.get(), RpgMonster.createAttributes()
                .add(Attributes.MAX_HEALTH, 55)
                .add(Attributes.MOVEMENT_SPEED, 0.35)
                .add(Attributes.FLYING_SPEED, 0.6)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.1)
                .add(Attributes.FOLLOW_RANGE, 24)
                .build());
        event.put(SCOLASTRE.get(), RpgMonster.createAttributes()
                .add(Attributes.MAX_HEALTH, 85)
                .add(Attributes.MOVEMENT_SPEED, 0.3)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.6)
                .add(Attributes.FOLLOW_RANGE, 24)
                .add(Attributes.STEP_HEIGHT, 1.0)
                .build());
        event.put(MATRIASTRE.get(), com.mmorpg.entity.boss.RpgBoss.createBossAttributes()
                .add(Attributes.MAX_HEALTH, 2200)
                .add(Attributes.MOVEMENT_SPEED, 0.22)
                .add(Attributes.KNOCKBACK_RESISTANCE, 1.0)
                .add(Attributes.STEP_HEIGHT, 1.5)
                .build());
    }

    private static void creativeTab(BuildCreativeModeTabContentsEvent event) {
        if (event.getTabKey() == CreativeModeTabs.SPAWN_EGGS) {
            event.accept(VENEFLORE_EGG.get());
            event.accept(AILESTRE_EGG.get());
            event.accept(BOURDASTRE_EGG.get());
            event.accept(SCOLASTRE_EGG.get());
            event.accept(MATRIASTRE_EGG.get());
        }
    }
}
