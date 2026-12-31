package com.mmorpg.entity.donjonmob;

import com.mmorpg.MMORPG;
import com.mmorpg.registry.ModEntities;
import net.minecraft.core.registries.Registries;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraft.world.item.SpawnEggItem;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.BuildCreativeModeTabContentsEvent;
import net.neoforged.neoforge.event.entity.EntityAttributeCreationEvent;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Supplier;

/**
 * Mobs exclusifs des donjons (cinq par donjon) : entites, tirs et zones communs, sons et oeufs. Chaque donjon declare ses mobs
 * dans sa propre classe (ex. {@code mine.MineMobs}), chargee par {@link #register(IEventBus)} ; MMORPG appelle register.
 */
public final class DungeonMobRegistry {
    public static final DeferredRegister.Entities ENTITIES = DeferredRegister.createEntities(MMORPG.MODID);
    public static final DeferredRegister<SoundEvent> SOUNDS = DeferredRegister.create(Registries.SOUND_EVENT, MMORPG.MODID);
    public static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(MMORPG.MODID);
    private static final List<DeferredItem<SpawnEggItem>> EGGS = new ArrayList<>();
    private static final List<Runnable> ATTRIBUTES = new ArrayList<>();
    private static EntityAttributeCreationEvent attrEvent;

    public static final DeferredHolder<EntityType<?>, EntityType<MobHazard>> HAZARD =
            ENTITIES.registerEntityType("zone_mob_donjon", MobHazard::new, MobCategory.MISC,
                    b -> b.sized(1.0F, 0.25F).clientTrackingRange(16).updateInterval(10).fireImmune().noSave());
    public static final DeferredHolder<EntityType<?>, EntityType<MobShot>> SHOT =
            ENTITIES.registerEntityType("tir_mob_donjon", MobShot::new, MobCategory.MISC,
                    b -> b.sized(0.4F, 0.4F).clientTrackingRange(16).updateInterval(1).noSave());

    private DungeonMobRegistry() {
    }

    /** Declare un mob : type d'entite (taille), oeuf d'apparition, attributs de base, cle d'invocation (SPAWNABLE). */
    public static <T extends DungeonMob> DeferredHolder<EntityType<?>, EntityType<T>> mob(String key, EntityType.EntityFactory<T> factory, float width, float height,
                                                                                         Supplier<AttributeSupplier> attributes) {
        DeferredHolder<EntityType<?>, EntityType<T>> type = ENTITIES.registerEntityType(key, factory, MobCategory.MONSTER,
                b -> b.sized(width, height).clientTrackingRange(16));
        EGGS.add(ITEMS.registerItem(key + "_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(type.get()))));
        ATTRIBUTES.add(() -> attrEvent.put(type.get(), attributes.get()));
        ModEntities.SPAWNABLE.put(key, type);
        return type;
    }

    public static DeferredHolder<SoundEvent, SoundEvent> sound(String name) {
        return SOUNDS.register(name, () -> SoundEvent.createVariableRangeEvent(MMORPG.id(name)));
    }

    public static void register(IEventBus bus) {
        com.mmorpg.entity.donjonmob.mine.MineMobs.init();
        com.mmorpg.entity.donjonmob.crypte.CrypteMobs.init();
        com.mmorpg.entity.donjonmob.galion.GalionMobs.init();
        com.mmorpg.entity.donjonmob.grotte.GrotteMobs.init();
        com.mmorpg.entity.donjonmob.jardins.JardinsMobs.init();
        com.mmorpg.entity.donjonmob.tombeau.TombeauMobs.init();
        com.mmorpg.entity.donjonmob.catacombes.CatacombesMobs.init();
        com.mmorpg.entity.donjonmob.forge.ForgeMobs.init();
        com.mmorpg.entity.donjonmob.manoir.ManoirMobs.init();
        com.mmorpg.entity.donjonmob.jade.JadeMobs.init();
        com.mmorpg.entity.donjonmob.labo.LaboMobs.init();
        com.mmorpg.entity.donjonmob.forteresse.ForteresseMobs.init();
        com.mmorpg.entity.donjonmob.englouti.EngloutiMobs.init();
        com.mmorpg.entity.donjonmob.biblio.BiblioMobs.init();
        com.mmorpg.entity.donjonmob.colisee.ColiseeMobs.init();
        com.mmorpg.entity.donjonmob.sanctuaire.SanctuaireMobs.init();
        com.mmorpg.entity.donjonmob.horloge.HorlogeMobs.init();
        com.mmorpg.entity.donjonmob.tempetes.TempetesMobs.init();
        com.mmorpg.entity.donjonmob.silence.SilenceMobs.init();
        com.mmorpg.entity.donjonmob.citadelle.CitadelleMobs.init();
        ENTITIES.register(bus);
        SOUNDS.register(bus);
        ITEMS.register(bus);
        bus.addListener(DungeonMobRegistry::attributes);
        bus.addListener(DungeonMobRegistry::creativeTab);
    }

    private static void attributes(EntityAttributeCreationEvent event) {
        attrEvent = event;
        for (Runnable r : ATTRIBUTES) r.run();
        attrEvent = null;
    }

    private static void creativeTab(BuildCreativeModeTabContentsEvent event) {
        if (event.getTabKey() == CreativeModeTabs.SPAWN_EGGS) for (DeferredItem<SpawnEggItem> e : EGGS) event.accept(e.get());
    }
}
