package com.mmorpg.entity.donjonmob.crypte;

import com.mmorpg.entity.RpgMonster;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.neoforged.neoforge.registries.DeferredHolder;

import static com.mmorpg.entity.donjonmob.DungeonMobRegistry.mob;
import static com.mmorpg.entity.donjonmob.DungeonMobRegistry.sound;

/** Mobs exclusifs de la Crypte Gobeline : Mousserain, Ratelier Chandeleur, Malletier, Fossoyeur. */
public final class CrypteMobs {
    /** Couleurs de la crypte : mousse, spores (vif, pale), pierre, toile rouge des gobelins, cire des bougies. */
    public static final int MOUSSE = 0x57882E, SPORE = 0x9BE36A, PALE = 0xC8FF9A, PIERRE = 0x62645B, ROUGE = 0xA33A2A, CIRE = 0xE2D9AD;
    /** Flammes des cierges : coeur, bord. */
    public static final int FLAMME = 0xFFC864, BRAISE = 0xE89A32;
    /** Or des pieces, bois de la malle, chair de la langue. */
    public static final int OR = 0xF0C94A, BOIS = 0x5C4120, LANGUE = 0xA8393E;
    /** Terre remuee (sombre, claire), lueur de la lanterne. */
    public static final int TERRE = 0x58412B, TERRE_CLAIRE = 0x8A6C49, LANTERNE = 0xD8F07A;

    // ---------------------------------------------------------------------------------------------- Mousserain
    public static final DeferredHolder<EntityType<?>, EntityType<MousserainEntity>> MOUSSERAIN = mob("mousserain", MousserainEntity::new, 1.2F, 2.4F,
            () -> RpgMonster.createAttributes()
                    .add(Attributes.MAX_HEALTH, 110)
                    .add(Attributes.MOVEMENT_SPEED, 0.21)
                    .add(Attributes.ARMOR, 10)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.85)
                    .add(Attributes.FOLLOW_RANGE, 24)
                    .add(Attributes.STEP_HEIGHT, 1.0)
                    .build());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MOU_STEP = sound("mousserain.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MOU_RAISE = sound("mousserain.leve");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MOU_SLASH = sound("mousserain.taille");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MOU_WAVE = sound("mousserain.onde");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MOU_GUARD = sound("mousserain.garde");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MOU_BLOCK = sound("mousserain.bloque");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MOU_CHARGE = sound("mousserain.charge");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MOU_BASH = sound("mousserain.bouclier");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MOU_SPORES = sound("mousserain.spores");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MOU_CLOUD = sound("mousserain.nuage");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MOU_RUMBLE = sound("mousserain.grondement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MOU_HURT = sound("mousserain.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MOU_DEATH = sound("mousserain.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MOU_AMBIENT = sound("mousserain.ambiance");

    // ---------------------------------------------------------------------------------------------- Ratelier
    public static final DeferredHolder<EntityType<?>, EntityType<RatelierEntity>> RATELIER = mob("ratelier", RatelierEntity::new, 1.2F, 0.9F,
            () -> RpgMonster.createAttributes()
                    .add(Attributes.MAX_HEALTH, 70)
                    .add(Attributes.MOVEMENT_SPEED, 0.33)
                    .add(Attributes.ARMOR, 3)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.2)
                    .add(Attributes.FOLLOW_RANGE, 28)
                    .add(Attributes.STEP_HEIGHT, 1.0)
                    .build());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RAT_STEP = sound("ratelier.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RAT_SQUEAK = sound("ratelier.couine");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RAT_HISS = sound("ratelier.siffle");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RAT_BITE = sound("ratelier.morsure");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RAT_DASH = sound("ratelier.ruee");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RAT_CALL = sound("ratelier.nuee");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RAT_HORDE = sound("ratelier.horde");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RAT_CHAIN = sound("ratelier.chaine");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RAT_HURT = sound("ratelier.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RAT_DEATH = sound("ratelier.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RAT_AMBIENT = sound("ratelier.ambiance");

    // ---------------------------------------------------------------------------------------------- Chandeleur
    public static final DeferredHolder<EntityType<?>, EntityType<ChandeleurEntity>> CHANDELEUR = mob("chandeleur", ChandeleurEntity::new, 1.1F, 2.1F,
            () -> RpgMonster.createAttributes()
                    .add(Attributes.MAX_HEALTH, 80)
                    .add(Attributes.MOVEMENT_SPEED, 0.24)
                    .add(Attributes.ARMOR, 4)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.4)
                    .add(Attributes.FOLLOW_RANGE, 26)
                    .add(Attributes.STEP_HEIGHT, 1.0)
                    .build());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHA_STEP = sound("chandeleur.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHA_CLAW = sound("chandeleur.griffe");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHA_SCOOP = sound("chandeleur.puise");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHA_THROW = sound("chandeleur.jet");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHA_SIZZLE = sound("chandeleur.flaque");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHA_SNUFF = sound("chandeleur.souffle");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHA_ROAR = sound("chandeleur.embrase");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHA_MOAN = sound("chandeleur.gemit");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHA_HURT = sound("chandeleur.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHA_DEATH = sound("chandeleur.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHA_AMBIENT = sound("chandeleur.ambiance");

    // ---------------------------------------------------------------------------------------------- Malletier
    public static final DeferredHolder<EntityType<?>, EntityType<MalletierEntity>> MALLETIER = mob("malletier", MalletierEntity::new, 1.0F, 1.2F,
            () -> RpgMonster.createAttributes()
                    .add(Attributes.MAX_HEALTH, 75)
                    .add(Attributes.MOVEMENT_SPEED, 0.3)
                    .add(Attributes.ARMOR, 8)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.5)
                    .add(Attributes.FOLLOW_RANGE, 24)
                    .add(Attributes.STEP_HEIGHT, 1.0)
                    .build());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MAL_STEP = sound("malletier.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MAL_CREAK = sound("malletier.grince");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MAL_BITE = sound("malletier.morsure");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MAL_SLAM = sound("malletier.claque");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MAL_TONGUE = sound("malletier.langue");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MAL_REEL = sound("malletier.happe");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MAL_HOARD = sound("malletier.tresor");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MAL_COINS = sound("malletier.pieces");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MAL_GROWL = sound("malletier.grogne");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MAL_HURT = sound("malletier.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MAL_DEATH = sound("malletier.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MAL_AMBIENT = sound("malletier.ambiance");

    // ---------------------------------------------------------------------------------------------- Fossoyeur
    public static final DeferredHolder<EntityType<?>, EntityType<FossoyeurEntity>> FOSSOYEUR = mob("fossoyeur", FossoyeurEntity::new, 1.0F, 2.1F,
            () -> RpgMonster.createAttributes()
                    .add(Attributes.MAX_HEALTH, 90)
                    .add(Attributes.MOVEMENT_SPEED, 0.25)
                    .add(Attributes.ARMOR, 5)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.5)
                    .add(Attributes.FOLLOW_RANGE, 28)
                    .add(Attributes.STEP_HEIGHT, 1.0)
                    .build());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FOS_STEP = sound("fossoyeur.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FOS_SCRAPE = sound("fossoyeur.racle");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FOS_DIG = sound("fossoyeur.creuse");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FOS_THROW = sound("fossoyeur.jette");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FOS_CLANG = sound("fossoyeur.gong");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FOS_BURROW = sound("fossoyeur.terrier");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FOS_UNDER = sound("fossoyeur.sous_terre");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FOS_BURST = sound("fossoyeur.jaillit");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FOS_GROAN = sound("fossoyeur.rale");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FOS_HURT = sound("fossoyeur.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FOS_DEATH = sound("fossoyeur.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FOS_AMBIENT = sound("fossoyeur.ambiance");

    private CrypteMobs() {
    }

    /** Charge la classe (et donc les enregistrements ci-dessus) avant l'inscription des registres. */
    public static void init() {
    }
}
