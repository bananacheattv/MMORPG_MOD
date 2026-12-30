package com.mmorpg.entity.donjonmob.jardins;

import com.mmorpg.entity.RpgMonster;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.neoforged.neoforge.registries.DeferredHolder;

import static com.mmorpg.entity.donjonmob.DungeonMobRegistry.mob;
import static com.mmorpg.entity.donjonmob.DungeonMobRegistry.sound;

/** Mobs exclusifs des Jardins Suspendus : Topiaire, Ronceline, Libellame, Mantaflore, Fontainier. */
public final class JardinsMobs {
    /** Couleurs des jardins : feuille (vive, sombre), rose, azalee, ambre, terre cuite, eau, terre. */
    public static final int FEUILLE = 0x8FD86A, FEUILLE_SOMBRE = 0x2F5E27, ROSE = 0xCF3448, AZALEE = 0xEB98C0, AMBRE = 0xFFC04A,
            TERRE_CUITE = 0xA75A29, EAU = 0x3FC0B8, TERRE = 0x4E3824;

    // ---------------------------------------------------------------------------------------------- Topiaire
    public static final DeferredHolder<EntityType<?>, EntityType<TopiaireEntity>> TOPIAIRE = mob("topiaire", TopiaireEntity::new, 1.4F, 2.5F,
            () -> RpgMonster.createAttributes()
                    .add(Attributes.MAX_HEALTH, 170)
                    .add(Attributes.MOVEMENT_SPEED, 0.24)
                    .add(Attributes.ARMOR, 6)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.8)
                    .add(Attributes.FOLLOW_RANGE, 28)
                    .add(Attributes.STEP_HEIGHT, 1.0)
                    .build());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_TOP_STEP = sound("topiaire.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_TOP_RUSTLE = sound("topiaire.bruisse");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_TOP_OPEN = sound("topiaire.ouvre");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_TOP_SNIP = sound("topiaire.cisaille");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_TOP_CUT = sound("topiaire.touche");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_TOP_SLAM = sound("topiaire.frappe");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_TOP_BURST = sound("topiaire.jaillit");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_TOP_SPIN = sound("topiaire.tonte");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_TOP_LEAVES = sound("topiaire.feuilles");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_TOP_HURT = sound("topiaire.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_TOP_DEATH = sound("topiaire.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_TOP_AMBIENT = sound("topiaire.ambiance");

    // ---------------------------------------------------------------------------------------------- Ronceline
    public static final DeferredHolder<EntityType<?>, EntityType<RoncelineEntity>> RONCELINE = mob("ronceline", RoncelineEntity::new, 0.8F, 2.0F,
            () -> RpgMonster.createAttributes()
                    .add(Attributes.MAX_HEALTH, 85)
                    .add(Attributes.MOVEMENT_SPEED, 0.31)
                    .add(Attributes.ARMOR, 3)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.3)
                    .add(Attributes.FOLLOW_RANGE, 30)
                    .build());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RON_STEP = sound("ronceline.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RON_BREATH = sound("ronceline.souffle");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RON_WHIP = sound("ronceline.fouet");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RON_LASH = sound("ronceline.touche");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RON_THROW = sound("ronceline.lance");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RON_THORN = sound("ronceline.epine");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RON_CALL = sound("ronceline.entrave");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RON_BURST = sound("ronceline.jaillit");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RON_TIGHTEN = sound("ronceline.serre");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RON_HURT = sound("ronceline.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RON_DEATH = sound("ronceline.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_RON_AMBIENT = sound("ronceline.ambiance");

    // ---------------------------------------------------------------------------------------------- Libellame
    public static final DeferredHolder<EntityType<?>, EntityType<LibellameEntity>> LIBELLAME = mob("libellame", LibellameEntity::new, 1.3F, 0.8F,
            () -> RpgMonster.createAttributes()
                    .add(Attributes.MAX_HEALTH, 70)
                    .add(Attributes.MOVEMENT_SPEED, 0.32)
                    .add(Attributes.FLYING_SPEED, 0.5)
                    .add(Attributes.ARMOR, 3)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.1)
                    .add(Attributes.FOLLOW_RANGE, 32)
                    .build());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_LIB_BUZZ = sound("libellame.bourdon");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_LIB_CHITTER = sound("libellame.crisse");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_LIB_DART = sound("libellame.fonce");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_LIB_SLICE = sound("libellame.tranche");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_LIB_VIBRATE = sound("libellame.vibre");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_LIB_BLADES = sound("libellame.lames");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_LIB_HIT = sound("libellame.touche");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_LIB_DIVE = sound("libellame.pique");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_LIB_IMPACT = sound("libellame.impact");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_LIB_HURT = sound("libellame.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_LIB_DEATH = sound("libellame.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_LIB_AMBIENT = sound("libellame.ambiance");

    // ---------------------------------------------------------------------------------------------- Mantaflore
    public static final DeferredHolder<EntityType<?>, EntityType<MantafloreEntity>> MANTAFLORE = mob("mantaflore", MantafloreEntity::new, 1.3F, 2.1F,
            () -> RpgMonster.createAttributes()
                    .add(Attributes.MAX_HEALTH, 95)
                    .add(Attributes.MOVEMENT_SPEED, 0.3)
                    .add(Attributes.ARMOR, 4)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.3)
                    .add(Attributes.FOLLOW_RANGE, 28)
                    .build());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MAN_STEP = sound("mantaflore.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MAN_CLICK = sound("mantaflore.cliquette");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MAN_UNFOLD = sound("mantaflore.deplie");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MAN_SLASH = sound("mantaflore.faux");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MAN_CUT = sound("mantaflore.touche");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MAN_BLOOM = sound("mantaflore.eclot");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MAN_PETAL = sound("mantaflore.petale");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MAN_POUNCE = sound("mantaflore.bond");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MAN_SNAP = sound("mantaflore.saisit");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MAN_HURT = sound("mantaflore.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MAN_DEATH = sound("mantaflore.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_MAN_AMBIENT = sound("mantaflore.ambiance");

    // ---------------------------------------------------------------------------------------------- Fontainier
    public static final DeferredHolder<EntityType<?>, EntityType<FontainierEntity>> FONTAINIER = mob("fontainier", FontainierEntity::new, 1.5F, 2.7F,
            () -> RpgMonster.createAttributes()
                    .add(Attributes.MAX_HEALTH, 180)
                    .add(Attributes.MOVEMENT_SPEED, 0.22)
                    .add(Attributes.ARMOR, 9)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.9)
                    .add(Attributes.FOLLOW_RANGE, 28)
                    .build());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FON_STEP = sound("fontainier.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FON_TRICKLE = sound("fontainier.ruisselle");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FON_RUMBLE = sound("fontainier.gronde");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FON_JET = sound("fontainier.jet");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FON_SPLASH = sound("fontainier.eclabousse");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FON_FISTS = sound("fontainier.poings");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FON_GEYSER = sound("fontainier.geyser");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FON_WAVE = sound("fontainier.raz");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FON_HURT = sound("fontainier.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FON_DEATH = sound("fontainier.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_FON_AMBIENT = sound("fontainier.ambiance");

    private JardinsMobs() {
    }

    /** Charge la classe (et donc les enregistrements ci-dessus) avant l'inscription des registres. */
    public static void init() {
    }
}
