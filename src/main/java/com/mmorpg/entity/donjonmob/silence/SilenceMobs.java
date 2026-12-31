package com.mmorpg.entity.donjonmob.silence;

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

/** Mobs exclusifs de la Cite du Silence : Ecouteur, Chuchoteur, Ameporteur, Tisselaine, Taciturne. */
public final class SilenceMobs {
    public static final int AME = 0x3CD8D8, BLANC = 0xE8FFFF, SCULK = 0x105662, ARDOISE = 0x4B5361, LAINE = 0xADA7B0, VOILE = 0x669CA4, BRONZE = 0x749472;

    private static final Map<String, DeferredHolder<SoundEvent, SoundEvent>> SOUNDS = new HashMap<>();

    public static final DeferredHolder<EntityType<?>, EntityType<EcouteurEntity>> ECOUTEUR = mob("ecouteur", EcouteurEntity::new, 1.5F, 2.6F,
            () -> attributes(760, 0.23, 16, 0.9));
    public static final DeferredHolder<EntityType<?>, EntityType<ChuchoteurEntity>> CHUCHOTEUR = mob("chuchoteur", ChuchoteurEntity::new, 0.8F, 2.2F,
            () -> attributes(360, 0.26, 4, 0.2));
    public static final DeferredHolder<EntityType<?>, EntityType<AmeporteurEntity>> AMEPORTEUR = mob("ameporteur", AmeporteurEntity::new, 0.9F, 2.3F,
            () -> attributes(440, 0.23, 8, 0.4));
    public static final DeferredHolder<EntityType<?>, EntityType<TisselaineEntity>> TISSELAINE = mob("tisselaine", TisselaineEntity::new, 1.8F, 1.2F,
            () -> attributes(480, 0.31, 6, 0.4));
    public static final DeferredHolder<EntityType<?>, EntityType<TaciturneEntity>> TACITURNE = mob("taciturne", TaciturneEntity::new, 1.0F, 2.8F,
            () -> attributes(640, 0.25, 20, 0.8));

    static {
        register("ecouteur", "pas", "voix", "frappe", "echo", "secousse", "eclat", "cri", "mort", "ambiance");
        register("chuchoteur", "pas", "voix", "murmures", "plainte", "suaire", "eclat", "cri", "mort", "ambiance");
        register("ameporteur", "pas", "voix", "balancier", "ames", "veillee", "eclat", "cri", "mort", "ambiance");
        register("tisselaine", "pas", "voix", "morsure", "pelotes", "toile", "eclat", "cri", "mort", "ambiance");
        register("taciturne", "pas", "voix", "taille", "estoc", "baillon", "eclat", "cri", "mort", "ambiance");
    }

    private SilenceMobs() {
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
