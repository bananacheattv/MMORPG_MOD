package com.mmorpg.entity.donjonmob.crypte;

import com.mmorpg.entity.RpgMonster;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.neoforged.neoforge.registries.DeferredHolder;

import static com.mmorpg.entity.donjonmob.DungeonMobRegistry.mob;
import static com.mmorpg.entity.donjonmob.DungeonMobRegistry.sound;

/** Mobs exclusifs de la Crypte Gobeline : Mousserain (puis Ratelier, Chandeleur, Malletier, Fossoyeur, faits un par un). */
public final class CrypteMobs {
    /** Couleurs de la crypte : mousse, spores (vif, pale), pierre, toile rouge des gobelins, cire des bougies. */
    public static final int MOUSSE = 0x57882E, SPORE = 0x9BE36A, PALE = 0xC8FF9A, PIERRE = 0x62645B, ROUGE = 0xA33A2A, CIRE = 0xE2D9AD;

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

    private CrypteMobs() {
    }

    /** Charge la classe (et donc les enregistrements ci-dessus) avant l'inscription des registres. */
    public static void init() {
    }
}
