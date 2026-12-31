package com.mmorpg.entity.donjonmob.colisee;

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

/** Mobs exclusifs du Colisee des Champions : Retiaire, Myrmillon, Fauvarene, Sagittaure, Aquilin. */
public final class ColiseeMobs {
    public static final int SABLE = 0xE8C070, OR = 0xF8C868, BRONZE = 0xD29438, POURPRE = 0xC83040, MARBRE = 0xF0EAD8;

    private static final Map<String, DeferredHolder<SoundEvent, SoundEvent>> SOUNDS = new HashMap<>();

    public static final DeferredHolder<EntityType<?>, EntityType<RetiaireEntity>> RETIAIRE = mob("retiaire", RetiaireEntity::new, 0.8F, 2.3F,
            () -> attributes(190, 0.29, 6, 0.3));
    public static final DeferredHolder<EntityType<?>, EntityType<MyrmillonEntity>> MYRMILLON = mob("myrmillon", MyrmillonEntity::new, 1.3F, 2.6F,
            () -> attributes(450, 0.22, 18, 1.0));
    public static final DeferredHolder<EntityType<?>, EntityType<FauvareneEntity>> FAUVARENE = mob("fauvarene", FauvareneEntity::new, 1.5F, 1.7F,
            () -> attributes(260, 0.33, 6, 0.5));
    public static final DeferredHolder<EntityType<?>, EntityType<SagittaureEntity>> SAGITTAURE = mob("sagittaure", SagittaureEntity::new, 1.6F, 2.9F,
            () -> attributes(240, 0.30, 7, 0.5));
    public static final DeferredHolder<EntityType<?>, EntityType<AquilinEntity>> AQUILIN = mob("aquilin", AquilinEntity::new, 1.4F, 1.2F,
            () -> attributes(160, 0.25, 4, 0.2));

    static {
        register("retiaire", "pas", "voix", "estoc", "filet", "moulinet", "eclat", "cri", "mort", "ambiance");
        register("myrmillon", "pas", "voix", "taille", "ruee", "fracas", "eclat", "cri", "mort", "ambiance");
        register("fauvarene", "pas", "voix", "griffes", "bond", "rugissement", "eclat", "cri", "mort", "ambiance");
        register("sagittaure", "pas", "voix", "fleche", "pluie", "ruade", "eclat", "cri", "mort", "ambiance");
        register("aquilin", "pas", "voix", "serres", "plumes", "tempete", "eclat", "cri", "mort", "ambiance");
    }

    private ColiseeMobs() {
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
