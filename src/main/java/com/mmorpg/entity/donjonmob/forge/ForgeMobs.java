package com.mmorpg.entity.donjonmob.forge;

import com.mmorpg.entity.RpgMonster;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.neoforged.neoforge.registries.DeferredHolder;

import static com.mmorpg.entity.donjonmob.DungeonMobRegistry.mob;
import static com.mmorpg.entity.donjonmob.DungeonMobRegistry.sound;

/** Mobs exclusifs de la Forge des Profondeurs : Enclumier, Soufflet, Rivetier, Fondeur, Runegarde. */
public final class ForgeMobs {
    public static final int BRAISE = 0xFF7A2A, BRAISE_VIVE = 0xFFE6B0, FER = 0x6B7078, BRONZE = 0xD29A44, SUIE = 0x2B2728,
            VAPEUR = 0xD8D2CC, RUNE = 0x7FD8FF;

    // ---------------------------------------------------------------------------------------------- Enclumier
    public static final DeferredHolder<EntityType<?>, EntityType<EnclumierEntity>> ENCLUMIER = mob("enclumier", EnclumierEntity::new, 1.4F, 2.4F,
            () -> RpgMonster.createAttributes()
                    .add(Attributes.MAX_HEALTH, 160)
                    .add(Attributes.MOVEMENT_SPEED, 0.23)
                    .add(Attributes.ARMOR, 12)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.9)
                    .add(Attributes.FOLLOW_RANGE, 28)
                    .add(Attributes.STEP_HEIGHT, 1.0)
                    .build());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ENCL_STEP = sound("enclumier.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ENCL_GROWL = sound("enclumier.gronde");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ENCL_RAISE = sound("enclumier.leve");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ENCL_SLAM = sound("enclumier.frappe");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ENCL_ANVIL = sound("enclumier.enclume");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ENCL_SPARKS = sound("enclumier.etincelles");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ENCL_CHARGE = sound("enclumier.charge");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ENCL_RAM = sound("enclumier.choc");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ENCL_HURT = sound("enclumier.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ENCL_DEATH = sound("enclumier.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ENCL_AMBIENT = sound("enclumier.ambiance");

    // ---------------------------------------------------------------------------------------------- Soufflet
    public static final DeferredHolder<EntityType<?>, EntityType<SouffletEntity>> SOUFFLET = mob("soufflet", SouffletEntity::new, 1.1F, 1.6F,
            () -> RpgMonster.createAttributes()
                    .add(Attributes.MAX_HEALTH, 95)
                    .add(Attributes.MOVEMENT_SPEED, 0.29)
                    .add(Attributes.ARMOR, 6)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.3)
                    .add(Attributes.FOLLOW_RANGE, 30)
                    .add(Attributes.STEP_HEIGHT, 1.0)
                    .build());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SOU_STEP = sound("soufflet.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SOU_WHEEZE = sound("soufflet.halete");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SOU_SWELL = sound("soufflet.gonfle");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SOU_FIRE = sound("soufflet.flamme");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SOU_GUST = sound("soufflet.rafale");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SOU_SPIT = sound("soufflet.crache");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SOU_EMBER = sound("soufflet.braise");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SOU_HURT = sound("soufflet.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SOU_DEATH = sound("soufflet.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SOU_AMBIENT = sound("soufflet.ambiance");

    // ---------------------------------------------------------------------------------------------- Rivetier
    public static final DeferredHolder<EntityType<?>, EntityType<RivetierEntity>> RIVETIER = mob("rivetier", RivetierEntity::new, 0.8F, 2.3F,
            () -> RpgMonster.createAttributes()
                    .add(Attributes.MAX_HEALTH, 85)
                    .add(Attributes.MOVEMENT_SPEED, 0.27)
                    .add(Attributes.ARMOR, 6)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.3)
                    .add(Attributes.FOLLOW_RANGE, 32)
                    .add(Attributes.STEP_HEIGHT, 1.0)
                    .build());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RIV_STEP = sound("rivetier.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RIV_CLICK = sound("rivetier.cliquete");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RIV_WIND = sound("rivetier.arme");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RIV_SHOT = sound("rivetier.tir");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RIV_HIT = sound("rivetier.touche");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RIV_PLANT = sound("rivetier.plante");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RIV_BURST = sound("rivetier.jaillit");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RIV_HURT = sound("rivetier.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RIV_DEATH = sound("rivetier.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RIV_AMBIENT = sound("rivetier.ambiance");

    // ---------------------------------------------------------------------------------------------- Fondeur
    public static final DeferredHolder<EntityType<?>, EntityType<FondeurEntity>> FONDEUR = mob("fondeur", FondeurEntity::new, 1.3F, 2.2F,
            () -> RpgMonster.createAttributes()
                    .add(Attributes.MAX_HEALTH, 130)
                    .add(Attributes.MOVEMENT_SPEED, 0.22)
                    .add(Attributes.ARMOR, 7)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.7)
                    .add(Attributes.FOLLOW_RANGE, 30)
                    .add(Attributes.STEP_HEIGHT, 1.0)
                    .build());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FON_STEP = sound("fondeur.glisse");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FON_BUBBLE = sound("fondeur.bouillonne");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FON_LADLE = sound("fondeur.louche");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FON_POUR = sound("fondeur.verse");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FON_SINK = sound("fondeur.enfonce");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FON_ERUPT = sound("fondeur.irruption");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FON_SIZZLE = sound("fondeur.brule");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FON_HURT = sound("fondeur.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FON_DEATH = sound("fondeur.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FON_AMBIENT = sound("fondeur.ambiance");

    // ---------------------------------------------------------------------------------------------- Runegarde
    public static final DeferredHolder<EntityType<?>, EntityType<RunegardeEntity>> RUNEGARDE = mob("runegarde", RunegardeEntity::new, 1.2F, 2.2F,
            () -> RpgMonster.createAttributes()
                    .add(Attributes.MAX_HEALTH, 150)
                    .add(Attributes.MOVEMENT_SPEED, 0.25)
                    .add(Attributes.ARMOR, 10)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.6)
                    .add(Attributes.FOLLOW_RANGE, 30)
                    .add(Attributes.STEP_HEIGHT, 1.0)
                    .build());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RUN_STEP = sound("runegarde.flotte");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RUN_MURMUR = sound("runegarde.murmure");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RUN_CLEAVE = sound("runegarde.taille");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RUN_DRAW = sound("runegarde.trace");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RUN_BURST = sound("runegarde.rune");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RUN_OATH = sound("runegarde.serment");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RUN_HURT = sound("runegarde.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RUN_DEATH = sound("runegarde.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RUN_AMBIENT = sound("runegarde.ambiance");

    private ForgeMobs() {
    }

    public static void init() {
    }
}
