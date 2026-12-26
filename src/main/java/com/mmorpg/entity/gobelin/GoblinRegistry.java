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
    /** Volute d'ombre violette empoisonnee (dagues et embuscades du surineur). */
    public static final DeferredHolder<ParticleType<?>, SimpleParticleType> SHADOW = PARTICLES.register("gobelin_ombre", () -> new SimpleParticleType(false));
    /** Volute de fumee grise qui grossit et derive (bombe fumigene). */
    public static final DeferredHolder<ParticleType<?>, SimpleParticleType> SMOKE = PARTICLES.register("gobelin_fumee", () -> new SimpleParticleType(false));
    /** Eclat de cristal turquoise qui flotte en scintillant (fleches de l'archer). */
    /** Volute de gaz alchimique verte (fiole de l'artificier). */
    public static final DeferredHolder<ParticleType<?>, SimpleParticleType> GAS = PARTICLES.register("gobelin_gaz", () -> new SimpleParticleType(false));
    /** Etincelle electrique jaune qui crepite (sorts du chaman). */
    public static final DeferredHolder<ParticleType<?>, SimpleParticleType> ZAP = PARTICLES.register("gobelin_foudre", () -> new SimpleParticleType(false));
    public static final DeferredHolder<ParticleType<?>, SimpleParticleType> SPARK = PARTICLES.register("gobelin_eclat", () -> new SimpleParticleType(false));

    /** Projectiles des gobelins (genre par donnee synchronisee : dague...). */
    public static final DeferredHolder<EntityType<?>, EntityType<GoblinShotEntity>> SHOT =
            ENTITIES.registerEntityType("tir_gobelin", GoblinShotEntity::new, MobCategory.MISC, b -> b.sized(0.3F, 0.3F).clientTrackingRange(16).updateInterval(1).noSave());
    /** Zones au sol des gobelins (fumee...). */
    public static final DeferredHolder<EntityType<?>, EntityType<GoblinHazardEntity>> HAZARD =
            ENTITIES.registerEntityType("zone_gobelin", GoblinHazardEntity::new, MobCategory.MISC, b -> b.sized(0.5F, 0.2F).clientTrackingRange(16).updateInterval(5).fireImmune().noSave());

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

    // ---------------------------------------------------------------------------------------------- Gobelin surineur
    public static final DeferredHolder<EntityType<?>, EntityType<GobelinSurineurEntity>> SURINEUR =
            ENTITIES.registerEntityType("gobelin_surineur", GobelinSurineurEntity::new, MobCategory.MONSTER, b -> b.sized(0.7F, 1.3F).clientTrackingRange(16));
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SUR_THROW = sound("gobelin_surineur.lancer");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SUR_DASH = sound("gobelin_surineur.ruee");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SUR_SLASH = sound("gobelin_surineur.entaille");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SUR_SMOKE = sound("gobelin_surineur.fumee");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SUR_AMBUSH = sound("gobelin_surineur.surprise");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SUR_IMPACT = sound("gobelin_surineur.impact");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SUR_HURT = sound("gobelin_surineur.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SUR_DEATH = sound("gobelin_surineur.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SUR_AMBIENT = sound("gobelin_surineur.ambiance");
    public static final DeferredItem<SpawnEggItem> SURINEUR_EGG = ITEMS.registerItem("gobelin_surineur_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(SURINEUR.get())));

    // ---------------------------------------------------------------------------------------------- Gobelin archer
    public static final DeferredHolder<EntityType<?>, EntityType<GobelinArcherEntity>> ARCHER =
            ENTITIES.registerEntityType("gobelin_archer", GobelinArcherEntity::new, MobCategory.MONSTER, b -> b.sized(0.7F, 1.35F).clientTrackingRange(16));
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARC_DRAW = sound("gobelin_archer.bander");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARC_SHOT = sound("gobelin_archer.tir");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARC_IMPACT = sound("gobelin_archer.impact");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARC_RAIN = sound("gobelin_archer.pluie");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARC_LEAP = sound("gobelin_archer.saut");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARC_SNARE = sound("gobelin_archer.entrave");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARC_HURT = sound("gobelin_archer.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARC_DEATH = sound("gobelin_archer.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ARC_AMBIENT = sound("gobelin_archer.ambiance");
    public static final DeferredItem<SpawnEggItem> ARCHER_EGG = ITEMS.registerItem("gobelin_archer_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(ARCHER.get())));

    // ---------------------------------------------------------------------------------------------- Gobelin chaman
    public static final DeferredHolder<EntityType<?>, EntityType<GobelinChamanEntity>> CHAMAN =
            ENTITIES.registerEntityType("gobelin_chaman", GobelinChamanEntity::new, MobCategory.MONSTER, b -> b.sized(0.7F, 1.45F).clientTrackingRange(16));
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHA_CHANT = sound("gobelin_chaman.incantation");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHA_BOLT = sound("gobelin_chaman.eclair");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHA_TOTEM = sound("gobelin_chaman.totem");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHA_ZAP = sound("gobelin_chaman.decharge");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHA_ORB = sound("gobelin_chaman.orbe");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHA_BURST = sound("gobelin_chaman.explosion");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHA_HURT = sound("gobelin_chaman.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHA_DEATH = sound("gobelin_chaman.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHA_AMBIENT = sound("gobelin_chaman.ambiance");
    public static final DeferredItem<SpawnEggItem> CHAMAN_EGG = ITEMS.registerItem("gobelin_chaman_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(CHAMAN.get())));

    // ---------------------------------------------------------------------------------------------- Gobelin artificier
    public static final DeferredHolder<EntityType<?>, EntityType<GobelinArtificierEntity>> ARTIFICIER =
            ENTITIES.registerEntityType("gobelin_artificier", GobelinArtificierEntity::new, MobCategory.MONSTER, b -> b.sized(0.75F, 1.35F).clientTrackingRange(16));
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ART_FUSE = sound("gobelin_artificier.meche");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ART_THROW = sound("gobelin_artificier.lancer");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ART_BOOM = sound("gobelin_artificier.explosion");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ART_POP = sound("gobelin_artificier.petard");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ART_FLASK = sound("gobelin_artificier.fiole");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ART_GAS = sound("gobelin_artificier.gaz");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ART_HURT = sound("gobelin_artificier.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ART_DEATH = sound("gobelin_artificier.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ART_AMBIENT = sound("gobelin_artificier.ambiance");
    public static final DeferredItem<SpawnEggItem> ARTIFICIER_EGG = ITEMS.registerItem("gobelin_artificier_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(ARTIFICIER.get())));

    // ---------------------------------------------------------------------------------------------- Chef de guerre gobelin (boss)
    public static final DeferredHolder<EntityType<?>, EntityType<GobelinChefDeGuerreEntity>> CHEF =
            ENTITIES.registerEntityType("gobelin_chef_de_guerre", GobelinChefDeGuerreEntity::new, MobCategory.MONSTER, b -> b.sized(1.5F, 2.5F).clientTrackingRange(24).fireImmune());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHEF_ROAR = sound("gobelin_chef_de_guerre.rugissement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHEF_AXE = sound("gobelin_chef_de_guerre.hache");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHEF_IMPACT = sound("gobelin_chef_de_guerre.impact");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHEF_SLAM = sound("gobelin_chef_de_guerre.fracas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHEF_ERUPT = sound("gobelin_chef_de_guerre.eruption");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHEF_CHARGE = sound("gobelin_chef_de_guerre.charge");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHEF_HORN = sound("gobelin_chef_de_guerre.cor");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHEF_BARRAGE = sound("gobelin_chef_de_guerre.bombardement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHEF_WHISTLE = sound("gobelin_chef_de_guerre.sifflement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHEF_LEAP = sound("gobelin_chef_de_guerre.bond");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHEF_LAND = sound("gobelin_chef_de_guerre.atterrissage");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHEF_HURT = sound("gobelin_chef_de_guerre.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHEF_DEATH = sound("gobelin_chef_de_guerre.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHEF_AMBIENT = sound("gobelin_chef_de_guerre.ambiance");
    public static final DeferredItem<SpawnEggItem> CHEF_EGG = ITEMS.registerItem("gobelin_chef_de_guerre_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(CHEF.get())));

    static {
        ModEntities.SPAWNABLE.put("gobelin_cogneur", COGNEUR);
        ModEntities.SPAWNABLE.put("gobelin_surineur", SURINEUR);
        ModEntities.SPAWNABLE.put("gobelin_archer", ARCHER);
        ModEntities.SPAWNABLE.put("gobelin_chaman", CHAMAN);
        ModEntities.SPAWNABLE.put("gobelin_artificier", ARTIFICIER);
        ModEntities.SPAWNABLE.put("gobelin_chef_de_guerre", CHEF);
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
        event.put(SURINEUR.get(), RpgMonster.createAttributes()
                .add(Attributes.MAX_HEALTH, 60)
                .add(Attributes.MOVEMENT_SPEED, 0.3)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.1)
                .add(Attributes.FOLLOW_RANGE, 28)
                .add(Attributes.ARMOR, 2)
                .build());
        event.put(ARCHER.get(), RpgMonster.createAttributes()
                .add(Attributes.MAX_HEALTH, 55)
                .add(Attributes.MOVEMENT_SPEED, 0.26)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.0)
                .add(Attributes.FOLLOW_RANGE, 32)
                .add(Attributes.ARMOR, 1)
                .build());
        event.put(CHAMAN.get(), RpgMonster.createAttributes()
                .add(Attributes.MAX_HEALTH, 50)
                .add(Attributes.MOVEMENT_SPEED, 0.22)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.0)
                .add(Attributes.FOLLOW_RANGE, 28)
                .add(Attributes.ARMOR, 0)
                .build());
        event.put(ARTIFICIER.get(), RpgMonster.createAttributes()
                .add(Attributes.MAX_HEALTH, 58)
                .add(Attributes.MOVEMENT_SPEED, 0.25)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.1)
                .add(Attributes.FOLLOW_RANGE, 28)
                .add(Attributes.ARMOR, 2)
                .build());
        event.put(CHEF.get(), com.mmorpg.entity.boss.RpgBoss.createBossAttributes()
                .add(Attributes.MAX_HEALTH, 2400)
                .add(Attributes.MOVEMENT_SPEED, 0.24)
                .add(Attributes.KNOCKBACK_RESISTANCE, 1.0)
                .add(Attributes.STEP_HEIGHT, 1.2)
                .build());
    }

    private static void creativeTab(BuildCreativeModeTabContentsEvent event) {
        if (event.getTabKey() == CreativeModeTabs.SPAWN_EGGS) {
            event.accept(COGNEUR_EGG.get());
            event.accept(SURINEUR_EGG.get());
            event.accept(ARCHER_EGG.get());
            event.accept(CHAMAN_EGG.get());
            event.accept(ARTIFICIER_EGG.get());
            event.accept(CHEF_EGG.get());
        }
    }
}
