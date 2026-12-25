package com.mmorpg.entity.pallastre;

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
 * Tout ce qui appartient au Pallastre (cracheur d'acide) : entites, sons, particules et oeuf. Regroupe ici pour que le mob
 * reste autonome (MMORPG appelle {@link #register(IEventBus)}).
 */
public final class PallastreRegistry {
    public static final DeferredRegister.Entities ENTITIES = DeferredRegister.createEntities(MMORPG.MODID);
    public static final DeferredRegister<SoundEvent> SOUNDS = DeferredRegister.create(Registries.SOUND_EVENT, MMORPG.MODID);
    public static final DeferredRegister<ParticleType<?>> PARTICLES = DeferredRegister.create(Registries.PARTICLE_TYPE, MMORPG.MODID);
    public static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(MMORPG.MODID);

    public static final DeferredHolder<EntityType<?>, EntityType<PallastreEntity>> PALLASTRE =
            ENTITIES.registerEntityType("pallastre", PallastreEntity::new, MobCategory.MONSTER, b -> b.sized(1.4F, 1.25F).clientTrackingRange(16));
    public static final DeferredHolder<EntityType<?>, EntityType<AcidBallEntity>> ACID_BALL =
            ENTITIES.registerEntityType("boule_acide", AcidBallEntity::new, MobCategory.MISC,
                    b -> b.sized(0.4F, 0.4F).clientTrackingRange(16).updateInterval(1).noSave());
    public static final DeferredHolder<EntityType<?>, EntityType<AcidPoolEntity>> ACID_POOL =
            ENTITIES.registerEntityType("flaque_acide", AcidPoolEntity::new, MobCategory.MISC,
                    b -> b.sized(1.0F, 0.25F).clientTrackingRange(16).updateInterval(10).fireImmune().noSave());

    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHARGE = sound("charge");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SPIT = sound("crachat");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_IMPACT = sound("impact");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_POOL = sound("flaque");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BUBBLE = sound("bulle");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_DEATH = sound("mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_HURT = sound("cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_AMBIENT = sound("ambiance");

    /** Goutte d'acide (gravite, retombe). */
    public static final DeferredHolder<ParticleType<?>, SimpleParticleType> ACID_DROP = PARTICLES.register("acide_goutte", () -> new SimpleParticleType(false));
    /** Bulle de la flaque : grossit puis eclate. */
    public static final DeferredHolder<ParticleType<?>, SimpleParticleType> ACID_BUBBLE = PARTICLES.register("acide_bulle", () -> new SimpleParticleType(false));
    /** Lueur (charge qui converge vers la gueule, trainee du projectile). */
    public static final DeferredHolder<ParticleType<?>, SimpleParticleType> ACID_GLOW = PARTICLES.register("acide_lueur", () -> new SimpleParticleType(false));
    /** Gerbe d'impact animee. */
    public static final DeferredHolder<ParticleType<?>, SimpleParticleType> ACID_SPLASH = PARTICLES.register("acide_eclaboussure", () -> new SimpleParticleType(true));

    public static final DeferredItem<SpawnEggItem> EGG = ITEMS.registerItem("pallastre_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(PALLASTRE.get())));

    static {
        ModEntities.SPAWNABLE.put("pallastre", PALLASTRE);          // utilisable dans mobs.json (zones de chasse, generateurs)
    }

    private PallastreRegistry() {
    }

    private static DeferredHolder<SoundEvent, SoundEvent> sound(String name) {
        return SOUNDS.register("pallastre." + name, () -> SoundEvent.createVariableRangeEvent(MMORPG.id("pallastre." + name)));
    }

    public static void register(IEventBus bus) {
        ENTITIES.register(bus);
        SOUNDS.register(bus);
        PARTICLES.register(bus);
        ITEMS.register(bus);
        bus.addListener(PallastreRegistry::attributes);
        bus.addListener(PallastreRegistry::creativeTab);
    }

    private static void attributes(EntityAttributeCreationEvent event) {
        event.put(PALLASTRE.get(), RpgMonster.createAttributes()
                .add(Attributes.MAX_HEALTH, 120)
                .add(Attributes.MOVEMENT_SPEED, 0.2)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.6)
                .add(Attributes.FOLLOW_RANGE, 28)
                .build());
    }

    private static void creativeTab(BuildCreativeModeTabContentsEvent event) {
        if (event.getTabKey() == CreativeModeTabs.SPAWN_EGGS) event.accept(EGG.get());
    }
}
