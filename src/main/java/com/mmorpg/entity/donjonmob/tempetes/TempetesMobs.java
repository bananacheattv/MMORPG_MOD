package com.mmorpg.entity.donjonmob.tempetes;

import com.mmorpg.entity.RpgMonster;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.registries.DeferredHolder;

import java.util.HashMap;
import java.util.Map;

import static com.mmorpg.entity.donjonmob.DungeonMobRegistry.mob;
import static com.mmorpg.entity.donjonmob.DungeonMobRegistry.sound;

/** Mobs exclusifs du Temple des Tempetes : Foudrelin, Cumulon, Tonnerrolithe, Griffoudre, Tempestaire. */
public final class TempetesMobs {
    public static final int ECLAIR = 0x54C0FF, BLANC = 0xF2F4FC, OR = 0xEAC854, NUAGE = 0x8C9ABE, MARBRE = 0xDEE2EE, AZUR = 0x2884E8;

    private static final Map<String, DeferredHolder<SoundEvent, SoundEvent>> SOUNDS = new HashMap<>();

    public static final DeferredHolder<EntityType<?>, EntityType<FoudrelinEntity>> FOUDRELIN = mob("foudrelin", FoudrelinEntity::new, 0.7F, 1.6F,
            () -> attributes(260, 0.34, 4, 0.1));
    public static final DeferredHolder<EntityType<?>, EntityType<CumulonEntity>> CUMULON = mob("cumulon", CumulonEntity::new, 1.3F, 1.3F,
            () -> attributes(300, 0.25, 4, 0.3));
    public static final DeferredHolder<EntityType<?>, EntityType<TonnerrolitheEntity>> TONNERROLITHE = mob("tonnerrolithe", TonnerrolitheEntity::new, 1.6F, 2.8F,
            () -> attributes(700, 0.21, 18, 1.0));
    public static final DeferredHolder<EntityType<?>, EntityType<GriffoudreEntity>> GRIFFOUDRE = mob("griffoudre", GriffoudreEntity::new, 1.4F, 1.5F,
            () -> attributes(420, 0.27, 8, 0.4));
    public static final DeferredHolder<EntityType<?>, EntityType<TempestaireEntity>> TEMPESTAIRE = mob("tempestaire", TempestaireEntity::new, 0.9F, 2.7F,
            () -> attributes(380, 0.23, 8, 0.5));

    static {
        register("foudrelin", "pas", "voix", "griffes", "eclairs", "bond", "eclat", "cri", "mort", "ambiance");
        register("cumulon", "pas", "voix", "pluie", "foudre", "rafale", "eclat", "cri", "mort", "ambiance");
        register("tonnerrolithe", "pas", "voix", "poing", "paratonnerre", "decharge", "eclat", "cri", "mort", "ambiance");
        register("griffoudre", "pas", "voix", "plumes", "serres", "tornade", "eclat", "cri", "mort", "ambiance");
        register("tempestaire", "pas", "voix", "orbes", "colonnes", "tempete", "eclat", "cri", "mort", "ambiance");
    }

    private TempetesMobs() {
    }

    private static net.minecraft.world.entity.ai.attributes.AttributeSupplier attributes(double hp, double speed, double armor, double knockback) {
        return RpgMonster.createAttributes()
                .add(Attributes.MAX_HEALTH, hp)
                .add(Attributes.MOVEMENT_SPEED, speed)
                .add(Attributes.ARMOR, armor)
                .add(Attributes.KNOCKBACK_RESISTANCE, knockback)
                .add(Attributes.FOLLOW_RANGE, 30)
                .add(Attributes.STEP_HEIGHT, 1.0)
                .build();
    }

    private static void register(String key, String... names) {
        for (String n : names) SOUNDS.put(key + "." + n, sound(key + "." + n));
    }

    static SoundEvent snd(String id) {
        return SOUNDS.get(id).get();
    }

    static Vec3 ground(ServerLevel level, Vec3 at) {
        BlockPos b = BlockPos.containing(at.x, at.y + 0.5, at.z);
        for (int i = 0; i < 8; i++, b = b.below()) {
            if (!level.getBlockState(b).getCollisionShape(level, b).isEmpty()) return new Vec3(at.x, b.getY() + 1.0, at.z);
        }
        return at;
    }

    public static void init() {
    }
}
