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

    static {
        ModEntities.SPAWNABLE.put("chacalos", CHACALOS);
        ModEntities.SPAWNABLE.put("sablarcos", SABLARCOS);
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
    }

    private static void creativeTab(BuildCreativeModeTabContentsEvent event) {
        if (event.getTabKey() == CreativeModeTabs.SPAWN_EGGS) {
            event.accept(CHACALOS_EGG.get());
            event.accept(SABLARCOS_EGG.get());
        }
    }
}
