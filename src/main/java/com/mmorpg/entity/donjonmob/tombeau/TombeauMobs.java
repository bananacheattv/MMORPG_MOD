package com.mmorpg.entity.donjonmob.tombeau;

import com.mmorpg.entity.RpgMonster;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.neoforged.neoforge.registries.DeferredHolder;

import static com.mmorpg.entity.donjonmob.DungeonMobRegistry.mob;
import static com.mmorpg.entity.donjonmob.DungeonMobRegistry.sound;

/** Mobs exclusifs du Tombeau des Sables : Scarabor, Sphinxet, Ushabti, Uraeus, Horakhet. */
public final class TombeauMobs {
    /** Couleurs du tombeau : or, sable, lapis, faience, cornaline, soleil. */
    public static final int OR = 0xE2AA2C, SABLE = 0xD8B47A, LAPIS = 0x2C4EA0, FAIENCE = 0x48C8B0, CORNALINE = 0xD4482A, SOLEIL = 0xFFCC3C;

    // ---------------------------------------------------------------------------------------------- Scarabor
    public static final DeferredHolder<EntityType<?>, EntityType<ScaraborEntity>> SCARABOR = mob("scarabor", ScaraborEntity::new, 1.4F, 1.0F,
            () -> RpgMonster.createAttributes()
                    .add(Attributes.MAX_HEALTH, 120)
                    .add(Attributes.MOVEMENT_SPEED, 0.3)
                    .add(Attributes.ARMOR, 10)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.6)
                    .add(Attributes.FOLLOW_RANGE, 28)
                    .add(Attributes.STEP_HEIGHT, 1.0)
                    .build());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SCA_STEP = sound("scarabor.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SCA_CLICK = sound("scarabor.cliquette");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SCA_SHOVEL = sound("scarabor.pelle");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SCA_TOSS = sound("scarabor.projette");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SCA_RAKE = sound("scarabor.ratisse");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SCA_ROLL = sound("scarabor.roule");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SCA_BURST = sound("scarabor.eclate");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SCA_ELYTRA = sound("scarabor.elytres");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SCA_STORM = sound("scarabor.tempete");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SCA_HURT = sound("scarabor.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SCA_DEATH = sound("scarabor.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SCA_AMBIENT = sound("scarabor.ambiance");

    // ---------------------------------------------------------------------------------------------- Sphinxet
    public static final DeferredHolder<EntityType<?>, EntityType<SphinxetEntity>> SPHINXET = mob("sphinxet", SphinxetEntity::new, 1.0F, 1.6F,
            () -> RpgMonster.createAttributes()
                    .add(Attributes.MAX_HEALTH, 90)
                    .add(Attributes.MOVEMENT_SPEED, 0.32)
                    .add(Attributes.ARMOR, 6)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.4)
                    .add(Attributes.FOLLOW_RANGE, 30)
                    .add(Attributes.STEP_HEIGHT, 1.0)
                    .build());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SPH_STEP = sound("sphinxet.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SPH_GROWL = sound("sphinxet.gronde");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SPH_SLASH = sound("sphinxet.griffe");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SPH_TEAR = sound("sphinxet.touche");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SPH_ROAR = sound("sphinxet.rugit");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SPH_WAVE = sound("sphinxet.onde");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SPH_SEAL = sound("sphinxet.sceau");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SPH_PILLAR = sound("sphinxet.colonne");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SPH_HURT = sound("sphinxet.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SPH_DEATH = sound("sphinxet.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SPH_AMBIENT = sound("sphinxet.ambiance");

    // ---------------------------------------------------------------------------------------------- Ushabti
    public static final DeferredHolder<EntityType<?>, EntityType<UshabtiEntity>> USHABTI = mob("ushabti", UshabtiEntity::new, 0.9F, 2.2F,
            () -> RpgMonster.createAttributes()
                    .add(Attributes.MAX_HEALTH, 110)
                    .add(Attributes.MOVEMENT_SPEED, 0.25)
                    .add(Attributes.ARMOR, 9)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.7)
                    .add(Attributes.FOLLOW_RANGE, 28)
                    .add(Attributes.STEP_HEIGHT, 1.0)
                    .build());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_USH_STEP = sound("ushabti.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_USH_CLINK = sound("ushabti.tinte");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_USH_SWING = sound("ushabti.houe");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_USH_CRACK = sound("ushabti.fend");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_USH_FURROW = sound("ushabti.sillon");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_USH_EARS = sound("ushabti.epis");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_USH_LEAP = sound("ushabti.saut");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_USH_SHATTER = sound("ushabti.eclats");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_USH_HURT = sound("ushabti.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_USH_DEATH = sound("ushabti.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_USH_AMBIENT = sound("ushabti.ambiance");

    // ---------------------------------------------------------------------------------------------- Uraeus
    public static final DeferredHolder<EntityType<?>, EntityType<UraeusEntity>> URAEUS = mob("uraeus", UraeusEntity::new, 1.1F, 2.0F,
            () -> RpgMonster.createAttributes()
                    .add(Attributes.MAX_HEALTH, 85)
                    .add(Attributes.MOVEMENT_SPEED, 0.28)
                    .add(Attributes.ARMOR, 5)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.4)
                    .add(Attributes.FOLLOW_RANGE, 32)
                    .add(Attributes.STEP_HEIGHT, 1.0)
                    .build());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_URA_STEP = sound("uraeus.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_URA_HISS = sound("uraeus.siffle");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_URA_BITE = sound("uraeus.morsure");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_URA_SPIT = sound("uraeus.crache");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_URA_FLARE = sound("uraeus.embrase");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_URA_HOOD = sound("uraeus.capuchon");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_URA_GAZE = sound("uraeus.regard");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_URA_HURT = sound("uraeus.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_URA_DEATH = sound("uraeus.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_URA_AMBIENT = sound("uraeus.ambiance");

    // ---------------------------------------------------------------------------------------------- Horakhet
    public static final DeferredHolder<EntityType<?>, EntityType<HorakhetEntity>> HORAKHET = mob("horakhet", HorakhetEntity::new, 1.2F, 1.0F,
            () -> RpgMonster.createAttributes()
                    .add(Attributes.MAX_HEALTH, 70)
                    .add(Attributes.MOVEMENT_SPEED, 0.3)
                    .add(Attributes.FLYING_SPEED, 0.42)
                    .add(Attributes.ARMOR, 3)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.15)
                    .add(Attributes.FOLLOW_RANGE, 34)
                    .build());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_HOR_FLAP = sound("horakhet.aile");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_HOR_CALL = sound("horakhet.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_HOR_DIVE = sound("horakhet.plonge");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_HOR_RAKE = sound("horakhet.serre");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_HOR_CHARGE = sound("horakhet.charge");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_HOR_RAY = sound("horakhet.rayon");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_HOR_BURN = sound("horakhet.brule");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_HOR_FEATHERS = sound("horakhet.plumes");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_HOR_PIN = sound("horakhet.touche");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_HOR_HURT = sound("horakhet.blesse");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_HOR_DEATH = sound("horakhet.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_HOR_AMBIENT = sound("horakhet.ambiance");

    private TombeauMobs() {
    }

    /** Charge la classe (et donc les enregistrements ci-dessus) avant l'inscription des registres. */
    public static void init() {
    }
}
