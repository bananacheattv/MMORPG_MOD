package com.mmorpg.entity.donjon;

import com.mmorpg.MMORPG;
import com.mmorpg.entity.boss.RpgBoss;
import com.mmorpg.registry.ModEntities;
import com.mojang.serialization.MapCodec;
import net.minecraft.core.particles.ColorParticleOption;
import net.minecraft.core.particles.ParticleType;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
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
 * Boss des donjons (un boss par donjon, chacun son modele, ses sons et ses effets) : entites, zones et tirs communs,
 * points faibles, particules teintees, sons et oeufs. MMORPG appelle {@link #register(IEventBus)}.
 */
public final class DungeonBossRegistry {
    public static final DeferredRegister.Entities ENTITIES = DeferredRegister.createEntities(MMORPG.MODID);
    public static final DeferredRegister<SoundEvent> SOUNDS = DeferredRegister.create(Registries.SOUND_EVENT, MMORPG.MODID);
    public static final DeferredRegister<ParticleType<?>> PARTICLES = DeferredRegister.create(Registries.PARTICLE_TYPE, MMORPG.MODID);
    public static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(MMORPG.MODID);

    // ---------------------------------------------------------------------------------------------- commun
    public static final DeferredHolder<EntityType<?>, EntityType<DungeonHazardEntity>> HAZARD =
            ENTITIES.registerEntityType("zone_boss_donjon", DungeonHazardEntity::new, MobCategory.MISC,
                    b -> b.sized(1.0F, 0.25F).clientTrackingRange(16).updateInterval(10).fireImmune().noSave());
    public static final DeferredHolder<EntityType<?>, EntityType<DungeonShotEntity>> SHOT =
            ENTITIES.registerEntityType("tir_boss_donjon", DungeonShotEntity::new, MobCategory.MISC,
                    b -> b.sized(0.45F, 0.45F).clientTrackingRange(16).updateInterval(1).noSave());
    public static final DeferredHolder<EntityType<?>, EntityType<DungeonWeakPoint>> WEAK_POINT =
            ENTITIES.registerEntityType("point_faible_donjon", DungeonWeakPoint::new, MobCategory.MISC,
                    b -> b.sized(1.2F, 2.6F).clientTrackingRange(16).fireImmune().noSave());
    /** Cloche de brume (Morvran) : meme comportement, autre modele. */
    public static final DeferredHolder<EntityType<?>, EntityType<DungeonWeakPoint>> WEAK_POINT_BELL =
            ENTITIES.registerEntityType("cloche_brume", DungeonWeakPoint::new, MobCategory.MISC,
                    b -> b.sized(1.3F, 2.5F).clientTrackingRange(16).fireImmune().noSave());
    /** Bulbe a spores (Mycorhize) : meme comportement, autre modele. */
    public static final DeferredHolder<EntityType<?>, EntityType<DungeonWeakPoint>> WEAK_POINT_SPORE =
            ENTITIES.registerEntityType("bulbe_spore", DungeonWeakPoint::new, MobCategory.MISC,
                    b -> b.sized(1.3F, 2.4F).clientTrackingRange(16).fireImmune().noSave());
    /** Lys solaire (Ronceraine) : meme comportement, autre modele ; se referme par moments. */
    public static final DeferredHolder<EntityType<?>, EntityType<DungeonWeakPoint>> WEAK_POINT_LILY =
            ENTITIES.registerEntityType("lys_solaire", DungeonWeakPoint::new, MobCategory.MISC,
                    b -> b.sized(1.2F, 2.7F).clientTrackingRange(16).fireImmune().noSave());
    /** Tuyau d'orgue (Vesperal) : meme comportement, autre modele ; muet par moments (volet ferme). */
    public static final DeferredHolder<EntityType<?>, EntityType<DungeonWeakPoint>> WEAK_POINT_PIPE =
            ENTITIES.registerEntityType("tuyau_orgue", DungeonWeakPoint::new, MobCategory.MISC,
                    b -> b.sized(1.2F, 2.8F).clientTrackingRange(16).fireImmune().noSave());
    /** Enclume runique (Fornax) : meme comportement, autre modele ; protegee tant que son marteau est leve. */
    public static final DeferredHolder<EntityType<?>, EntityType<DungeonWeakPoint>> WEAK_POINT_ANVIL =
            ENTITIES.registerEntityType("enclume_runique", DungeonWeakPoint::new, MobCategory.MISC,
                    b -> b.sized(1.6F, 2.2F).clientTrackingRange(16).fireImmune().noSave());
    /** Double spectral d'Ysolde : meme comportement, modele de la comtesse ; on ne le brise pas, on le demasque. */
    public static final DeferredHolder<EntityType<?>, EntityType<DungeonWeakPoint>> WEAK_POINT_DOUBLE =
            ENTITIES.registerEntityType("double_ysolde", DungeonWeakPoint::new, MobCategory.MISC,
                    b -> b.sized(1.6F, 4.0F).clientTrackingRange(24).fireImmune().noSave());
    /** Sceau imperial de Jadeon : flotte dans son dos ; on ne le frappe qu'hors de son regard. */
    public static final DeferredHolder<EntityType<?>, EntityType<DungeonWeakPoint>> WEAK_POINT_SEAL =
            ENTITIES.registerEntityType("sceau_jade", DungeonWeakPoint::new, MobCategory.MISC,
                    b -> b.sized(1.2F, 1.8F).clientTrackingRange(24).fireImmune().noSave());
    /** Eclat (cristal, os, pierre...) qui saute, tournoie et rebondit ; teinte au choix. */
    public static final DeferredHolder<ParticleType<?>, ParticleType<ColorParticleOption>> SHARD = colored("donjon_eclat");
    /** Lueur douce qui monte en ondulant et s'eteint, toujours lumineuse ; teinte au choix. */
    public static final DeferredHolder<ParticleType<?>, ParticleType<ColorParticleOption>> GLINT = colored("donjon_lueur");
    /** Poussiere qui s'etale et retombe ; teinte au choix. */
    public static final DeferredHolder<ParticleType<?>, ParticleType<ColorParticleOption>> DUST = colored("donjon_poussiere");
    /** Etincelle en croix qui scintille sur place ; teinte au choix. */
    public static final DeferredHolder<ParticleType<?>, ParticleType<ColorParticleOption>> SPARK = colored("donjon_etincelle");

    // ---------------------------------------------------------------------------------------------- Geodrax (Mine d'Amethyste)
    public static final DeferredHolder<EntityType<?>, EntityType<GeodraxEntity>> GEODRAX =
            ENTITIES.registerEntityType("geodrax", GeodraxEntity::new, MobCategory.MONSTER, b -> b.sized(3.4F, 3.3F).clientTrackingRange(24));
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GEO_WAKE = sound("geodrax.eveil");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GEO_ROAR = sound("geodrax.rugissement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GEO_CLAWS = sound("geodrax.griffes");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GEO_TAIL = sound("geodrax.queue");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GEO_SHARDS = sound("geodrax.eclats");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GEO_SHARD_HIT = sound("geodrax.eclat_impact");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GEO_STALACTITE = sound("geodrax.stalactite");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GEO_ERUPTION = sound("geodrax.eruption");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GEO_ROLL = sound("geodrax.roulade");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GEO_BOUNCE = sound("geodrax.rebond");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GEO_SONG = sound("geodrax.chant");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GEO_PYLON = sound("geodrax.pylone");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GEO_PYLON_BREAK = sound("geodrax.pylone_brise");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GEO_STEP = sound("geodrax.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GEO_HURT = sound("geodrax.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GEO_DEATH = sound("geodrax.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GEO_AMBIENT = sound("geodrax.ambiance");
    public static final DeferredItem<SpawnEggItem> GEODRAX_EGG = ITEMS.registerItem("geodrax_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(GEODRAX.get())));

    // ---------------------------------------------------------------------------------------------- Morvran (Galion des Brumes)
    public static final DeferredHolder<EntityType<?>, EntityType<MorvranEntity>> MORVRAN =
            ENTITIES.registerEntityType("morvran", MorvranEntity::new, MobCategory.MONSTER, b -> b.sized(1.9F, 4.1F).clientTrackingRange(24));
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GAL_WAKE = sound("morvran.eveil");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GAL_ROAR = sound("morvran.rugissement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GAL_ANCHOR = sound("morvran.ancre");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GAL_CHAIN = sound("morvran.chaine");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GAL_THROW = sound("morvran.harpon");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GAL_ANCHOR_BACK = sound("morvran.ancre_retour");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GAL_BROADSIDE = sound("morvran.bordee");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GAL_CANNON = sound("morvran.canon");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GAL_BALL = sound("morvran.boulet");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GAL_SWELL = sound("morvran.lame");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GAL_MIST = sound("morvran.brume");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GAL_HOOK = sound("morvran.crochet");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GAL_BELL = sound("morvran.cloche");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GAL_BELL_BREAK = sound("morvran.cloche_brise");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GAL_STEP = sound("morvran.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GAL_HURT = sound("morvran.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GAL_DEATH = sound("morvran.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GAL_AMBIENT = sound("morvran.ambiance");
    public static final DeferredItem<SpawnEggItem> MORVRAN_EGG = ITEMS.registerItem("morvran_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(MORVRAN.get())));

    // ---------------------------------------------------------------------------------------------- Mycorhize (Grotte Mycelienne)
    public static final DeferredHolder<EntityType<?>, EntityType<MycorhizeEntity>> MYCORHIZE =
            ENTITIES.registerEntityType("mycorhize", MycorhizeEntity::new, MobCategory.MONSTER, b -> b.sized(2.0F, 4.2F).clientTrackingRange(24));
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MYC_WAKE = sound("mycorhize.eveil");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MYC_ROAR = sound("mycorhize.rugissement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MYC_CLUB = sound("mycorhize.massue");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MYC_SPORES = sound("mycorhize.spores");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MYC_ROOTS = sound("mycorhize.racines");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MYC_ROOT = sound("mycorhize.racine");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MYC_PUFFS = sound("mycorhize.vesses");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MYC_PUFF = sound("mycorhize.vesse");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MYC_PULSE = sound("mycorhize.onde");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MYC_SINK = sound("mycorhize.enfouir");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MYC_ERUPT = sound("mycorhize.jaillit");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MYC_BLOOM = sound("mycorhize.floraison");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MYC_BULB_BREAK = sound("mycorhize.bulbe_brise");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MYC_SPOREFALL = sound("mycorhize.sporee");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MYC_STEP = sound("mycorhize.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MYC_HURT = sound("mycorhize.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MYC_DEATH = sound("mycorhize.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MYC_AMBIENT = sound("mycorhize.ambiance");
    public static final DeferredItem<SpawnEggItem> MYCORHIZE_EGG = ITEMS.registerItem("mycorhize_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(MYCORHIZE.get())));
    // ---------------------------------------------------------------------------------------------- Ronceraine (Jardins Suspendus)
    public static final DeferredHolder<EntityType<?>, EntityType<RonceraineEntity>> RONCERAINE =
            ENTITIES.registerEntityType("ronceraine", RonceraineEntity::new, MobCategory.MONSTER, b -> b.sized(1.9F, 4.4F).clientTrackingRange(24));
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RON_WAKE = sound("ronceraine.eveil");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RON_HISS = sound("ronceraine.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RON_SHRIEK = sound("ronceraine.rugissement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RON_WHIP = sound("ronceraine.fouet");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RON_GRASP = sound("ronceraine.etreinte");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RON_THORN = sound("ronceraine.ronce");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RON_SEEDS = sound("ronceraine.graines");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RON_POD = sound("ronceraine.cosse");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RON_SWARM = sound("ronceraine.essaim");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RON_BUZZ = sound("ronceraine.bourdon");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RON_PETALS = sound("ronceraine.petales");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RON_GRAB = sound("ronceraine.saisie");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RON_COMMUNION = sound("ronceraine.communion");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RON_LILY_BREAK = sound("ronceraine.lys_brise");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RON_BLOOM = sound("ronceraine.eclosion");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RON_STEP = sound("ronceraine.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RON_DEATH = sound("ronceraine.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RON_AMBIENT = sound("ronceraine.ambiance");
    public static final DeferredItem<SpawnEggItem> RONCERAINE_EGG = ITEMS.registerItem("ronceraine_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(RONCERAINE.get())));
    // ---------------------------------------------------------------------------------------------- Vesperal (Catacombes de la Liche)
    public static final DeferredHolder<EntityType<?>, EntityType<VesperalEntity>> VESPERAL =
            ENTITIES.registerEntityType("vesperal", VesperalEntity::new, MobCategory.MONSTER, b -> b.sized(1.9F, 4.2F).clientTrackingRange(24));
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_VES_WAKE = sound("vesperal.eveil");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_VES_RASP = sound("vesperal.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_VES_HOWL = sound("vesperal.rugissement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_VES_CENSER = sound("vesperal.encensoir");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_VES_CHORD = sound("vesperal.accord");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_VES_KNELL = sound("vesperal.glas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_VES_PILLAR = sound("vesperal.tombe");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_VES_FUGUE = sound("vesperal.fugue");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_VES_NOTES = sound("vesperal.notes");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_VES_NOTE = sound("vesperal.note");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_VES_DIES = sound("vesperal.dies_irae");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_VES_REQUIEM = sound("vesperal.requiem");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_VES_PIPE_BREAK = sound("vesperal.tuyau_brise");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_VES_FINALE = sound("vesperal.final");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_VES_STEP = sound("vesperal.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_VES_DEATH = sound("vesperal.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_VES_AMBIENT = sound("vesperal.ambiance");
    public static final DeferredItem<SpawnEggItem> VESPERAL_EGG = ITEMS.registerItem("vesperal_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(VESPERAL.get())));
    // ---------------------------------------------------------------------------------------------- Fornax (Forge des Profondeurs)
    public static final DeferredHolder<EntityType<?>, EntityType<FornaxEntity>> FORNAX =
            ENTITIES.registerEntityType("fornax", FornaxEntity::new, MobCategory.MONSTER, b -> b.sized(2.4F, 4.4F).fireImmune().clientTrackingRange(24));
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FOR_WAKE = sound("fornax.eveil");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FOR_GRIND = sound("fornax.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FOR_ROAR = sound("fornax.rugissement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FOR_HAMMER = sound("fornax.marteau");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FOR_TONGS = sound("fornax.tenailles");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FOR_POUR = sound("fornax.coulee");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FOR_SPARKS = sound("fornax.etincelles");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FOR_RIVET = sound("fornax.rivet");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FOR_BELLOWS = sound("fornax.soufflet");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FOR_ANVIL = sound("fornax.enclume");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FOR_FURNACE = sound("fornax.fournaise");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FOR_FORGE = sound("fornax.forge");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FOR_RUNE_STRIKE = sound("fornax.frappe_runique");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FOR_ANVIL_BREAK = sound("fornax.enclume_brisee");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FOR_STEP = sound("fornax.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FOR_DEATH = sound("fornax.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FOR_AMBIENT = sound("fornax.ambiance");
    public static final DeferredItem<SpawnEggItem> FORNAX_EGG = ITEMS.registerItem("fornax_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(FORNAX.get())));

    // ---------------------------------------------------------------------------------------------- Ysolde (Manoir des Soupirs)
    public static final DeferredHolder<EntityType<?>, EntityType<YsoldeEntity>> YSOLDE =
            ENTITIES.registerEntityType("ysolde", YsoldeEntity::new, MobCategory.MONSTER, b -> b.sized(1.6F, 4.0F).clientTrackingRange(24));
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_YSO_WAKE = sound("ysolde.eveil");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_YSO_CRY = sound("ysolde.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_YSO_ROAR = sound("ysolde.rugissement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_YSO_LAUGH = sound("ysolde.rire");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_YSO_FAN = sound("ysolde.eventail");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_YSO_WALTZ = sound("ysolde.valse");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_YSO_CHANDELIERS = sound("ysolde.lustres");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_YSO_CHANDELIER = sound("ysolde.lustre");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_YSO_DANCERS = sound("ysolde.danseurs");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_YSO_DANCER = sound("ysolde.danseur");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_YSO_SIGH = sound("ysolde.soupir");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_YSO_CURTAIN = sound("ysolde.rideau");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_YSO_BALL = sound("ysolde.bal");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_YSO_DOUBLE = sound("ysolde.double");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_YSO_FOUND = sound("ysolde.trouvee");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_YSO_MIST = sound("ysolde.brume");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_YSO_STEP = sound("ysolde.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_YSO_DEATH = sound("ysolde.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_YSO_AMBIENT = sound("ysolde.ambiance");
    public static final DeferredItem<SpawnEggItem> YSOLDE_EGG = ITEMS.registerItem("ysolde_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(YSOLDE.get())));
    // ---------------------------------------------------------------------------------------------- Jadeon (Temple de Jade)
    public static final DeferredHolder<EntityType<?>, EntityType<JadeonEntity>> JADEON =
            ENTITIES.registerEntityType("jadeon", JadeonEntity::new, MobCategory.MONSTER, b -> b.sized(2.0F, 3.8F).clientTrackingRange(24));
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_JAD_WAKE = sound("jadeon.eveil");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_JAD_CRY = sound("jadeon.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_JAD_ROAR = sound("jadeon.rugissement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_JAD_LAUGH = sound("jadeon.rire");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_JAD_PALM = sound("jadeon.paume");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_JAD_DISCS = sound("jadeon.disques");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_JAD_DISC = sound("jadeon.disque");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_JAD_DRAGON = sound("jadeon.dragon");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_JAD_GATES = sound("jadeon.portes");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_JAD_GATE = sound("jadeon.porte");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_JAD_SCEPTER = sound("jadeon.sceptre");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_JAD_LOTUS = sound("jadeon.lotus");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_JAD_GAZE = sound("jadeon.regard");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_JAD_GONG = sound("jadeon.gong");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_JAD_STONE = sound("jadeon.petrifie");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_JAD_CRACK = sound("jadeon.fissure");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_JAD_SEAL_BREAK = sound("jadeon.sceau_brise");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_JAD_STEP = sound("jadeon.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_JAD_DEATH = sound("jadeon.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_JAD_AMBIENT = sound("jadeon.ambiance");
    public static final DeferredItem<SpawnEggItem> JADEON_EGG = ITEMS.registerItem("jadeon_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(JADEON.get())));
    // ---------------------------------------------------------------------------------------------- Alchimere (Laboratoire Corrompu)
    public static final DeferredHolder<EntityType<?>, EntityType<AlchimereEntity>> ALCHIMERE =
            ENTITIES.registerEntityType("alchimere", AlchimereEntity::new, MobCategory.MONSTER, b -> b.sized(2.4F, 4.0F).clientTrackingRange(24));
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ALC_WAKE = sound("alchimere.eveil");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ALC_CRY = sound("alchimere.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ALC_ROAR = sound("alchimere.rugissement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ALC_LAUGH = sound("alchimere.rire");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ALC_CLAW = sound("alchimere.pince");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ALC_JET = sound("alchimere.jet");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ALC_FLASKS = sound("alchimere.fioles");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ALC_FLASK = sound("alchimere.fiole");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ALC_GEYSER = sound("alchimere.geyser");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ALC_REACTION = sound("alchimere.reaction");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ALC_BUBBLE = sound("alchimere.bulle");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ALC_DELUGE = sound("alchimere.deluge");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ALC_BOIL = sound("alchimere.bouillon");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ALC_COAT = sound("alchimere.enduit");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ALC_NEUTRAL = sound("alchimere.neutralise");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ALC_BLAST = sound("alchimere.explosion");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ALC_VAT_BREAK = sound("alchimere.cuve_brisee");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ALC_STEP = sound("alchimere.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ALC_DEATH = sound("alchimere.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ALC_AMBIENT = sound("alchimere.ambiance");
    public static final DeferredItem<SpawnEggItem> ALCHIMERE_EGG = ITEMS.registerItem("alchimere_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(ALCHIMERE.get())));
    // ---------------------------------------------------------------------------------------------- Thalassar (Temple Englouti)
    public static final DeferredHolder<EntityType<?>, EntityType<ThalassarEntity>> THALASSAR =
            ENTITIES.registerEntityType("thalassar", ThalassarEntity::new, MobCategory.MONSTER, b -> b.sized(3.6F, 5.6F).clientTrackingRange(24));
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_THA_WAKE = sound("thalassar.eveil");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_THA_CRY = sound("thalassar.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_THA_ROAR = sound("thalassar.rugissement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_THA_SONG = sound("thalassar.chant");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_THA_BITE = sound("thalassar.morsure");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_THA_SPOUT = sound("thalassar.trombe");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_THA_SWIRL = sound("thalassar.tourbillon");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_THA_TAIL = sound("thalassar.queue");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_THA_CORAL = sound("thalassar.corail");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_THA_WAVE = sound("thalassar.raz");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_THA_DIVE = sound("thalassar.plongee");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_THA_BUBBLE = sound("thalassar.bulle");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_THA_RETURN = sound("thalassar.renvoi");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_THA_BURST = sound("thalassar.eclate");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_THA_HIT = sound("thalassar.touche");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_THA_GUARD = sound("thalassar.carapace");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_THA_STEP = sound("thalassar.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_THA_DEATH = sound("thalassar.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_THA_AMBIENT = sound("thalassar.ambiance");
    public static final DeferredItem<SpawnEggItem> THALASSAR_EGG = ITEMS.registerItem("thalassar_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(THALASSAR.get())));
    /** Bulle d'abysse (Thalassar) : crachee vers un joueur ; frappee, elle repart vers lui. Deplacee chaque tick par le boss. */
    public static final DeferredHolder<EntityType<?>, EntityType<DungeonWeakPoint>> WEAK_POINT_BUBBLE =
            ENTITIES.registerEntityType("bulle_abysse", DungeonWeakPoint::new, MobCategory.MISC,
                    b -> b.sized(1.3F, 1.3F).clientTrackingRange(24).updateInterval(1).fireImmune().noSave());

    // ---------------------------------------------------------------------------------------------- Palimpseste (Bibliotheque Arcanique)
    public static final DeferredHolder<EntityType<?>, EntityType<PalimpsesteEntity>> PALIMPSESTE =
            ENTITIES.registerEntityType("palimpseste", PalimpsesteEntity::new, MobCategory.MONSTER, b -> b.sized(3.2F, 5.0F).clientTrackingRange(24));
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PAL_WAKE = sound("palimpseste.eveil");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PAL_CRY = sound("palimpseste.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PAL_ROAR = sound("palimpseste.rugissement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PAL_WHISPER = sound("palimpseste.murmure");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PAL_SLAM = sound("palimpseste.claque");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PAL_PAGES = sound("palimpseste.pages");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PAL_PAGE = sound("palimpseste.page");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PAL_INK = sound("palimpseste.encre");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PAL_RUNES = sound("palimpseste.runes");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PAL_RUNE = sound("palimpseste.rune");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PAL_SHELVES = sound("palimpseste.rayonnages");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PAL_BOOK = sound("palimpseste.livre");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PAL_STORM = sound("palimpseste.tempete");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PAL_RIDDLE = sound("palimpseste.enigme");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PAL_TICK = sound("palimpseste.tic");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PAL_RIGHT = sound("palimpseste.juste");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PAL_WRONG = sound("palimpseste.faux");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PAL_TEAR = sound("palimpseste.brise");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PAL_STEP = sound("palimpseste.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PAL_DEATH = sound("palimpseste.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PAL_AMBIENT = sound("palimpseste.ambiance");
    public static final DeferredItem<SpawnEggItem> PALIMPSESTE_EGG = ITEMS.registerItem("palimpseste_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(PALIMPSESTE.get())));

    // ---------------------------------------------------------------------------------------------- Invictus (Colisee des Champions)
    public static final DeferredHolder<EntityType<?>, EntityType<InvictusEntity>> INVICTUS =
            ENTITIES.registerEntityType("invictus", InvictusEntity::new, MobCategory.MONSTER, b -> b.sized(3.0F, 6.2F).clientTrackingRange(24));
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_INV_WAKE = sound("invictus.eveil");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_INV_CRY = sound("invictus.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_INV_ROAR = sound("invictus.rugissement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_INV_CROWD = sound("invictus.foule");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_INV_BOO = sound("invictus.huee");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_INV_SLASH = sound("invictus.taille");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_INV_SHIELD = sound("invictus.bouclier");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_INV_PILUM = sound("invictus.pilum");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_INV_CALL = sound("invictus.appel");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_INV_SAND = sound("invictus.sable");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_INV_GATES = sound("invictus.lions");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_INV_LION = sound("invictus.lion");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_INV_LAND = sound("invictus.saut");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_INV_HORN = sound("invictus.cor");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_INV_TRIAL = sound("invictus.epreuve");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_INV_THUMB = sound("invictus.pouce");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_INV_HIT = sound("invictus.touche");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_INV_STEP = sound("invictus.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_INV_DEATH = sound("invictus.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_INV_AMBIENT = sound("invictus.ambiance");
    public static final DeferredItem<SpawnEggItem> INVICTUS_EGG = ITEMS.registerItem("invictus_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(INVICTUS.get())));

    // ---------------------------------------------------------------------------------------------- Le Grand Cadran (Tour de l'Horloge)
    public static final DeferredHolder<EntityType<?>, EntityType<CadranEntity>> CADRAN =
            ENTITIES.registerEntityType("cadran", CadranEntity::new, MobCategory.MONSTER, b -> b.sized(3.0F, 6.2F).clientTrackingRange(24));
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CAD_WAKE = sound("cadran.eveil");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CAD_CRY = sound("cadran.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CAD_ROAR = sound("cadran.rugissement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CAD_TICK = sound("cadran.tictac");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CAD_SLASH = sound("cadran.aiguille");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CAD_PENDULUM = sound("cadran.pendule");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CAD_GEARS = sound("cadran.engrenages");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CAD_GEAR = sound("cadran.rouage");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CAD_CHIME = sound("cadran.carillon");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CAD_TOLL = sound("cadran.glas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CAD_STOP = sound("cadran.arret");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CAD_FREEZE = sound("cadran.fige");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CAD_REWIND = sound("cadran.rembobine");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CAD_CLOCK = sound("cadran.cadran");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CAD_LOCK = sound("cadran.clac");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CAD_MIDNIGHT = sound("cadran.minuit");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CAD_SWEEP = sound("cadran.trotteuse");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CAD_HIT = sound("cadran.touche");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CAD_STEP = sound("cadran.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CAD_DEATH = sound("cadran.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CAD_AMBIENT = sound("cadran.ambiance");
    public static final DeferredItem<SpawnEggItem> CADRAN_EGG = ITEMS.registerItem("cadran_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(CADRAN.get())));

    // ---------------------------------------------------------------------------------------------- L'Oeil du Cyclone (Temple des Tempetes)
    public static final DeferredHolder<EntityType<?>, EntityType<CycloneEntity>> CYCLONE =
            ENTITIES.registerEntityType("cyclone", CycloneEntity::new, MobCategory.MONSTER, b -> b.sized(3.0F, 6.6F).clientTrackingRange(24));
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CYC_WAKE = sound("cyclone.eveil");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CYC_CRY = sound("cyclone.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CYC_ROAR = sound("cyclone.rugissement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CYC_SPEAR = sound("cyclone.foudre");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CYC_GUST = sound("cyclone.rafale");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CYC_CALL = sound("cyclone.eclairs");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CYC_BOLT = sound("cyclone.eclair");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CYC_TORNADOES = sound("cyclone.tornades");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CYC_TORNADO = sound("cyclone.tornade");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CYC_HAIL = sound("cyclone.grele");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CYC_THUNDER = sound("cyclone.tonnerre");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CYC_EYE = sound("cyclone.oeil");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CYC_DRAFT = sound("cyclone.courant");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CYC_BLOW = sound("cyclone.souffle");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CYC_EYE_HIT = sound("cyclone.coup_oeil");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CYC_FALL = sound("cyclone.chute");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CYC_STORM = sound("cyclone.orage");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CYC_HIT = sound("cyclone.touche");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CYC_STEP = sound("cyclone.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CYC_DEATH = sound("cyclone.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CYC_AMBIENT = sound("cyclone.ambiance");
    public static final DeferredItem<SpawnEggItem> CYCLONE_EGG = ITEMS.registerItem("cyclone_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(CYCLONE.get())));

    // ---------------------------------------------------------------------------------------------- Le Coeur du Silence (Cite du Silence)
    public static final DeferredHolder<EntityType<?>, EntityType<SilenceEntity>> SILENCE =
            ENTITIES.registerEntityType("silence", SilenceEntity::new, MobCategory.MONSTER, b -> b.sized(2.8F, 6.0F).clientTrackingRange(24));
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SIL_WAKE = sound("silence.eveil");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SIL_CRY = sound("silence.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SIL_ROAR = sound("silence.rugissement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SIL_SLAM = sound("silence.frappe");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SIL_SCREAM = sound("silence.cri_muet");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SIL_CLAP = sound("silence.echos");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SIL_ECHO = sound("silence.echo");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SIL_BEAT = sound("silence.battement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SIL_HANDS = sound("silence.mains");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SIL_HAND = sound("silence.main");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SIL_BELL = sound("silence.chape");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SIL_MAZE = sound("silence.cocon");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SIL_PULSE = sound("silence.pulsation");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SIL_WALL = sound("silence.mur");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SIL_HEART_HIT = sound("silence.coup_coeur");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SIL_FALL = sound("silence.chute");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SIL_SILENCE = sound("silence.grand_silence");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SIL_HIT = sound("silence.touche");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SIL_STEP = sound("silence.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SIL_DEATH = sound("silence.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SIL_AMBIENT = sound("silence.ambiance");
    public static final DeferredItem<SpawnEggItem> SILENCE_EGG = ITEMS.registerItem("silence_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(SILENCE.get())));

    static {
        ModEntities.SPAWNABLE.put("geodrax", GEODRAX);
        ModEntities.SPAWNABLE.put("morvran", MORVRAN);
        ModEntities.SPAWNABLE.put("mycorhize", MYCORHIZE);
        ModEntities.SPAWNABLE.put("ronceraine", RONCERAINE);
        ModEntities.SPAWNABLE.put("vesperal", VESPERAL);
        ModEntities.SPAWNABLE.put("fornax", FORNAX);
        ModEntities.SPAWNABLE.put("ysolde", YSOLDE);
        ModEntities.SPAWNABLE.put("jadeon", JADEON);
        ModEntities.SPAWNABLE.put("alchimere", ALCHIMERE);
        ModEntities.SPAWNABLE.put("thalassar", THALASSAR);
        ModEntities.SPAWNABLE.put("palimpseste", PALIMPSESTE);
        ModEntities.SPAWNABLE.put("invictus", INVICTUS);
        ModEntities.SPAWNABLE.put("cadran", CADRAN);
        ModEntities.SPAWNABLE.put("cyclone", CYCLONE);
        ModEntities.SPAWNABLE.put("silence", SILENCE);
    }

    private DungeonBossRegistry() {
    }

    private static DeferredHolder<SoundEvent, SoundEvent> sound(String name) {
        return SOUNDS.register(name, () -> SoundEvent.createVariableRangeEvent(MMORPG.id(name)));
    }

    private static DeferredHolder<ParticleType<?>, ParticleType<ColorParticleOption>> colored(String name) {
        return PARTICLES.register(name, () -> new ParticleType<ColorParticleOption>(false) {
            @Override
            public MapCodec<ColorParticleOption> codec() {
                return ColorParticleOption.codec(this);
            }

            @Override
            public StreamCodec<? super RegistryFriendlyByteBuf, ColorParticleOption> streamCodec() {
                return ColorParticleOption.streamCodec(this);
            }
        });
    }

    /** Particule teintee (rgb sans alpha). */
    public static ColorParticleOption p(DeferredHolder<ParticleType<?>, ParticleType<ColorParticleOption>> type, int rgb) {
        return ColorParticleOption.create(type.get(), 0xFF000000 | rgb);
    }

    public static void register(IEventBus bus) {
        ENTITIES.register(bus);
        SOUNDS.register(bus);
        PARTICLES.register(bus);
        ITEMS.register(bus);
        bus.addListener(DungeonBossRegistry::attributes);
        bus.addListener(DungeonBossRegistry::creativeTab);
    }

    private static void attributes(EntityAttributeCreationEvent event) {
        event.put(GEODRAX.get(), RpgBoss.createBossAttributes()
                .add(Attributes.MAX_HEALTH, 1400)
                .add(Attributes.MOVEMENT_SPEED, 0.24)
                .add(Attributes.ARMOR, 10)
                .add(Attributes.KNOCKBACK_RESISTANCE, 1.0)
                .add(Attributes.ATTACK_DAMAGE, 9)
                .build());
        event.put(MORVRAN.get(), RpgBoss.createBossAttributes()
                .add(Attributes.MAX_HEALTH, 1600)
                .add(Attributes.MOVEMENT_SPEED, 0.25)
                .add(Attributes.ARMOR, 8)
                .add(Attributes.KNOCKBACK_RESISTANCE, 1.0)
                .add(Attributes.ATTACK_DAMAGE, 10)
                .build());
        event.put(MYCORHIZE.get(), RpgBoss.createBossAttributes()
                .add(Attributes.MAX_HEALTH, 1700)
                .add(Attributes.MOVEMENT_SPEED, 0.23)
                .add(Attributes.ARMOR, 9)
                .add(Attributes.KNOCKBACK_RESISTANCE, 1.0)
                .add(Attributes.ATTACK_DAMAGE, 11)
                .build());
        event.put(RONCERAINE.get(), RpgBoss.createBossAttributes()
                .add(Attributes.MAX_HEALTH, 1800)
                .add(Attributes.MOVEMENT_SPEED, 0.25)
                .add(Attributes.ARMOR, 8)
                .add(Attributes.KNOCKBACK_RESISTANCE, 1.0)
                .add(Attributes.ATTACK_DAMAGE, 12)
                .build());
        event.put(VESPERAL.get(), RpgBoss.createBossAttributes()
                .add(Attributes.MAX_HEALTH, 1900)
                .add(Attributes.MOVEMENT_SPEED, 0.24)
                .add(Attributes.ARMOR, 9)
                .add(Attributes.KNOCKBACK_RESISTANCE, 1.0)
                .add(Attributes.ATTACK_DAMAGE, 13)
                .build());
        event.put(FORNAX.get(), RpgBoss.createBossAttributes()
                .add(Attributes.MAX_HEALTH, 2000)
                .add(Attributes.MOVEMENT_SPEED, 0.22)
                .add(Attributes.ARMOR, 12)
                .add(Attributes.KNOCKBACK_RESISTANCE, 1.0)
                .add(Attributes.ATTACK_DAMAGE, 14)
                .build());
        event.put(YSOLDE.get(), RpgBoss.createBossAttributes()
                .add(Attributes.MAX_HEALTH, 2100)
                .add(Attributes.MOVEMENT_SPEED, 0.27)
                .add(Attributes.ARMOR, 8)
                .add(Attributes.KNOCKBACK_RESISTANCE, 1.0)
                .add(Attributes.ATTACK_DAMAGE, 15)
                .build());
        event.put(JADEON.get(), RpgBoss.createBossAttributes()
                .add(Attributes.MAX_HEALTH, 2300)
                .add(Attributes.MOVEMENT_SPEED, 0.24)
                .add(Attributes.ARMOR, 12)
                .add(Attributes.KNOCKBACK_RESISTANCE, 1.0)
                .add(Attributes.ATTACK_DAMAGE, 16)
                .build());
        event.put(ALCHIMERE.get(), RpgBoss.createBossAttributes()
                .add(Attributes.MAX_HEALTH, 2500)
                .add(Attributes.MOVEMENT_SPEED, 0.25)
                .add(Attributes.ARMOR, 12)
                .add(Attributes.KNOCKBACK_RESISTANCE, 1.0)
                .add(Attributes.ATTACK_DAMAGE, 17)
                .build());
        event.put(THALASSAR.get(), RpgBoss.createBossAttributes()
                .add(Attributes.MAX_HEALTH, 2600)
                .add(Attributes.MOVEMENT_SPEED, 0.27)
                .add(Attributes.ARMOR, 12)
                .add(Attributes.KNOCKBACK_RESISTANCE, 1.0)
                .add(Attributes.ATTACK_DAMAGE, 18)
                .build());
        event.put(PALIMPSESTE.get(), RpgBoss.createBossAttributes()
                .add(Attributes.MAX_HEALTH, 2700)
                .add(Attributes.MOVEMENT_SPEED, 0.26)
                .add(Attributes.ARMOR, 12)
                .add(Attributes.KNOCKBACK_RESISTANCE, 1.0)
                .add(Attributes.ATTACK_DAMAGE, 19)
                .build());
        event.put(INVICTUS.get(), RpgBoss.createBossAttributes()
                .add(Attributes.MAX_HEALTH, 2800)
                .add(Attributes.MOVEMENT_SPEED, 0.27)
                .add(Attributes.ARMOR, 14)
                .add(Attributes.KNOCKBACK_RESISTANCE, 1.0)
                .add(Attributes.ATTACK_DAMAGE, 20)
                .build());
        event.put(SILENCE.get(), RpgBoss.createBossAttributes()
                .add(Attributes.MAX_HEALTH, 3000)
                .add(Attributes.MOVEMENT_SPEED, 0.24)
                .add(Attributes.ARMOR, 15)
                .add(Attributes.KNOCKBACK_RESISTANCE, 1.0)
                .add(Attributes.ATTACK_DAMAGE, 24)
                .build());
        event.put(CYCLONE.get(), RpgBoss.createBossAttributes()
                .add(Attributes.MAX_HEALTH, 3000)
                .add(Attributes.MOVEMENT_SPEED, 0.25)
                .add(Attributes.ARMOR, 14)
                .add(Attributes.KNOCKBACK_RESISTANCE, 1.0)
                .add(Attributes.ATTACK_DAMAGE, 22)
                .build());
        event.put(CADRAN.get(), RpgBoss.createBossAttributes()
                .add(Attributes.MAX_HEALTH, 3000)
                .add(Attributes.MOVEMENT_SPEED, 0.25)
                .add(Attributes.ARMOR, 14)
                .add(Attributes.KNOCKBACK_RESISTANCE, 1.0)
                .add(Attributes.ATTACK_DAMAGE, 22)
                .build());
        event.put(WEAK_POINT_BUBBLE.get(), net.minecraft.world.entity.Mob.createMobAttributes()
                .add(Attributes.MAX_HEALTH, 40)
                .add(Attributes.KNOCKBACK_RESISTANCE, 1.0)
                .build());
        event.put(WEAK_POINT_SEAL.get(), net.minecraft.world.entity.Mob.createMobAttributes()
                .add(Attributes.MAX_HEALTH, 40)
                .add(Attributes.KNOCKBACK_RESISTANCE, 1.0)
                .build());
        event.put(WEAK_POINT_DOUBLE.get(), net.minecraft.world.entity.Mob.createMobAttributes()
                .add(Attributes.MAX_HEALTH, 40)
                .add(Attributes.KNOCKBACK_RESISTANCE, 1.0)
                .build());
        event.put(WEAK_POINT_ANVIL.get(), net.minecraft.world.entity.Mob.createMobAttributes()
                .add(Attributes.MAX_HEALTH, 40)
                .add(Attributes.KNOCKBACK_RESISTANCE, 1.0)
                .build());
        event.put(WEAK_POINT_PIPE.get(), net.minecraft.world.entity.Mob.createMobAttributes()
                .add(Attributes.MAX_HEALTH, 40)
                .add(Attributes.KNOCKBACK_RESISTANCE, 1.0)
                .build());
        event.put(WEAK_POINT_LILY.get(), net.minecraft.world.entity.Mob.createMobAttributes()
                .add(Attributes.MAX_HEALTH, 40)
                .add(Attributes.KNOCKBACK_RESISTANCE, 1.0)
                .build());
        event.put(WEAK_POINT_SPORE.get(), net.minecraft.world.entity.Mob.createMobAttributes()
                .add(Attributes.MAX_HEALTH, 40)
                .add(Attributes.KNOCKBACK_RESISTANCE, 1.0)
                .build());
        event.put(WEAK_POINT_BELL.get(), net.minecraft.world.entity.Mob.createMobAttributes()
                .add(Attributes.MAX_HEALTH, 40)
                .add(Attributes.KNOCKBACK_RESISTANCE, 1.0)
                .build());
        event.put(WEAK_POINT.get(), net.minecraft.world.entity.Mob.createMobAttributes()
                .add(Attributes.MAX_HEALTH, 40)
                .add(Attributes.KNOCKBACK_RESISTANCE, 1.0)
                .build());
    }

    private static void creativeTab(BuildCreativeModeTabContentsEvent event) {
        if (event.getTabKey() == CreativeModeTabs.SPAWN_EGGS) {
            event.accept(GEODRAX_EGG.get());
            event.accept(MORVRAN_EGG.get());
            event.accept(MYCORHIZE_EGG.get());
            event.accept(RONCERAINE_EGG.get());
            event.accept(VESPERAL_EGG.get());
            event.accept(FORNAX_EGG.get());
            event.accept(YSOLDE_EGG.get());
            event.accept(JADEON_EGG.get());
            event.accept(ALCHIMERE_EGG.get());
            event.accept(THALASSAR_EGG.get());
            event.accept(PALIMPSESTE_EGG.get());
            event.accept(INVICTUS_EGG.get());
            event.accept(CADRAN_EGG.get());
            event.accept(CYCLONE_EGG.get());
            event.accept(SILENCE_EGG.get());
        }
    }
}
