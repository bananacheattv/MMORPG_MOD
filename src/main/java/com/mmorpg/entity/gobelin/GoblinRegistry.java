package com.mmorpg.entity.gobelin;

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
 * Famille des gobelins (meme corps : peau verte, cuir, fer rouille ; une couleur d'effet par gobelin) : entites, sons,
 * particules et oeufs. MMORPG appelle {@link #register(IEventBus)}.
 */
public final class GoblinRegistry {
    public static final DeferredRegister.Entities ENTITIES = DeferredRegister.createEntities(MMORPG.MODID);
    public static final DeferredRegister<SoundEvent> SOUNDS = DeferredRegister.create(Registries.SOUND_EVENT, MMORPG.MODID);
    public static final DeferredRegister<ParticleType<?>> PARTICLES = DeferredRegister.create(Registries.PARTICLE_TYPE, MMORPG.MODID);
    public static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(MMORPG.MODID);

    // ---------------------------------------------------------------------------------------------- commun
    /** Eclat de terre et de pierre projete qui retombe et rebondit (impacts au sol). */
    public static final DeferredHolder<ParticleType<?>, SimpleParticleType> DEBRIS = PARTICLES.register("gobelin_debris", () -> new SimpleParticleType(false));
    /** Braise orange qui monte en vacillant (massue du cogneur, explosions). */
    public static final DeferredHolder<ParticleType<?>, SimpleParticleType> EMBER = PARTICLES.register("gobelin_braise", () -> new SimpleParticleType(false));

    // ---------------------------------------------------------------------------------------------- Gobelin cogneur
    public static final DeferredHolder<EntityType<?>, EntityType<GobelinCogneurEntity>> COGNEUR =
            ENTITIES.registerEntityType("gobelin_cogneur", GobelinCogneurEntity::new, MobCategory.MONSTER, b -> b.sized(0.8F, 1.35F).clientTrackingRange(16));
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_COG_SWING = sound("gobelin_cogneur.coup");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_COG_IMPACT = sound("gobelin_cogneur.impact");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_COG_WHIRL = sound("gobelin_cogneur.tourbillon");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_COG_LEAP = sound("gobelin_cogneur.bond");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_COG_LAND = sound("gobelin_cogneur.atterrissage");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_COG_HURT = sound("gobelin_cogneur.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_COG_DEATH = sound("gobelin_cogneur.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_COG_AMBIENT = sound("gobelin_cogneur.ambiance");
    public static final DeferredItem<SpawnEggItem> COGNEUR_EGG = ITEMS.registerItem("gobelin_cogneur_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(COGNEUR.get())));

    static {
        ModEntities.SPAWNABLE.put("gobelin_cogneur", COGNEUR);
    }

    private GoblinRegistry() {
    }

    private static DeferredHolder<SoundEvent, SoundEvent> sound(String name) {
        return SOUNDS.register(name, () -> SoundEvent.createVariableRangeEvent(MMORPG.id(name)));
    }

    public static void register(IEventBus bus) {
        ENTITIES.register(bus);
        SOUNDS.register(bus);
        PARTICLES.register(bus);
        ITEMS.register(bus);
        bus.addListener(GoblinRegistry::attributes);
        bus.addListener(GoblinRegistry::creativeTab);
    }

    private static void attributes(EntityAttributeCreationEvent event) {
        event.put(COGNEUR.get(), RpgMonster.createAttributes()
                .add(Attributes.MAX_HEALTH, 85)
                .add(Attributes.MOVEMENT_SPEED, 0.23)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.5)
                .add(Attributes.FOLLOW_RANGE, 24)
                .add(Attributes.ARMOR, 4)
                .build());
    }

    private static void creativeTab(BuildCreativeModeTabContentsEvent event) {
        if (event.getTabKey() == CreativeModeTabs.SPAWN_EGGS) {
            event.accept(COGNEUR_EGG.get());
        }
    }
}
