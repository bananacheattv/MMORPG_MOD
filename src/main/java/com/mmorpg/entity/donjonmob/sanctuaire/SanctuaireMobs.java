package com.mmorpg.entity.donjonmob.sanctuaire;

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

/** Mobs exclusifs du Sanctuaire Glace : Givrelame, Aurorine, Vitrailline, Cryolithe, Glasonneur. */
public final class SanctuaireMobs {
    public static final int GIVRE = 0x9CDCEE, BLANC = 0xE4FBFF, AZUR = 0x3A80AA, AURORE = 0x40D8A0, ROSE = 0xE674C4, AMBRE = 0xF8C048;

    private static final Map<String, DeferredHolder<SoundEvent, SoundEvent>> SOUNDS = new HashMap<>();

    public static final DeferredHolder<EntityType<?>, EntityType<GivrelameEntity>> GIVRELAME = mob("givrelame", GivrelameEntity::new, 0.9F, 2.6F,
            () -> attributes(520, 0.25, 16, 0.6));
    public static final DeferredHolder<EntityType<?>, EntityType<AurorineEntity>> AURORINE = mob("aurorine", AurorineEntity::new, 1.0F, 1.7F,
            () -> attributes(200, 0.25, 4, 0.2));
    public static final DeferredHolder<EntityType<?>, EntityType<VitraillineEntity>> VITRAILLINE = mob("vitrailline", VitraillineEntity::new, 1.0F, 2.6F,
            () -> attributes(360, 0.24, 10, 0.5));
    public static final DeferredHolder<EntityType<?>, EntityType<CryolitheEntity>> CRYOLITHE = mob("cryolithe", CryolitheEntity::new, 1.6F, 1.2F,
            () -> attributes(320, 0.32, 8, 0.5));
    public static final DeferredHolder<EntityType<?>, EntityType<GlasonneurEntity>> GLASONNEUR = mob("glasonneur", GlasonneurEntity::new, 1.1F, 2.5F,
            () -> attributes(560, 0.21, 14, 0.9));

    static {
        register("givrelame", "pas", "voix", "taille", "percee", "crocs", "eclat", "cri", "mort", "ambiance");
        register("aurorine", "pas", "voix", "lueurs", "colonne", "voile", "eclat", "cri", "mort", "ambiance");
        register("vitrailline", "pas", "voix", "eclats", "rosace", "tournoi", "eclat", "cri", "mort", "ambiance");
        register("cryolithe", "pas", "voix", "crocs", "jet", "bond", "eclat", "cri", "mort", "ambiance");
        register("glasonneur", "pas", "voix", "battant", "glas", "carillon", "eclat", "cri", "mort", "ambiance");
    }

    private SanctuaireMobs() {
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
