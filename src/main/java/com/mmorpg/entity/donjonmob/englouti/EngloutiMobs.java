package com.mmorpg.entity.donjonmob.englouti;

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

/** Mobs exclusifs du Temple Englouti : Murenoir, Tritonide, Medusel, Nautilame, Abyssin. */
public final class EngloutiMobs {
    public static final int ECUME = 0x80FCF0, CYAN = 0x10A0B4, VIOLET = 0x6C4CC0, NACRE = 0xE6D2D6, CORAIL = 0xC03A34, ENCRE = 0x2E1C62;

    private static final Map<String, DeferredHolder<SoundEvent, SoundEvent>> SOUNDS = new HashMap<>();

    public static final DeferredHolder<EntityType<?>, EntityType<MurenoirEntity>> MURENOIR = mob("murenoir", MurenoirEntity::new, 1.1F, 1.0F,
            () -> attributes(150, 0.34, 6, 0.3));
    public static final DeferredHolder<EntityType<?>, EntityType<TritonideEntity>> TRITONIDE = mob("tritonide", TritonideEntity::new, 0.9F, 2.3F,
            () -> attributes(170, 0.27, 9, 0.4));
    public static final DeferredHolder<EntityType<?>, EntityType<MeduselEntity>> MEDUSEL = mob("medusel", MeduselEntity::new, 1.1F, 2.0F,
            () -> attributes(125, 0.25, 4, 0.2));
    public static final DeferredHolder<EntityType<?>, EntityType<NautilameEntity>> NAUTILAME = mob("nautilame", NautilameEntity::new, 1.4F, 1.9F,
            () -> attributes(240, 0.25, 15, 0.7));
    public static final DeferredHolder<EntityType<?>, EntityType<AbyssinEntity>> ABYSSIN = mob("abyssin", AbyssinEntity::new, 2.2F, 2.6F,
            () -> attributes(400, 0.22, 12, 1.0));

    static {
        register("murenoir", "pas", "siffle", "morsure", "ruee", "decharge", "cri", "mort", "ambiance");
        register("tritonide", "pas", "gronde", "estoc", "harpon", "maree", "eclat", "cri", "mort", "ambiance");
        register("medusel", "pas", "chant", "fouet", "bulles", "eclat", "foudre", "cri", "mort", "ambiance");
        register("nautilame", "pas", "claque", "lames", "roulade", "encre", "cri", "mort", "ambiance");
        register("abyssin", "pas", "gronde", "gueule", "leurre", "aspire", "recrache", "cri", "mort", "ambiance");
    }

    private EngloutiMobs() {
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
