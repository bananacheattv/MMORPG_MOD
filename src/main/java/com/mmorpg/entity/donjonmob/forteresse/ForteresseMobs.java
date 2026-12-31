package com.mmorpg.entity.donjonmob.forteresse;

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

/** Mobs exclusifs de la Forteresse Infernale : Diablotin, Geolier, Balistar, Cendrier, Taurebrase. */
public final class ForteresseMobs {
    public static final int FEU = 0xFF7A18, OR = 0xFFD250, ROUGE = 0xE03818, CENDRE = 0x8A7478, FER = 0x9090A0;

    private static final Map<String, DeferredHolder<SoundEvent, SoundEvent>> SOUNDS = new HashMap<>();

    public static final DeferredHolder<EntityType<?>, EntityType<DiablotinEntity>> DIABLOTIN = mob("diablotin", DiablotinEntity::new, 0.8F, 1.6F,
            () -> attributes(95, 0.36, 4, 0.1));
    public static final DeferredHolder<EntityType<?>, EntityType<GeolierEntity>> GEOLIER = mob("geolier", GeolierEntity::new, 1.6F, 3.0F,
            () -> attributes(260, 0.23, 13, 0.9));
    public static final DeferredHolder<EntityType<?>, EntityType<BalistarEntity>> BALISTAR = mob("balistar", BalistarEntity::new, 1.8F, 1.6F,
            () -> attributes(125, 0.22, 10, 0.7));
    public static final DeferredHolder<EntityType<?>, EntityType<CendrierEntity>> CENDRIER = mob("cendrier", CendrierEntity::new, 0.9F, 2.5F,
            () -> attributes(110, 0.25, 6, 0.3));
    public static final DeferredHolder<EntityType<?>, EntityType<TaurebraseEntity>> TAUREBRASE = mob("taurebrase", TaurebraseEntity::new, 2.0F, 2.3F,
            () -> attributes(320, 0.27, 12, 1.0));

    static {
        register("diablotin", "pas", "rire", "estoc", "boule", "eclat", "bond", "cri", "mort", "ambiance");
        register("geolier", "pas", "gronde", "boulet", "chaine", "accroche", "cage", "cri", "mort", "ambiance");
        register("balistar", "pas", "treuil", "tire", "impact", "ruade", "cri", "mort", "ambiance");
        register("cendrier", "pas", "incante", "souffle", "pluie", "eclat", "embrase", "cri", "mort", "ambiance");
        register("taurebrase", "pas", "souffle", "cornes", "charge", "pietine", "cri", "mort", "ambiance");
    }

    private ForteresseMobs() {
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
