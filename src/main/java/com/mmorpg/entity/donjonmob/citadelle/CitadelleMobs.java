package com.mmorpg.entity.donjonmob.citadelle;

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

/** Mobs exclusifs de la Citadelle du Neant : Purpurgarde, Chorusier, Abymite, Oracline, Vidaraigne. */
public final class CitadelleMobs {
    public static final int LUEUR = 0xB45CFF, BLANC = 0xF2E4FF, PURPUR = 0xAA74AA, VOID = 0x5410A0, END = 0xE2E2AC, OR = 0xE8C450;

    private static final Map<String, DeferredHolder<SoundEvent, SoundEvent>> SOUNDS = new HashMap<>();

    public static final DeferredHolder<EntityType<?>, EntityType<PurpurgardeEntity>> PURPURGARDE = mob("purpurgarde", PurpurgardeEntity::new, 1.6F, 2.8F,
            () -> attributes(900, 0.23, 22, 0.9));
    public static final DeferredHolder<EntityType<?>, EntityType<ChorusierEntity>> CHORUSIER = mob("chorusier", ChorusierEntity::new, 1.0F, 2.6F,
            () -> attributes(460, 0.25, 6, 0.3));
    public static final DeferredHolder<EntityType<?>, EntityType<AbymiteEntity>> ABYMITE = mob("abymite", AbymiteEntity::new, 1.4F, 1.2F,
            () -> attributes(340, 0.3, 4, 0.2));
    public static final DeferredHolder<EntityType<?>, EntityType<OraclineEntity>> ORACLINE = mob("oracline", OraclineEntity::new, 0.9F, 2.6F,
            () -> attributes(420, 0.23, 8, 0.4));
    public static final DeferredHolder<EntityType<?>, EntityType<VidaraigneEntity>> VIDARAIGNE = mob("vidaraigne", VidaraigneEntity::new, 1.8F, 1.2F,
            () -> attributes(520, 0.32, 10, 0.4));

    static {
        register("purpurgarde", "pas", "voix", "poing", "piliers", "rempart", "eclat", "cri", "mort", "ambiance");
        register("chorusier", "pas", "voix", "fruits", "racines", "floraison", "eclat", "cri", "mort", "ambiance");
        register("abymite", "pas", "voix", "dard", "essaim", "abime", "eclat", "cri", "mort", "ambiance");
        register("oracline", "pas", "voix", "orbes", "presage", "regard", "eclat", "cri", "mort", "ambiance");
        register("vidaraigne", "pas", "voix", "morsure", "fil", "faille", "eclat", "cri", "mort", "ambiance");
    }

    private CitadelleMobs() {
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
