package com.mmorpg.entity.donjonmob.grotte;

import com.mmorpg.entity.RpgMonster;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.neoforged.neoforge.registries.DeferredHolder;

import static com.mmorpg.entity.donjonmob.DungeonMobRegistry.mob;
import static com.mmorpg.entity.donjonmob.DungeonMobRegistry.sound;

/** Mobs exclusifs de la Grotte Mycelienne : Sporgeon, Truffard, Sporelin, Filandre, Morillon. */
public final class GrotteMobs {
    /** Couleurs de la grotte : lueur des spores (vive, sombre), lamelles, chapeau, chair, terre, mycelium. */
    public static final int SPORE = 0xA2E44E, SPORE_SOMBRE = 0x3F8A1E, LAMELLE = 0xA85FD0, CHAPEAU = 0x2A7C80, CHAIR = 0xA8987E, TERRE = 0x402E1F,
            MYCELIUM = 0xD4CEDE;

    // ---------------------------------------------------------------------------------------------- Sporgeon
    public static final DeferredHolder<EntityType<?>, EntityType<SporgeonEntity>> SPORGEON = mob("sporgeon", SporgeonEntity::new, 1.5F, 2.2F,
            () -> RpgMonster.createAttributes()
                    .add(Attributes.MAX_HEALTH, 150)
                    .add(Attributes.MOVEMENT_SPEED, 0.24)
                    .add(Attributes.ARMOR, 6)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.8)
                    .add(Attributes.FOLLOW_RANGE, 28)
                    .add(Attributes.STEP_HEIGHT, 1.0)
                    .build());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SPG_STEP = sound("sporgeon.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SPG_GRUNT = sound("sporgeon.grogne");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SPG_RAISE = sound("sporgeon.leve");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SPG_SLAM = sound("sporgeon.martele");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SPG_SPROUT = sound("sporgeon.jaillit");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SPG_CHARGE = sound("sporgeon.ruee");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SPG_GALLOP = sound("sporgeon.galop");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SPG_RAM = sound("sporgeon.choc");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SPG_DRUM = sound("sporgeon.tambour");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SPG_ROAR = sound("sporgeon.rugit");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SPG_SPORES = sound("sporgeon.spores");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SPG_HURT = sound("sporgeon.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SPG_DEATH = sound("sporgeon.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SPG_AMBIENT = sound("sporgeon.ambiance");

    // ---------------------------------------------------------------------------------------------- Truffard
    public static final DeferredHolder<EntityType<?>, EntityType<TruffardEntity>> TRUFFARD = mob("truffard", TruffardEntity::new, 1.3F, 1.15F,
            () -> RpgMonster.createAttributes()
                    .add(Attributes.MAX_HEALTH, 90)
                    .add(Attributes.MOVEMENT_SPEED, 0.3)
                    .add(Attributes.ARMOR, 4)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.5)
                    .add(Attributes.FOLLOW_RANGE, 28)
                    .add(Attributes.STEP_HEIGHT, 1.0)
                    .build());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_TRU_STEP = sound("truffard.pas");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_TRU_GRUNT = sound("truffard.grogne");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_TRU_SNIFF = sound("truffard.renifle");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_TRU_GORE = sound("truffard.boutoir");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_TRU_HIT = sound("truffard.touche");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_TRU_DIG = sound("truffard.fouille");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_TRU_THROW = sound("truffard.lance");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_TRU_BURST = sound("truffard.creve");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_TRU_BRISTLE = sound("truffard.herisse");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_TRU_QUILLS = sound("truffard.soies");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_TRU_HURT = sound("truffard.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_TRU_DEATH = sound("truffard.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_TRU_AMBIENT = sound("truffard.ambiance");

    // ---------------------------------------------------------------------------------------------- Sporelin
    public static final DeferredHolder<EntityType<?>, EntityType<SporelinEntity>> SPORELIN = mob("sporelin", SporelinEntity::new, 1.0F, 1.5F,
            () -> RpgMonster.createAttributes()
                    .add(Attributes.MAX_HEALTH, 60)
                    .add(Attributes.MOVEMENT_SPEED, 0.25)
                    .add(Attributes.FLYING_SPEED, 0.25)
                    .add(Attributes.ARMOR, 2)
                    .add(Attributes.KNOCKBACK_RESISTANCE, 0.3)
                    .add(Attributes.FOLLOW_RANGE, 26)
                    .build());
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SPL_FLOAT = sound("sporelin.flotte");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SPL_WHEEZE = sound("sporelin.siffle");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SPL_INFLATE = sound("sporelin.gonfle");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SPL_PUFF = sound("sporelin.bouffee");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SPL_SPIT = sound("sporelin.crache");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SPL_SPROUT = sound("sporelin.germe");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SPL_BURST = sound("sporelin.eclate");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SPL_DROP = sound("sporelin.chute");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SPL_SLAM = sound("sporelin.impact");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SPL_HURT = sound("sporelin.cri");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SPL_DEATH = sound("sporelin.mort");
    public static final DeferredHolder<SoundEvent, SoundEvent> SND_SPL_AMBIENT = sound("sporelin.ambiance");

    private GrotteMobs() {
    }

    /** Charge la classe (et donc les enregistrements ci-dessus) avant l'inscription des registres. */
    public static void init() {
    }
}
