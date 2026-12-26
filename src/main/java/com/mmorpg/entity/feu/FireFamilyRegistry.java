package com.mmorpg.entity.feu;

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
 * Famille de feu (basalte fendu de magma, flammes, cendres, laiton bruni) : entites, projectiles, zones, sons, particules et
 * oeufs. MMORPG appelle {@link #register(IEventBus)}.
 */
public final class FireFamilyRegistry {
    public static final DeferredRegister.Entities ENTITIES = DeferredRegister.createEntities(MMORPG.MODID);
    public static final DeferredRegister<SoundEvent> SOUNDS = DeferredRegister.create(Registries.SOUND_EVENT, MMORPG.MODID);
    public static final DeferredRegister<ParticleType<?>> PARTICLES = DeferredRegister.create(Registries.PARTICLE_TYPE, MMORPG.MODID);
    public static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(MMORPG.MODID);

    // ---------------------------------------------------------------------------------------------- commun
    public static final DeferredHolder<EntityType<?>, EntityType<FireHazardEntity>> FIRE_HAZARD =
            ENTITIES.registerEntityType("zone_feu", FireHazardEntity::new, MobCategory.MISC,
                    b -> b.sized(1.0F, 0.25F).clientTrackingRange(16).updateInterval(10).fireImmune().noSave());
    public static final DeferredHolder<EntityType<?>, EntityType<FireShotEntity>> FIRE_SHOT =
            ENTITIES.registerEntityType("tir_feu", FireShotEntity::new, MobCategory.MISC,
                    b -> b.sized(0.4F, 0.4F).clientTrackingRange(16).updateInterval(1).fireImmune().noSave());
    /** Braise : etincelle incandescente qui monte en tourbillonnant, palit et s'eteint. */
    public static final DeferredHolder<ParticleType<?>, SimpleParticleType> EMBER = PARTICLES.register("feu_braise", () -> new SimpleParticleType(false));
    /** Fumee noire qui monte en gonflant et s'effiloche. */
    public static final DeferredHolder<ParticleType<?>, SimpleParticleType> SMOKE = PARTICLES.register("feu_fumee", () -> new SimpleParticleType(false));
    /** Flocon de cendre qui retombe en voletant. */
    public static final DeferredHolder<ParticleType<?>, SimpleParticleType> ASH = PARTICLES.register("feu_cendre", () -> new SimpleParticleType(false));
    /** Langue de flamme (4 images, de la flamme vive a la braise). */
    public static final DeferredHolder<ParticleType<?>, SimpleParticleType> FLAME = PARTICLES.register("feu_flamme", () -> new SimpleParticleType(false));
    /** Un mob de la famille s'eteint (souffle, braises, cendres qui retombent). */
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_EXTINCTION = sound("feu.extinction");

    // ---------------------------------------------------------------------------------------------- Djinnar
    public static final DeferredHolder<EntityType<?>, EntityType<DjinnarEntity>> DJINNAR =
            ENTITIES.registerEntityType("djinnar", DjinnarEntity::new, MobCategory.MONSTER, b -> b.sized(0.9F, 2.4F).clientTrackingRange(16).fireImmune());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_DJINN_WHIP = sound("djinnar.fouet");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_DJINN_ORBS = sound("djinnar.orbes");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_DJINN_SHOT = sound("djinnar.tir");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_DJINN_BURST = sound("djinnar.explosion");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_DJINN_PILLAR = sound("djinnar.colonne");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_DJINN_ERUPT = sound("djinnar.eruption");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_DJINN_VANISH = sound("djinnar.mirage");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_DJINN_APPEAR = sound("djinnar.retour");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_DJINN_LAUGH = sound("djinnar.rire");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_DJINN_HURT = sound("djinnar.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_DJINN_DEATH = sound("djinnar.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_DJINN_AMBIENT = sound("djinnar.ambiance");
    public static final DeferredItem<SpawnEggItem> DJINNAR_EGG = ITEMS.registerItem("djinnar_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(DJINNAR.get())));

    // ---------------------------------------------------------------------------------------------- Magmasaure
    public static final DeferredHolder<EntityType<?>, EntityType<MagmasaureEntity>> MAGMASAURE =
            ENTITIES.registerEntityType("magmasaure", MagmasaureEntity::new, MobCategory.MONSTER, b -> b.sized(2.2F, 1.9F).clientTrackingRange(16).fireImmune());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MAG_BITE = sound("magmasaure.morsure");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MAG_TAIL = sound("magmasaure.queue");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MAG_IMPACT = sound("magmasaure.impact");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MAG_THROAT = sound("magmasaure.gorge");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MAG_SPIT = sound("magmasaure.crachat");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MAG_POOL = sound("magmasaure.flaque");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MAG_REAR = sound("magmasaure.cabre");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MAG_ERUPT = sound("magmasaure.eruption");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MAG_STEP = sound("magmasaure.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MAG_HURT = sound("magmasaure.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MAG_DEATH = sound("magmasaure.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MAG_AMBIENT = sound("magmasaure.ambiance");
    public static final DeferredItem<SpawnEggItem> MAGMASAURE_EGG = ITEMS.registerItem("magmasaure_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(MAGMASAURE.get())));

    // ---------------------------------------------------------------------------------------------- Corbrase
    public static final DeferredHolder<EntityType<?>, EntityType<CorbraseEntity>> CORBRASE =
            ENTITIES.registerEntityType("corbrase", CorbraseEntity::new, MobCategory.MONSTER, b -> b.sized(0.85F, 0.7F).clientTrackingRange(16).fireImmune());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CROW_FLAP = sound("corbrase.battement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CROW_CAW = sound("corbrase.croa");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CROW_DIVE = sound("corbrase.pique");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CROW_PECK = sound("corbrase.bec");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CROW_FEATHERS = sound("corbrase.plumes");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CROW_FEATHER_HIT = sound("corbrase.impact");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CROW_IGNITE = sound("corbrase.embrasement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CROW_COMET = sound("corbrase.comete");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CROW_HURT = sound("corbrase.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CROW_DEATH = sound("corbrase.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CROW_AMBIENT = sound("corbrase.ambiance");
    public static final DeferredItem<SpawnEggItem> CORBRASE_EGG = ITEMS.registerItem("corbrase_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(CORBRASE.get())));

    // ---------------------------------------------------------------------------------------------- Serpyre
    public static final DeferredHolder<EntityType<?>, EntityType<SerpyreEntity>> SERPYRE =
            ENTITIES.registerEntityType("serpyre", SerpyreEntity::new, MobCategory.MONSTER, b -> b.sized(1.3F, 1.5F).clientTrackingRange(16).fireImmune());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SNAKE_HISS = sound("serpyre.sifflement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SNAKE_HOOD = sound("serpyre.capuchon");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SNAKE_BITE = sound("serpyre.morsure");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SNAKE_BREATH = sound("serpyre.souffle");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SNAKE_DIG = sound("serpyre.fouir");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SNAKE_RUMBLE = sound("serpyre.grondement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SNAKE_EMERGE = sound("serpyre.jaillir");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SNAKE_SLITHER = sound("serpyre.rampe");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SNAKE_HURT = sound("serpyre.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SNAKE_DEATH = sound("serpyre.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SNAKE_AMBIENT = sound("serpyre.ambiance");
    public static final DeferredItem<SpawnEggItem> SERPYRE_EGG = ITEMS.registerItem("serpyre_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(SERPYRE.get())));

    // ---------------------------------------------------------------------------------------------- Molossard
    public static final DeferredHolder<EntityType<?>, EntityType<MolossardEntity>> MOLOSSARD =
            ENTITIES.registerEntityType("molossard", MolossardEntity::new, MobCategory.MONSTER, b -> b.sized(1.3F, 1.5F).clientTrackingRange(16).fireImmune());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_HOUND_BITE = sound("molossard.crocs");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_HOUND_GROWL = sound("molossard.grognement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_HOUND_BARK = sound("molossard.aboiement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_HOUND_RUSH = sound("molossard.ruee");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_HOUND_RAM = sound("molossard.choc");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_HOUND_BLAZE = sound("molossard.embrasement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_HOUND_RING = sound("molossard.anneau");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_HOUND_STEP = sound("molossard.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_HOUND_HURT = sound("molossard.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_HOUND_DEATH = sound("molossard.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_HOUND_AMBIENT = sound("molossard.ambiance");
    public static final DeferredItem<SpawnEggItem> MOLOSSARD_EGG = ITEMS.registerItem("molossard_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(MOLOSSARD.get())));

    // ---------------------------------------------------------------------------------------------- Volcarion (boss)
    public static final DeferredHolder<EntityType<?>, EntityType<VolcarionEntity>> VOLCARION =
            ENTITIES.registerEntityType("volcarion", VolcarionEntity::new, MobCategory.MONSTER, b -> b.sized(2.4F, 4.6F).clientTrackingRange(24).fireImmune());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BOSS_WAKE = sound("volcarion.eveil");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BOSS_ROAR = sound("volcarion.rugissement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BOSS_HAMMER = sound("volcarion.marteau");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BOSS_CRASH = sound("volcarion.fracas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BOSS_SWEEP = sound("volcarion.balayage");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BOSS_METEORS = sound("volcarion.meteores");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BOSS_METEOR = sound("volcarion.meteore");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BOSS_FLOW = sound("volcarion.coulee");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BOSS_CHEST = sound("volcarion.poitrine");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BOSS_CATACLYSM = sound("volcarion.cataclysme");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BOSS_STEP = sound("volcarion.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BOSS_HURT = sound("volcarion.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BOSS_DEATH = sound("volcarion.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BOSS_AMBIENT = sound("volcarion.ambiance");
    public static final DeferredItem<SpawnEggItem> VOLCARION_EGG = ITEMS.registerItem("volcarion_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(VOLCARION.get())));

    static {
        ModEntities.SPAWNABLE.put("djinnar", DJINNAR);
        ModEntities.SPAWNABLE.put("magmasaure", MAGMASAURE);
        ModEntities.SPAWNABLE.put("corbrase", CORBRASE);
        ModEntities.SPAWNABLE.put("serpyre", SERPYRE);
        ModEntities.SPAWNABLE.put("molossard", MOLOSSARD);
        ModEntities.SPAWNABLE.put("volcarion", VOLCARION);
    }

    private FireFamilyRegistry() {
    }

    private static DeferredHolder<SoundEvent, SoundEvent> sound(String name) {
        return SOUNDS.register(name, () -> SoundEvent.createVariableRangeEvent(MMORPG.id(name)));
    }

    public static void register(IEventBus bus) {
        ENTITIES.register(bus);
        SOUNDS.register(bus);
        PARTICLES.register(bus);
        ITEMS.register(bus);
        bus.addListener(FireFamilyRegistry::attributes);
        bus.addListener(FireFamilyRegistry::creativeTab);
    }

    private static void attributes(EntityAttributeCreationEvent event) {
        event.put(DJINNAR.get(), RpgMonster.createAttributes()
                .add(Attributes.MAX_HEALTH, 65)
                .add(Attributes.MOVEMENT_SPEED, 0.25)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.3)
                .add(Attributes.FOLLOW_RANGE, 28)
                .build());
        event.put(MAGMASAURE.get(), RpgMonster.createAttributes()
                .add(Attributes.MAX_HEALTH, 110)
                .add(Attributes.MOVEMENT_SPEED, 0.2)
                .add(Attributes.ARMOR, 8)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.8)
                .add(Attributes.FOLLOW_RANGE, 24)
                .build());
        event.put(SERPYRE.get(), RpgMonster.createAttributes()
                .add(Attributes.MAX_HEALTH, 70)
                .add(Attributes.MOVEMENT_SPEED, 0.27)
                .add(Attributes.ARMOR, 4)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.4)
                .add(Attributes.FOLLOW_RANGE, 24)
                .build());
        event.put(MOLOSSARD.get(), RpgMonster.createAttributes()
                .add(Attributes.MAX_HEALTH, 55)
                .add(Attributes.MOVEMENT_SPEED, 0.32)
                .add(Attributes.ARMOR, 3)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.5)
                .add(Attributes.FOLLOW_RANGE, 28)
                .build());
        event.put(VOLCARION.get(), com.mmorpg.entity.boss.RpgBoss.createBossAttributes()
                .add(Attributes.MAX_HEALTH, 2600)
                .add(Attributes.MOVEMENT_SPEED, 0.22)
                .add(Attributes.ARMOR, 10)
                .add(Attributes.KNOCKBACK_RESISTANCE, 1.0)
                .add(Attributes.STEP_HEIGHT, 1.0)
                .build());
        event.put(CORBRASE.get(), RpgMonster.createAttributes()
                .add(Attributes.MAX_HEALTH, 22)
                .add(Attributes.MOVEMENT_SPEED, 0.3)
                .add(Attributes.FLYING_SPEED, 0.5)
                .add(Attributes.FOLLOW_RANGE, 26)
                .build());
    }

    private static void creativeTab(BuildCreativeModeTabContentsEvent event) {
        if (event.getTabKey() == CreativeModeTabs.SPAWN_EGGS) {
            event.accept(DJINNAR_EGG.get());
            event.accept(MAGMASAURE_EGG.get());
            event.accept(CORBRASE_EGG.get());
            event.accept(SERPYRE_EGG.get());
            event.accept(MOLOSSARD_EGG.get());
            event.accept(VOLCARION_EGG.get());
        }
    }
}
