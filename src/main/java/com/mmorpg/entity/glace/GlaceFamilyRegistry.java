package com.mmorpg.entity.glace;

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
 * Famille des glaces (betes du grand nord touchees par le givre : fourrure blanche, cristaux de glace, givre bleu pale) :
 * entites, zones au sol, projectiles, sons, particules et oeufs. MMORPG appelle {@link #register(IEventBus)}.
 */
public final class GlaceFamilyRegistry {
    public static final DeferredRegister.Entities ENTITIES = DeferredRegister.createEntities(MMORPG.MODID);
    public static final DeferredRegister<SoundEvent> SOUNDS = DeferredRegister.create(Registries.SOUND_EVENT, MMORPG.MODID);
    public static final DeferredRegister<ParticleType<?>> PARTICLES = DeferredRegister.create(Registries.PARTICLE_TYPE, MMORPG.MODID);
    public static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(MMORPG.MODID);

    // ---------------------------------------------------------------------------------------------- commun
    public static final DeferredHolder<EntityType<?>, EntityType<FrostHazardEntity>> FROST_HAZARD =
            ENTITIES.registerEntityType("zone_glace", FrostHazardEntity::new, MobCategory.MISC,
                    b -> b.sized(1.0F, 0.25F).clientTrackingRange(16).updateInterval(10).fireImmune().noSave());
    public static final DeferredHolder<EntityType<?>, EntityType<FrostShotEntity>> FROST_SHOT =
            ENTITIES.registerEntityType("tir_glace", FrostShotEntity::new, MobCategory.MISC,
                    b -> b.sized(0.7F, 0.7F).clientTrackingRange(16).updateInterval(1).noSave());
    /** Flocon qui tombe en tournoyant et se pose. */
    public static final DeferredHolder<ParticleType<?>, SimpleParticleType> FLAKE = PARTICLES.register("glace_flocon", () -> new SimpleParticleType(false));
    /** Bouffee de neige poudreuse qui s'etale et retombe. */
    public static final DeferredHolder<ParticleType<?>, SimpleParticleType> SNOW_PUFF = PARTICLES.register("glace_neige", () -> new SimpleParticleType(false));
    /** Eclat de glace translucide qui saute, tournoie et rebondit. */
    public static final DeferredHolder<ParticleType<?>, SimpleParticleType> ICE_SHARD = PARTICLES.register("glace_eclat", () -> new SimpleParticleType(false));
    /** Paillette de givre lumineuse qui scintille et s'eteint. */
    public static final DeferredHolder<ParticleType<?>, SimpleParticleType> FROST_SPARK = PARTICLES.register("glace_givre", () -> new SimpleParticleType(false));
    /** Souffle glace : volute de brume froide qui se dilate. */
    public static final DeferredHolder<ParticleType<?>, SimpleParticleType> FROST_BREATH = PARTICLES.register("glace_souffle", () -> new SimpleParticleType(false));
    /** Le corps gele d'un mob de la famille eclate en glace. */
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SHATTER = sound("glace.eclatement");

    // ---------------------------------------------------------------------------------------------- Cervigel
    public static final DeferredHolder<EntityType<?>, EntityType<CervigelEntity>> CERVIGEL =
            ENTITIES.registerEntityType("cervigel", CervigelEntity::new, MobCategory.MONSTER, b -> b.sized(1.1F, 2.0F).clientTrackingRange(16));
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CERF_ANTLERS = sound("cervigel.bois");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CERF_PAW = sound("cervigel.grattement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CERF_CHARGE = sound("cervigel.charge");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CERF_RAM = sound("cervigel.choc");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CERF_REAR = sound("cervigel.cabre");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CERF_SPIKES = sound("cervigel.pics");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CERF_BELL = sound("cervigel.brame");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CERF_STEP = sound("cervigel.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CERF_HURT = sound("cervigel.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CERF_DEATH = sound("cervigel.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CERF_AMBIENT = sound("cervigel.ambiance");
    public static final DeferredItem<SpawnEggItem> CERVIGEL_EGG = ITEMS.registerItem("cervigel_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(CERVIGEL.get())));

    // ---------------------------------------------------------------------------------------------- Yetigel
    public static final DeferredHolder<EntityType<?>, EntityType<YetigelEntity>> YETIGEL =
            ENTITIES.registerEntityType("yetigel", YetigelEntity::new, MobCategory.MONSTER, b -> b.sized(1.5F, 2.6F).clientTrackingRange(16));
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_YETI_POUND = sound("yetigel.poings");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_YETI_RIP = sound("yetigel.arrache");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_YETI_THROW = sound("yetigel.lancer");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_YETI_SMASH = sound("yetigel.fracas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_YETI_LEAP = sound("yetigel.bond");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_YETI_QUAKE = sound("yetigel.onde");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_YETI_ROAR = sound("yetigel.rugissement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_YETI_STEP = sound("yetigel.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_YETI_HURT = sound("yetigel.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_YETI_DEATH = sound("yetigel.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_YETI_AMBIENT = sound("yetigel.ambiance");
    public static final DeferredItem<SpawnEggItem> YETIGEL_EGG = ITEMS.registerItem("yetigel_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(YETIGEL.get())));

    // ---------------------------------------------------------------------------------------------- Oursigel
    public static final DeferredHolder<EntityType<?>, EntityType<OursigelEntity>> OURSIGEL =
            ENTITIES.registerEntityType("oursigel", OursigelEntity::new, MobCategory.MONSTER, b -> b.sized(1.5F, 1.6F).clientTrackingRange(16));
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_OURS_CLAWS = sound("oursigel.griffes");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_OURS_INHALE = sound("oursigel.inspire");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_OURS_BREATH = sound("oursigel.souffle");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_OURS_SCRAPE = sound("oursigel.gratte");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_OURS_VOLLEY = sound("oursigel.rafale");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_OURS_SHARD = sound("oursigel.eclat");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_OURS_GROWL = sound("oursigel.grognement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_OURS_STEP = sound("oursigel.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_OURS_HURT = sound("oursigel.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_OURS_DEATH = sound("oursigel.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_OURS_AMBIENT = sound("oursigel.ambiance");
    public static final DeferredItem<SpawnEggItem> OURSIGEL_EGG = ITEMS.registerItem("oursigel_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(OURSIGEL.get())));

    // ---------------------------------------------------------------------------------------------- Hermigel
    public static final DeferredHolder<EntityType<?>, EntityType<HermigelEntity>> HERMIGEL =
            ENTITIES.registerEntityType("hermigel", HermigelEntity::new, MobCategory.MONSTER, b -> b.sized(1.1F, 0.95F).clientTrackingRange(16));
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_HERM_BITE = sound("hermigel.morsure");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_HERM_DIVE = sound("hermigel.plonge");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_HERM_DIG = sound("hermigel.creuse");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_HERM_BURST = sound("hermigel.surgit");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_HERM_SPIN = sound("hermigel.vrille");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_HERM_SLASH = sound("hermigel.entaille");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_HERM_HISS = sound("hermigel.feulement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_HERM_STEP = sound("hermigel.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_HERM_HURT = sound("hermigel.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_HERM_DEATH = sound("hermigel.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_HERM_AMBIENT = sound("hermigel.ambiance");
    public static final DeferredItem<SpawnEggItem> HERMIGEL_EGG = ITEMS.registerItem("hermigel_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(HERMIGEL.get())));

    // ---------------------------------------------------------------------------------------------- Harfangel
    public static final DeferredHolder<EntityType<?>, EntityType<HarfangelEntity>> HARFANGEL =
            ENTITIES.registerEntityType("harfangel", HarfangelEntity::new, MobCategory.MONSTER, b -> b.sized(1.1F, 1.3F).clientTrackingRange(16));
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_HARF_FLAP = sound("harfangel.battement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_HARF_HOOT = sound("harfangel.hululement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_HARF_DIVE = sound("harfangel.pique");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_HARF_TALONS = sound("harfangel.serres");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_HARF_GUST = sound("harfangel.bourrasque");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_HARF_GAZE = sound("harfangel.regard");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_HARF_FREEZE = sound("harfangel.gel");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_HARF_HURT = sound("harfangel.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_HARF_DEATH = sound("harfangel.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_HARF_AMBIENT = sound("harfangel.ambiance");
    public static final DeferredItem<SpawnEggItem> HARFANGEL_EGG = ITEMS.registerItem("harfangel_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(HARFANGEL.get())));

    // ---------------------------------------------------------------------------------------------- Borealis (boss)
    public static final DeferredHolder<EntityType<?>, EntityType<BorealisEntity>> BOREALIS =
            ENTITIES.registerEntityType("borealis", BorealisEntity::new, MobCategory.MONSTER, b -> b.sized(2.6F, 3.4F).clientTrackingRange(24));
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BOR_WAKE = sound("borealis.eveil");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BOR_TRUMPET = sound("borealis.barrissement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BOR_TUSKS = sound("borealis.defenses");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BOR_CRACK = sound("borealis.fracas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BOR_BLAST = sound("borealis.souffle");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BOR_CHARGE = sound("borealis.charge");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BOR_HAIL = sound("borealis.grele");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BOR_BLOCK = sound("borealis.bloc");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BOR_WINTER = sound("borealis.hiver");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BOR_STEP = sound("borealis.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BOR_HURT = sound("borealis.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BOR_DEATH = sound("borealis.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BOR_AMBIENT = sound("borealis.ambiance");
    public static final DeferredItem<SpawnEggItem> BOREALIS_EGG = ITEMS.registerItem("borealis_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(BOREALIS.get())));

    static {
        ModEntities.SPAWNABLE.put("borealis", BOREALIS);
        ModEntities.SPAWNABLE.put("harfangel", HARFANGEL);
        ModEntities.SPAWNABLE.put("hermigel", HERMIGEL);
        ModEntities.SPAWNABLE.put("oursigel", OURSIGEL);
        ModEntities.SPAWNABLE.put("cervigel", CERVIGEL);
        ModEntities.SPAWNABLE.put("yetigel", YETIGEL);
    }

    private GlaceFamilyRegistry() {
    }

    private static DeferredHolder<SoundEvent, SoundEvent> sound(String name) {
        return SOUNDS.register(name, () -> SoundEvent.createVariableRangeEvent(MMORPG.id(name)));
    }

    public static void register(IEventBus bus) {
        ENTITIES.register(bus);
        SOUNDS.register(bus);
        PARTICLES.register(bus);
        ITEMS.register(bus);
        bus.addListener(GlaceFamilyRegistry::attributes);
        bus.addListener(GlaceFamilyRegistry::creativeTab);
    }

    private static void attributes(EntityAttributeCreationEvent event) {
        event.put(CERVIGEL.get(), RpgMonster.createAttributes()
                .add(Attributes.MAX_HEALTH, 75)
                .add(Attributes.MOVEMENT_SPEED, 0.3)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.3)
                .add(Attributes.FOLLOW_RANGE, 28)
                .add(Attributes.STEP_HEIGHT, 1.0)
                .build());
        event.put(BOREALIS.get(), com.mmorpg.entity.boss.RpgBoss.createBossAttributes()
                .add(Attributes.MAX_HEALTH, 2500)
                .add(Attributes.MOVEMENT_SPEED, 0.22)
                .add(Attributes.ARMOR, 10)
                .add(Attributes.KNOCKBACK_RESISTANCE, 1.0)
                .add(Attributes.STEP_HEIGHT, 1.0)
                .build());
        event.put(HARFANGEL.get(), RpgMonster.createAttributes()
                .add(Attributes.MAX_HEALTH, 60)
                .add(Attributes.MOVEMENT_SPEED, 0.3)
                .add(Attributes.FLYING_SPEED, 0.6)
                .add(Attributes.FOLLOW_RANGE, 32)
                .build());
        event.put(HERMIGEL.get(), RpgMonster.createAttributes()
                .add(Attributes.MAX_HEALTH, 45)
                .add(Attributes.MOVEMENT_SPEED, 0.36)
                .add(Attributes.FOLLOW_RANGE, 28)
                .add(Attributes.STEP_HEIGHT, 1.0)
                .build());
        event.put(OURSIGEL.get(), RpgMonster.createAttributes()
                .add(Attributes.MAX_HEALTH, 95)
                .add(Attributes.MOVEMENT_SPEED, 0.29)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.5)
                .add(Attributes.FOLLOW_RANGE, 28)
                .add(Attributes.STEP_HEIGHT, 1.0)
                .build());
        event.put(YETIGEL.get(), RpgMonster.createAttributes()
                .add(Attributes.MAX_HEALTH, 110)
                .add(Attributes.MOVEMENT_SPEED, 0.27)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.6)
                .add(Attributes.FOLLOW_RANGE, 28)
                .add(Attributes.STEP_HEIGHT, 1.0)
                .build());
    }

    private static void creativeTab(BuildCreativeModeTabContentsEvent event) {
        if (event.getTabKey() == CreativeModeTabs.SPAWN_EGGS) {
            event.accept(CERVIGEL_EGG.get());
            event.accept(YETIGEL_EGG.get());
            event.accept(OURSIGEL_EGG.get());
            event.accept(HERMIGEL_EGG.get());
            event.accept(HARFANGEL_EGG.get());
            event.accept(BOREALIS_EGG.get());
        }
    }
}
