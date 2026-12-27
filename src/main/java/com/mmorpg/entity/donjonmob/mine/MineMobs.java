package com.mmorpg.entity.donjonmob.mine;

import com.mmorpg.entity.RpgMonster;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.neoforged.neoforge.registries.DeferredHolder;

import static com.mmorpg.entity.donjonmob.DungeonMobRegistry.mob;
import static com.mmorpg.entity.donjonmob.DungeonMobRegistry.sound;

/** Mobs exclusifs de la Mine d'Amethyste : Picassier, Cristalope, Drusier, Lanterneux, Chauvelame (faits un par un). */
public final class MineMobs {
    /** Couleurs de la mine : amethyste, amethyste pale, roche, quartz, flamme des lampes. */
    public static final int AME = 0x9150D6, PALE = 0xE8CBFF, ROCHE = 0x504547, QUARTZ = 0xD2C8EA, LAMPE = 0xD8A6FF;

    // ---------------------------------------------------------------------------------------------- Picassier
    public static final DeferredHolder<EntityType<?>, EntityType<PicassierEntity>> PICASSIER = mob("picassier", PicassierEntity::new, 1.3F, 1.95F,
            () -> RpgMonster.createAttributes()
                    .add(Attributes.MAX_HEALTH, 90)
                    .add(Attributes.MOVEMENT_SPEED, 0.22)
                    .add(Attributes.ARMOR, 8)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.8)
                    .add(Attributes.FOLLOW_RANGE, 24)
                    .add(Attributes.STEP_HEIGHT, 1.0)
                    .build());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PIC_STEP = sound("picassier.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PIC_RAISE = sound("picassier.leve");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PIC_HIT = sound("picassier.coup");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PIC_SPLIT = sound("picassier.fendage");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PIC_CRYSTALS = sound("picassier.cristaux");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PIC_CEILING = sound("picassier.voute");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PIC_ROCK = sound("picassier.rocher");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PIC_RUMBLE = sound("picassier.grondement");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PIC_HURT = sound("picassier.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PIC_DEATH = sound("picassier.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_PIC_AMBIENT = sound("picassier.ambiance");

    private MineMobs() {
    }

    /** Charge la classe (et donc les enregistrements ci-dessus) avant l'inscription des registres. */
    public static void init() {
    }
}
