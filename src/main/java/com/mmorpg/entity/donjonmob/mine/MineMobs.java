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

    // ---------------------------------------------------------------------------------------------- Cristalope
    public static final DeferredHolder<EntityType<?>, EntityType<CristalopeEntity>> CRISTALOPE = mob("cristalope", CristalopeEntity::new, 1.2F, 0.8F,
            () -> RpgMonster.createAttributes()
                    .add(Attributes.MAX_HEALTH, 70)
                    .add(Attributes.MOVEMENT_SPEED, 0.3)
                    .add(Attributes.ARMOR, 10)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.6)
                    .add(Attributes.FOLLOW_RANGE, 24)
                    .add(Attributes.STEP_HEIGHT, 1.0)
                    .build());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CRI_STEP = sound("cristalope.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CRI_BITE = sound("cristalope.morsure");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CRI_CURL = sound("cristalope.enroule");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CRI_ROLL = sound("cristalope.roule");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CRI_CRASH = sound("cristalope.choc");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CRI_BRISTLE = sound("cristalope.herisse");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CRI_BURST = sound("cristalope.eclats");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CRI_HURT = sound("cristalope.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CRI_DEATH = sound("cristalope.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CRI_AMBIENT = sound("cristalope.ambiance");

    // ---------------------------------------------------------------------------------------------- Drusier
    public static final DeferredHolder<EntityType<?>, EntityType<DrusierEntity>> DRUSIER = mob("drusier", DrusierEntity::new, 1.3F, 0.85F,
            () -> RpgMonster.createAttributes()
                    .add(Attributes.MAX_HEALTH, 60)
                    .add(Attributes.MOVEMENT_SPEED, 0.28)
                    .add(Attributes.ARMOR, 4)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.3)
                    .add(Attributes.FOLLOW_RANGE, 26)
                    .add(Attributes.STEP_HEIGHT, 1.0)
                    .build());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_DRU_STEP = sound("drusier.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_DRU_BITE = sound("drusier.morsure");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_DRU_OPEN = sound("drusier.ouvre");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_DRU_SHOT = sound("drusier.tir");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_DRU_IMPACT = sound("drusier.impact");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_DRU_SPIT = sound("drusier.crache");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_DRU_WEB = sound("drusier.toile");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_DRU_LEAP = sound("drusier.bond");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_DRU_HURT = sound("drusier.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_DRU_DEATH = sound("drusier.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_DRU_AMBIENT = sound("drusier.ambiance");

    // ---------------------------------------------------------------------------------------------- Lanterneux
    public static final DeferredHolder<EntityType<?>, EntityType<LanterneuxEntity>> LANTERNEUX = mob("lanterneux", LanterneuxEntity::new, 1.0F, 2.0F,
            () -> RpgMonster.createAttributes()
                    .add(Attributes.MAX_HEALTH, 50)
                    .add(Attributes.MOVEMENT_SPEED, 0.25)
                    .add(Attributes.FLYING_SPEED, 0.25)
                    .add(Attributes.ARMOR, 2)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.2)
                    .add(Attributes.FOLLOW_RANGE, 26)
                    .build());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_LAN_CREAK = sound("lanterneux.flotte");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_LAN_CHARGE = sound("lanterneux.charge");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_LAN_FLASH = sound("lanterneux.eclair");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_LAN_WISPS = sound("lanterneux.follets");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_LAN_WISP = sound("lanterneux.follet");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_LAN_BREATH = sound("lanterneux.souffle");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_LAN_WHISPER = sound("lanterneux.murmure");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_LAN_HURT = sound("lanterneux.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_LAN_DEATH = sound("lanterneux.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_LAN_AMBIENT = sound("lanterneux.ambiance");

    // ---------------------------------------------------------------------------------------------- Chauvelame
    public static final DeferredHolder<EntityType<?>, EntityType<ChauvelameEntity>> CHAUVELAME = mob("chauvelame", ChauvelameEntity::new, 1.2F, 0.9F,
            () -> RpgMonster.createAttributes()
                    .add(Attributes.MAX_HEALTH, 40)
                    .add(Attributes.MOVEMENT_SPEED, 0.3)
                    .add(Attributes.FLYING_SPEED, 0.35)
                    .add(Attributes.ARMOR, 1)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.0)
                    .add(Attributes.FOLLOW_RANGE, 28)
                    .build());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHV_FLAP = sound("chauvelame.aile");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHV_SQUEAK = sound("chauvelame.piaille");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHV_DIVE = sound("chauvelame.pique");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHV_BITE = sound("chauvelame.morsure");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHV_INHALE = sound("chauvelame.inspire");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHV_RESONANCE = sound("chauvelame.resonance");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHV_BLADES = sound("chauvelame.lames");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHV_BLADE = sound("chauvelame.lame");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHV_HURT = sound("chauvelame.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHV_DEATH = sound("chauvelame.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_CHV_AMBIENT = sound("chauvelame.ambiance");

    private MineMobs() {
    }

    /** Charge la classe (et donc les enregistrements ci-dessus) avant l'inscription des registres. */
    public static void init() {
    }
}
