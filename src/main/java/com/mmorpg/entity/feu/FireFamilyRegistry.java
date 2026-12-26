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

    static {
        ModEntities.SPAWNABLE.put("djinnar", DJINNAR);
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
    }

    private static void creativeTab(BuildCreativeModeTabContentsEvent event) {
        if (event.getTabKey() == CreativeModeTabs.SPAWN_EGGS) {
            event.accept(DJINNAR_EGG.get());
        }
    }
}
