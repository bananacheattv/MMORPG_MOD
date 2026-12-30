package com.mmorpg.entity.donjonmob.galion;

import com.mmorpg.entity.RpgMonster;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.neoforged.neoforge.registries.DeferredHolder;

import static com.mmorpg.entity.donjonmob.DungeonMobRegistry.mob;
import static com.mmorpg.entity.donjonmob.DungeonMobRegistry.sound;

/** Mobs exclusifs du Galion des Brumes : Noyeur, Crabesque, Mortier, Goelande, Brumelin. */
public final class GalionMobs {
    /** Couleurs du galion : eau de mer (sombre, claire), ecume, brume, algues, rouille. */
    public static final int EAU = 0x2F6F7A, EAU_CLAIRE = 0x5AA6B0, ECUME = 0xDCF0F0, BRUME = 0x5FA8C8, ALGUE = 0x3B7136, ROUILLE = 0x8F5122;

    // ---------------------------------------------------------------------------------------------- Noyeur
    public static final DeferredHolder<EntityType<?>, EntityType<NoyeurEntity>> NOYEUR = mob("noyeur", NoyeurEntity::new, 1.0F, 2.0F,
            () -> RpgMonster.createAttributes()
                    .add(Attributes.MAX_HEALTH, 100)
                    .add(Attributes.MOVEMENT_SPEED, 0.23)
                    .add(Attributes.ARMOR, 5)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.6)
                    .add(Attributes.FOLLOW_RANGE, 28)
                    .add(Attributes.STEP_HEIGHT, 1.0)
                    .build());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_NOY_STEP = sound("noyeur.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_NOY_DRIP = sound("noyeur.goutte");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_NOY_THRUST = sound("noyeur.estoc");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_NOY_THROW = sound("noyeur.lance");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_NOY_HIT = sound("noyeur.touche");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_NOY_ROPE = sound("noyeur.corde");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_NOY_WAVE = sound("noyeur.deferlante");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_NOY_SPLASH = sound("noyeur.gerbe");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_NOY_GURGLE = sound("noyeur.gargouille");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_NOY_HURT = sound("noyeur.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_NOY_DEATH = sound("noyeur.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_NOY_AMBIENT = sound("noyeur.ambiance");

    // ---------------------------------------------------------------------------------------------- Crabesque
    public static final DeferredHolder<EntityType<?>, EntityType<CrabesqueEntity>> CRABESQUE = mob("crabesque", CrabesqueEntity::new, 1.4F, 1.2F,
            () -> RpgMonster.createAttributes()
                    .add(Attributes.MAX_HEALTH, 95)
                    .add(Attributes.MOVEMENT_SPEED, 0.27)
                    .add(Attributes.ARMOR, 9)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.7)
                    .add(Attributes.FOLLOW_RANGE, 26)
                    .add(Attributes.STEP_HEIGHT, 1.0)
                    .build());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CRA_STEP = sound("crabesque.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CRA_CLACK = sound("crabesque.clac");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CRA_CRUSH = sound("crabesque.pince");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CRA_WITHDRAW = sound("crabesque.rentre");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CRA_SPIN = sound("crabesque.toupie");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CRA_SLAM = sound("crabesque.choc");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CRA_BLOW = sound("crabesque.souffle");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CRA_POP = sound("crabesque.bulle");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CRA_HISS = sound("crabesque.siffle");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CRA_HURT = sound("crabesque.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CRA_DEATH = sound("crabesque.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CRA_AMBIENT = sound("crabesque.ambiance");

    // ---------------------------------------------------------------------------------------------- Mortier
    public static final DeferredHolder<EntityType<?>, EntityType<MortierEntity>> MORTIER = mob("mortier", MortierEntity::new, 0.9F, 1.9F,
            () -> RpgMonster.createAttributes()
                    .add(Attributes.MAX_HEALTH, 70)
                    .add(Attributes.MOVEMENT_SPEED, 0.24)
                    .add(Attributes.ARMOR, 2)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.3)
                    .add(Attributes.FOLLOW_RANGE, 32)
                    .add(Attributes.STEP_HEIGHT, 1.0)
                    .build());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MOR_FLOAT = sound("mortier.flotte");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MOR_FUSE = sound("mortier.meche");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MOR_SHOT = sound("mortier.tir");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MOR_WHISTLE = sound("mortier.sifflement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MOR_BLAST = sound("mortier.explosion");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MOR_SWING = sound("mortier.fauche");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MOR_BURN = sound("mortier.brule");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MOR_CACKLE = sound("mortier.ricane");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MOR_HURT = sound("mortier.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MOR_DEATH = sound("mortier.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MOR_AMBIENT = sound("mortier.ambiance");

    // ---------------------------------------------------------------------------------------------- Goelande
    public static final DeferredHolder<EntityType<?>, EntityType<GoelandeEntity>> GOELANDE = mob("goelande", GoelandeEntity::new, 1.2F, 1.0F,
            () -> RpgMonster.createAttributes()
                    .add(Attributes.MAX_HEALTH, 60)
                    .add(Attributes.MOVEMENT_SPEED, 0.3)
                    .add(Attributes.FLYING_SPEED, 0.4)
                    .add(Attributes.ARMOR, 2)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.1)
                    .add(Attributes.FOLLOW_RANGE, 32)
                    .build());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GOE_FLAP = sound("goelande.aile");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GOE_CALL = sound("goelande.piaule");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GOE_DIVE = sound("goelande.plonge");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GOE_RAKE = sound("goelande.griffe");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GOE_WAKE = sound("goelande.sillage");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GOE_SCREAM = sound("goelande.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GOE_FLOCK = sound("goelande.nuee");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GOE_BURST = sound("goelande.touche");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GOE_GUST = sound("goelande.bourrasque");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GOE_HURT = sound("goelande.blesse");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GOE_DEATH = sound("goelande.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GOE_AMBIENT = sound("goelande.ambiance");

    // ---------------------------------------------------------------------------------------------- Brumelin
    public static final DeferredHolder<EntityType<?>, EntityType<BrumelinEntity>> BRUMELIN = mob("brumelin", BrumelinEntity::new, 0.9F, 1.9F,
            () -> RpgMonster.createAttributes()
                    .add(Attributes.MAX_HEALTH, 75)
                    .add(Attributes.MOVEMENT_SPEED, 0.27)
                    .add(Attributes.ARMOR, 3)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.4)
                    .add(Attributes.FOLLOW_RANGE, 30)
                    .add(Attributes.STEP_HEIGHT, 1.0)
                    .build());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BRU_RUSTLE = sound("brumelin.flotte");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BRU_SLASH = sound("brumelin.griffe");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BRU_REND = sound("brumelin.touche");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BRU_FADE = sound("brumelin.dissout");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BRU_EMERGE = sound("brumelin.surgit");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BRU_BELL = sound("brumelin.cloche");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BRU_FOG = sound("brumelin.brouillard");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BRU_WHISPER = sound("brumelin.murmure");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BRU_HURT = sound("brumelin.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BRU_DEATH = sound("brumelin.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_BRU_AMBIENT = sound("brumelin.ambiance");

    private GalionMobs() {
    }

    /** Charge la classe (et donc les enregistrements ci-dessus) avant l'inscription des registres. */
    public static void init() {
    }
}
