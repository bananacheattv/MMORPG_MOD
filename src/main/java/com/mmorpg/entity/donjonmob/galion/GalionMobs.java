package com.mmorpg.entity.donjonmob.galion;

import com.mmorpg.entity.RpgMonster;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.neoforged.neoforge.registries.DeferredHolder;

import static com.mmorpg.entity.donjonmob.DungeonMobRegistry.mob;
import static com.mmorpg.entity.donjonmob.DungeonMobRegistry.sound;

/** Mobs exclusifs du Galion des Brumes : Noyeur. */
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

    private GalionMobs() {
    }

    /** Charge la classe (et donc les enregistrements ci-dessus) avant l'inscription des registres. */
    public static void init() {
    }
}
