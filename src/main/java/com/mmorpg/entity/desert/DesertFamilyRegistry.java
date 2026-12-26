package com.mmorpg.entity.desert;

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
 * Famille des squelettes du desert (os blanchis, feu d'ame turquoise, bronze dore, bandelettes) : entites, projectiles, zones au sol,
 * sons, particules et oeufs. MMORPG appelle {@link #register(IEventBus)}.
 */
public final class DesertFamilyRegistry {
    public static final DeferredRegister.Entities ENTITIES = DeferredRegister.createEntities(MMORPG.MODID);
    public static final DeferredRegister<SoundEvent> SOUNDS = DeferredRegister.create(Registries.SOUND_EVENT, MMORPG.MODID);
    public static final DeferredRegister<ParticleType<?>> PARTICLES = DeferredRegister.create(Registries.PARTICLE_TYPE, MMORPG.MODID);
    public static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(MMORPG.MODID);

    // ---------------------------------------------------------------------------------------------- commun
    public static final DeferredHolder<EntityType<?>, EntityType<BoneHazardEntity>> BONE_HAZARD =
            ENTITIES.registerEntityType("zone_desert", BoneHazardEntity::new, MobCategory.MISC,
                    b -> b.sized(1.0F, 0.25F).clientTrackingRange(16).updateInterval(10).fireImmune().noSave());
    public static final DeferredHolder<EntityType<?>, EntityType<BoneShotEntity>> BONE_SHOT =
            ENTITIES.registerEntityType("tir_desert", BoneShotEntity::new, MobCategory.MISC,
                    b -> b.sized(0.3F, 0.3F).clientTrackingRange(16).updateInterval(1).noSave());
    /** Flammeche d'ame turquoise qui monte en ondulant et s'eteint. */
    public static final DeferredHolder<ParticleType<?>, SimpleParticleType> SOUL_WISP = PARTICLES.register("desert_ame", () -> new SimpleParticleType(false));
    /** Bouffee de sable qui s'etale et retombe. */
    public static final DeferredHolder<ParticleType<?>, SimpleParticleType> SAND_PUFF = PARTICLES.register("desert_sable", () -> new SimpleParticleType(false));
    /** Eclat d'os qui saute, tournoie et rebondit au sol. */
    public static final DeferredHolder<ParticleType<?>, SimpleParticleType> BONE_CHIP = PARTICLES.register("desert_eclat_os", () -> new SimpleParticleType(false));
    /** Goutte de venin d'ame qui tombe et s'ecrase. */
    public static final DeferredHolder<ParticleType<?>, SimpleParticleType> VENOM_DROP = PARTICLES.register("desert_venin", () -> new SimpleParticleType(false));
    /** Bulle de venin qui gonfle et eclate (flaque). */
    public static final DeferredHolder<ParticleType<?>, SimpleParticleType> VENOM_BUBBLE = PARTICLES.register("desert_bulle", () -> new SimpleParticleType(false));
    /** Poussiere maudite (vase canope) qui se dilate et s'effiloche. */
    public static final DeferredHolder<ParticleType<?>, SimpleParticleType> CURSE_DUST = PARTICLES.register("desert_poussiere", () -> new SimpleParticleType(false));
    /** Le squelette d'un mob de la famille s'effondre en os. */
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BONES_COLLAPSE = sound("desert.effondrement");

    // ---------------------------------------------------------------------------------------------- Chacalos
    public static final DeferredHolder<EntityType<?>, EntityType<ChacalosEntity>> CHACALOS =
            ENTITIES.registerEntityType("chacalos", ChacalosEntity::new, MobCategory.MONSTER, b -> b.sized(0.9F, 1.0F).clientTrackingRange(16));
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHACAL_BITE = sound("chacalos.morsure");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHACAL_GROWL = sound("chacalos.grognement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHACAL_LEAP = sound("chacalos.bond");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHACAL_LAND = sound("chacalos.atterrissage");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHACAL_HOWL = sound("chacalos.hurlement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHACAL_STEP = sound("chacalos.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHACAL_HURT = sound("chacalos.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHACAL_DEATH = sound("chacalos.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHACAL_AMBIENT = sound("chacalos.ambiance");
    public static final DeferredItem<SpawnEggItem> CHACALOS_EGG = ITEMS.registerItem("chacalos_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(CHACALOS.get())));

    // ---------------------------------------------------------------------------------------------- Sablarcos
    public static final DeferredHolder<EntityType<?>, EntityType<SablarcosEntity>> SABLARCOS =
            ENTITIES.registerEntityType("sablarcos", SablarcosEntity::new, MobCategory.MONSTER, b -> b.sized(0.7F, 1.95F).clientTrackingRange(16));
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARCHER_DRAW = sound("sablarcos.bander");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARCHER_SHOT = sound("sablarcos.tir");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARCHER_IMPACT = sound("sablarcos.impact");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARCHER_VOLLEY = sound("sablarcos.volee");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARCHER_RAIN = sound("sablarcos.pluie");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARCHER_CHARGE = sound("sablarcos.charge");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARCHER_PIERCE = sound("sablarcos.percante");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARCHER_SAND = sound("sablarcos.sable");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARCHER_STEP = sound("sablarcos.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARCHER_HURT = sound("sablarcos.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARCHER_DEATH = sound("sablarcos.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARCHER_AMBIENT = sound("sablarcos.ambiance");
    public static final DeferredItem<SpawnEggItem> SABLARCOS_EGG = ITEMS.registerItem("sablarcos_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(SABLARCOS.get())));

    // ---------------------------------------------------------------------------------------------- Scorpios
    public static final DeferredHolder<EntityType<?>, EntityType<ScorpiosEntity>> SCORPIOS =
            ENTITIES.registerEntityType("scorpios", ScorpiosEntity::new, MobCategory.MONSTER, b -> b.sized(1.3F, 0.9F).clientTrackingRange(16));
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SCORP_CLAWS = sound("scorpios.pinces");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SCORP_STING = sound("scorpios.dard");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SCORP_CHARGE = sound("scorpios.charge");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SCORP_SPIT = sound("scorpios.crachat");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SCORP_POOL = sound("scorpios.flaque");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SCORP_SPIN = sound("scorpios.tourbillon");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SCORP_STEP = sound("scorpios.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SCORP_HURT = sound("scorpios.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SCORP_DEATH = sound("scorpios.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SCORP_AMBIENT = sound("scorpios.ambiance");
    public static final DeferredItem<SpawnEggItem> SCORPIOS_EGG = ITEMS.registerItem("scorpios_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(SCORPIOS.get())));

    // ---------------------------------------------------------------------------------------------- Vautros
    public static final DeferredHolder<EntityType<?>, EntityType<VautrosEntity>> VAUTROS =
            ENTITIES.registerEntityType("vautros", VautrosEntity::new, MobCategory.MONSTER, b -> b.sized(1.2F, 1.0F).clientTrackingRange(16));
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_VULT_FLAP = sound("vautros.battement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_VULT_HURT = sound("vautros.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_VULT_CALL = sound("vautros.appel");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_VULT_DIVE = sound("vautros.plongeon");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_VULT_TALONS = sound("vautros.serres");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_VULT_FEATHERS = sound("vautros.plumes");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_VULT_IMPACT = sound("vautros.impact");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_VULT_STORM = sound("vautros.tempete");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_VULT_DEATH = sound("vautros.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_VULT_AMBIENT = sound("vautros.ambiance");
    public static final DeferredItem<SpawnEggItem> VAUTROS_EGG = ITEMS.registerItem("vautros_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(VAUTROS.get())));

    // ---------------------------------------------------------------------------------------------- Embaumos
    public static final DeferredHolder<EntityType<?>, EntityType<EmbaumosEntity>> EMBAUMOS =
            ENTITIES.registerEntityType("embaumos", EmbaumosEntity::new, MobCategory.MONSTER, b -> b.sized(0.7F, 2.0F).clientTrackingRange(16));
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_EMB_HOOK = sound("embaumos.crosse");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_EMB_BANDAGE = sound("embaumos.bandelettes");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_EMB_BIND = sound("embaumos.entrave");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_EMB_JAR = sound("embaumos.jarre");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_EMB_SHATTER = sound("embaumos.eclat");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_EMB_RITUAL = sound("embaumos.rituel");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_EMB_HEAL = sound("embaumos.soin");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_EMB_STEP = sound("embaumos.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_EMB_HURT = sound("embaumos.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_EMB_DEATH = sound("embaumos.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_EMB_AMBIENT = sound("embaumos.ambiance");
    public static final DeferredItem<SpawnEggItem> EMBAUMOS_EGG = ITEMS.registerItem("embaumos_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(EMBAUMOS.get())));

    // ---------------------------------------------------------------------------------------------- Pharaos (boss)
    public static final DeferredHolder<EntityType<?>, EntityType<PharaosEntity>> PHARAOS =
            ENTITIES.registerEntityType("pharaos", PharaosEntity::new, MobCategory.MONSTER, b -> b.sized(1.4F, 3.5F).clientTrackingRange(24).fireImmune());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PHA_ROAR = sound("pharaos.rugissement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PHA_KHOPESH = sound("pharaos.khopesh");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PHA_SLAM = sound("pharaos.choc");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PHA_WHIRL = sound("pharaos.tourbillon");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PHA_SKULLS = sound("pharaos.cranes");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PHA_BURST = sound("pharaos.explosion");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PHA_SANDS = sound("pharaos.sables");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PHA_SPIKES = sound("pharaos.obelisques");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PHA_RISE = sound("pharaos.reveil");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PHA_JUDGE = sound("pharaos.jugement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PHA_RAY = sound("pharaos.rayon");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PHA_STEP = sound("pharaos.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PHA_HURT = sound("pharaos.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PHA_DEATH = sound("pharaos.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PHA_AMBIENT = sound("pharaos.ambiance");
    public static final DeferredItem<SpawnEggItem> PHARAOS_EGG = ITEMS.registerItem("pharaos_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(PHARAOS.get())));

    static {
        ModEntities.SPAWNABLE.put("chacalos", CHACALOS);
        ModEntities.SPAWNABLE.put("sablarcos", SABLARCOS);
        ModEntities.SPAWNABLE.put("scorpios", SCORPIOS);
        ModEntities.SPAWNABLE.put("vautros", VAUTROS);
        ModEntities.SPAWNABLE.put("embaumos", EMBAUMOS);
        ModEntities.SPAWNABLE.put("pharaos", PHARAOS);
    }

    private DesertFamilyRegistry() {
    }

    private static DeferredHolder<SoundEvent, SoundEvent> sound(String name) {
        return SOUNDS.register(name, () -> SoundEvent.createVariableRangeEvent(MMORPG.id(name)));
    }

    public static void register(IEventBus bus) {
        ENTITIES.register(bus);
        SOUNDS.register(bus);
        PARTICLES.register(bus);
        ITEMS.register(bus);
        bus.addListener(DesertFamilyRegistry::attributes);
        bus.addListener(DesertFamilyRegistry::creativeTab);
    }

    private static void attributes(EntityAttributeCreationEvent event) {
        event.put(CHACALOS.get(), RpgMonster.createAttributes()
                .add(Attributes.MAX_HEALTH, 60)
                .add(Attributes.MOVEMENT_SPEED, 0.32)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.1)
                .add(Attributes.FOLLOW_RANGE, 24)
                .add(Attributes.STEP_HEIGHT, 1.0)
                .build());
        event.put(SABLARCOS.get(), RpgMonster.createAttributes()
                .add(Attributes.MAX_HEALTH, 50)
                .add(Attributes.MOVEMENT_SPEED, 0.26)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.1)
                .add(Attributes.FOLLOW_RANGE, 28)
                .build());
        event.put(SCORPIOS.get(), RpgMonster.createAttributes()
                .add(Attributes.MAX_HEALTH, 70)
                .add(Attributes.MOVEMENT_SPEED, 0.25)
                .add(Attributes.ARMOR, 6)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.4)
                .add(Attributes.FOLLOW_RANGE, 24)
                .add(Attributes.STEP_HEIGHT, 1.0)
                .build());
        event.put(VAUTROS.get(), RpgMonster.createAttributes()
                .add(Attributes.MAX_HEALTH, 45)
                .add(Attributes.MOVEMENT_SPEED, 0.3)
                .add(Attributes.FLYING_SPEED, 0.4)
                .add(Attributes.FOLLOW_RANGE, 32)
                .build());
        event.put(EMBAUMOS.get(), RpgMonster.createAttributes()
                .add(Attributes.MAX_HEALTH, 55)
                .add(Attributes.MOVEMENT_SPEED, 0.24)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.2)
                .add(Attributes.FOLLOW_RANGE, 24)
                .build());
        event.put(PHARAOS.get(), com.mmorpg.entity.boss.RpgBoss.createBossAttributes()
                .add(Attributes.MAX_HEALTH, 2400)
                .add(Attributes.MOVEMENT_SPEED, 0.26)
                .add(Attributes.ARMOR, 10)
                .add(Attributes.STEP_HEIGHT, 1.0)
                .build());
    }

    private static void creativeTab(BuildCreativeModeTabContentsEvent event) {
        if (event.getTabKey() == CreativeModeTabs.SPAWN_EGGS) {
            event.accept(CHACALOS_EGG.get());
            event.accept(SABLARCOS_EGG.get());
            event.accept(SCORPIOS_EGG.get());
            event.accept(VAUTROS_EGG.get());
            event.accept(EMBAUMOS_EGG.get());
            event.accept(PHARAOS_EGG.get());
        }
    }
}
