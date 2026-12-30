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
            PIERRE = 0x5A5F66, ROUGE = 0x9E221A;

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

    private CatacombesMobs() {
    }

    /** Charge la classe (et donc les enregistrements ci-dessus) avant l'inscription des registres. */
    public static void init() {
    }
}
