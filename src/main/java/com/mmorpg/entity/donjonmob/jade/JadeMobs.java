package com.mmorpg.entity.donjonmob.jade;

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

/** Mobs exclusifs du Temple de Jade : Lionjade, Vulpenne, Carpelong, Jademoine, Lampion. */
public final class JadeMobs {
    public static final int JADE = 0x56D898, PALE = 0xD8FFE8, OR = 0xF8D450, ROUGE = 0xD8381E, FEU = 0x60E8D0, EAU = 0x58C0F0, BRAISE = 0xFF9830;

    private static final Map<String, DeferredHolder<SoundEvent, SoundEvent>> SOUNDS = new HashMap<>();

    public static final DeferredHolder<EntityType<?>, EntityType<LionjadeEntity>> LIONJADE = mob("lionjade", LionjadeEntity::new, 1.4F, 1.9F,
            () -> attributes(180, 0.24, 12, 0.9));
    public static final DeferredHolder<EntityType<?>, EntityType<VulpenneEntity>> VULPENNE = mob("vulpenne", VulpenneEntity::new, 0.9F, 1.3F,
            () -> attributes(90, 0.34, 5, 0.3));
    public static final DeferredHolder<EntityType<?>, EntityType<CarpelongEntity>> CARPELONG = mob("carpelong", CarpelongEntity::new, 1.1F, 1.7F,
            () -> attributes(100, 0.28, 6, 0.4));
    public static final DeferredHolder<EntityType<?>, EntityType<JademoineEntity>> JADEMOINE = mob("jademoine", JademoineEntity::new, 0.8F, 2.3F,
            () -> attributes(115, 0.26, 8, 0.5));
    public static final DeferredHolder<EntityType<?>, EntityType<LampionEntity>> LAMPION = mob("lampion", LampionEntity::new, 1.0F, 2.1F,
            () -> attributes(80, 0.27, 4, 0.2));

    static {
        register("lionjade", "pas", "gronde", "morsure", "rugit", "bond", "choc", "cri", "mort", "ambiance");
        register("vulpenne", "pas", "glapit", "griffes", "feux", "brule", "mirage", "cri", "mort", "ambiance");
        register("carpelong", "pas", "bulle", "jet", "eclabousse", "queue", "torrent", "geyser", "cri", "mort", "ambiance");
        register("jademoine", "pas", "mantra", "paume", "chapelet", "perle", "gong", "sceau", "cri", "mort", "ambiance");
        register("lampion", "pas", "rire", "flamme", "brule", "pluie", "gonfle", "eclat", "cri", "mort", "ambiance");
    }

    private JadeMobs() {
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
