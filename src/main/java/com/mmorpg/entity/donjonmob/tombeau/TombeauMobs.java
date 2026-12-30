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

    private TombeauMobs() {
    }

    /** Charge la classe (et donc les enregistrements ci-dessus) avant l'inscription des registres. */
    public static void init() {
    }
}
