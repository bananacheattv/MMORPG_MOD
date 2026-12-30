package com.mmorpg.entity.donjonmob.catacombes;

import com.mmorpg.entity.RpgMonster;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.neoforged.neoforge.registries.DeferredHolder;

import static com.mmorpg.entity.donjonmob.DungeonMobRegistry.mob;
import static com.mmorpg.entity.donjonmob.DungeonMobRegistry.sound;

/** Mobs exclusifs des Catacombes : Chantre, Gargouillard, Flagellant, Ossecolosse, Encensier. */
public final class CatacombesMobs {
    /** Couleurs des catacombes : ame (bleu pale), os ivoire, etole violette, cierge, argent terni, pierre, rubrique. */
    public static final int AME = 0xA2BCE8, AME_VIVE = 0xDBE8FF, OS = 0xDDD2B0, ETOLE = 0x783C9A, CIERGE = 0xFFC850, ARGENT = 0xC3CBD0,
            PIERRE = 0x8F8C8B, ROUGE = 0x9E221A, EAU = 0x4A6A3A, LICHEN = 0x90A04A, PLOMB = 0x56A088,
            SANG = 0x8C1612, ROUILLE = 0x9E6638, BRAISE = 0xFF7A2A, FER = 0x5C6066;

    // ---------------------------------------------------------------------------------------------- Chantre
    public static final DeferredHolder<EntityType<?>, EntityType<ChantreEntity>> CHANTRE = mob("chantre", ChantreEntity::new, 0.8F, 1.9F,
            () -> RpgMonster.createAttributes()
                    .add(Attributes.MAX_HEALTH, 80)
                    .add(Attributes.MOVEMENT_SPEED, 0.25)
                    .add(Attributes.ARMOR, 3)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.3)
                    .add(Attributes.FOLLOW_RANGE, 30)
                    .add(Attributes.STEP_HEIGHT, 1.0)
                    .build());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHA_FLOAT = sound("chantre.flotte");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHA_CHANT = sound("chantre.chant");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHA_BREATH = sound("chantre.inspire");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHA_PSALM = sound("chantre.psaume");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHA_WAVE = sound("chantre.onde");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHA_PAGE = sound("chantre.page");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHA_NOTE = sound("chantre.neume");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHA_HIT = sound("chantre.touche");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHA_REQUIEM = sound("chantre.requiem");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHA_SCREAM = sound("chantre.hurle");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHA_HURT = sound("chantre.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHA_DEATH = sound("chantre.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHA_AMBIENT = sound("chantre.ambiance");

    // ---------------------------------------------------------------------------------------------- Gargouillard
    public static final DeferredHolder<EntityType<?>, EntityType<GargouillardEntity>> GARGOUILLARD = mob("gargouillard", GargouillardEntity::new, 1.1F, 1.4F,
            () -> RpgMonster.createAttributes()
                    .add(Attributes.MAX_HEALTH, 110)
                    .add(Attributes.MOVEMENT_SPEED, 0.3)
                    .add(Attributes.ARMOR, 9)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.6)
                    .add(Attributes.FOLLOW_RANGE, 28)
                    .add(Attributes.STEP_HEIGHT, 1.0)
                    .build());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GAR_STEP = sound("gargouillard.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GAR_GROWL = sound("gargouillard.gronde");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GAR_SLASH = sound("gargouillard.griffe");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GAR_REND = sound("gargouillard.touche");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GAR_WINGS = sound("gargouillard.ailes");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GAR_LEAP = sound("gargouillard.bond");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GAR_SLAM = sound("gargouillard.impact");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GAR_SPEW = sound("gargouillard.gargouille");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GAR_SPLASH = sound("gargouillard.flaque");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GAR_HURT = sound("gargouillard.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GAR_DEATH = sound("gargouillard.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_GAR_AMBIENT = sound("gargouillard.ambiance");

    // ---------------------------------------------------------------------------------------------- Flagellant
    public static final DeferredHolder<EntityType<?>, EntityType<FlagellantEntity>> FLAGELLANT = mob("flagellant", FlagellantEntity::new, 0.8F, 1.9F,
            () -> RpgMonster.createAttributes()
                    .add(Attributes.MAX_HEALTH, 95)
                    .add(Attributes.MOVEMENT_SPEED, 0.27)
                    .add(Attributes.ARMOR, 4)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.4)
                    .add(Attributes.FOLLOW_RANGE, 30)
                    .add(Attributes.STEP_HEIGHT, 1.0)
                    .build());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FLG_STEP = sound("flagellant.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FLG_PRAY = sound("flagellant.prie");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FLG_WHIP = sound("flagellant.fouet");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FLG_REND = sound("flagellant.touche");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FLG_CHAIN = sound("flagellant.chaine");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FLG_HOOK = sound("flagellant.harpon");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FLG_KNEEL = sound("flagellant.penitence");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FLG_BURST = sound("flagellant.jaillit");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FLG_HURT = sound("flagellant.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FLG_DEATH = sound("flagellant.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FLG_AMBIENT = sound("flagellant.ambiance");

    // ---------------------------------------------------------------------------------------------- Ossecolosse
    public static final DeferredHolder<EntityType<?>, EntityType<OssecolosseEntity>> OSSECOLOSSE = mob("ossecolosse", OssecolosseEntity::new, 1.5F, 2.3F,
            () -> RpgMonster.createAttributes()
                    .add(Attributes.MAX_HEALTH, 140)
                    .add(Attributes.MOVEMENT_SPEED, 0.24)
                    .add(Attributes.ARMOR, 6)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.8)
                    .add(Attributes.FOLLOW_RANGE, 28)
                    .add(Attributes.STEP_HEIGHT, 1.0)
                    .build());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_OSC_STEP = sound("ossecolosse.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_OSC_GROWL = sound("ossecolosse.gronde");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_OSC_ROAR = sound("ossecolosse.rugit");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_OSC_SLAM = sound("ossecolosse.frappe");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_OSC_WAVE = sound("ossecolosse.onde");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_OSC_RIP = sound("ossecolosse.arrache");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_OSC_THROW = sound("ossecolosse.lance");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_OSC_HIT = sound("ossecolosse.touche");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_OSC_CAGE = sound("ossecolosse.cage");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_OSC_HURT = sound("ossecolosse.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_OSC_DEATH = sound("ossecolosse.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_OSC_AMBIENT = sound("ossecolosse.ambiance");

    // ---------------------------------------------------------------------------------------------- Encensier
    public static final DeferredHolder<EntityType<?>, EntityType<EncensierEntity>> ENCENSIER = mob("encensier", EncensierEntity::new, 0.8F, 2.2F,
            () -> RpgMonster.createAttributes()
                    .add(Attributes.MAX_HEALTH, 85)
                    .add(Attributes.MOVEMENT_SPEED, 0.24)
                    .add(Attributes.ARMOR, 4)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.4)
                    .add(Attributes.FOLLOW_RANGE, 30)
                    .add(Attributes.STEP_HEIGHT, 1.0)
                    .build());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ENC_STEP = sound("encensier.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ENC_PRAY = sound("encensier.prie");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ENC_SWING = sound("encensier.balance");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ENC_HIT = sound("encensier.touche");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ENC_SMOKE = sound("encensier.fume");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ENC_BLESS = sound("encensier.benit");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ENC_HURT = sound("encensier.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ENC_DEATH = sound("encensier.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_ENC_AMBIENT = sound("encensier.ambiance");

    private CatacombesMobs() {
    }

    /** Charge la classe (et donc les enregistrements ci-dessus) avant l'inscription des registres. */
    public static void init() {
    }
}
