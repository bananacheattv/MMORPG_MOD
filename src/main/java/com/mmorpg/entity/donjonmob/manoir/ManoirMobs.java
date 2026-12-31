package com.mmorpg.entity.donjonmob.manoir;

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

/** Mobs exclusifs du Manoir des Soupirs : Valseurs, Lustrelle, Majordome, Cadrevif, Heaumevide. */
public final class ManoirMobs {
    public static final int SPECTRE = 0x8FF0D8, PALE = 0xE6FFF6, PRUNE = 0x8A4EA4, OR = 0xE8CC5C, CRISTAL = 0xD6F2FF, ACIER = 0x98A2B0;

    private static final Map<String, DeferredHolder<SoundEvent, SoundEvent>> SOUNDS = new HashMap<>();

    public static final DeferredHolder<EntityType<?>, EntityType<ValseurEntity>> VALSEUR = mob("valseur", ValseurEntity::new, 1.2F, 2.2F,
            () -> attributes(105, 0.31, 6, 0.4));
    public static final DeferredHolder<EntityType<?>, EntityType<LustrelleEntity>> LUSTRELLE = mob("lustrelle", LustrelleEntity::new, 1.2F, 1.8F,
            () -> attributes(90, 0.28, 5, 0.3));
    public static final DeferredHolder<EntityType<?>, EntityType<MajordomeEntity>> MAJORDOME = mob("majordome", MajordomeEntity::new, 0.8F, 2.6F,
            () -> attributes(100, 0.27, 5, 0.3));
    public static final DeferredHolder<EntityType<?>, EntityType<CadrevifEntity>> CADREVIF = mob("cadrevif", CadrevifEntity::new, 1.3F, 2.3F,
            () -> attributes(120, 0.23, 9, 0.6));
    public static final DeferredHolder<EntityType<?>, EntityType<HeaumevideEntity>> HEAUMEVIDE = mob("heaumevide", HeaumevideEntity::new, 1.1F, 2.8F,
            () -> attributes(170, 0.24, 13, 0.9));

    static {
        register("valseur", "pas", "soupir", "tourne", "salut", "ronde", "elan", "touche", "cri", "mort", "ambiance");
        register("lustrelle", "vol", "rire", "secoue", "volee", "eclat", "monte", "fracas", "lueur", "cri", "mort", "ambiance");
        register("majordome", "pas", "hum", "arme", "lance", "fracas", "cloche", "revers", "cri", "mort", "ambiance");
        register("cadrevif", "pas", "craque", "ouvre", "regard", "plonge", "mains", "crache", "splatch", "cri", "mort", "ambiance");
        register("heaumevide", "pas", "echo", "leve", "taille", "plante", "lames", "jette", "morsure", "cri", "mort", "ambiance");
    }

    private ManoirMobs() {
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
