package com.mmorpg.entity.donjonmob.biblio;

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

/** Mobs exclusifs de la Bibliotheque Arcanique : Grimoirin, Encrelin, Relieur, Plumacier, Astrolabe. */
public final class BiblioMobs {
    public static final int ARCANE = 0x90BCFF, BLEU = 0x5880F0, ENCRE = 0x3A2A78, OR = 0xE8C444, PARCH = 0xE4D29C, PLUME = 0xA8E4D4;

    private static final Map<String, DeferredHolder<SoundEvent, SoundEvent>> SOUNDS = new HashMap<>();

    public static final DeferredHolder<EntityType<?>, EntityType<GrimoirinEntity>> GRIMOIRIN = mob("grimoirin", GrimoirinEntity::new, 0.9F, 0.9F,
            () -> attributes(130, 0.26, 4, 0.2));
    public static final DeferredHolder<EntityType<?>, EntityType<EncrelinEntity>> ENCRELIN = mob("encrelin", EncrelinEntity::new, 0.9F, 1.9F,
            () -> attributes(180, 0.26, 6, 0.4));
    public static final DeferredHolder<EntityType<?>, EntityType<RelieurEntity>> RELIEUR = mob("relieur", RelieurEntity::new, 1.8F, 2.9F,
            () -> attributes(430, 0.22, 15, 1.0));
    public static final DeferredHolder<EntityType<?>, EntityType<PlumacierEntity>> PLUMACIER = mob("plumacier", PlumacierEntity::new, 0.7F, 2.4F,
            () -> attributes(150, 0.34, 5, 0.2));
    public static final DeferredHolder<EntityType<?>, EntityType<AstrolabeEntity>> ASTROLABE = mob("astrolabe", AstrolabeEntity::new, 1.4F, 1.9F,
            () -> attributes(200, 0.23, 10, 0.5));

    static {
        register("grimoirin", "pas", "voix", "claque", "pages", "sort", "eclat", "cri", "mort", "ambiance");
        register("encrelin", "pas", "voix", "gifle", "crachat", "deferlante", "eclat", "cri", "mort", "ambiance");
        register("relieur", "pas", "voix", "ecrasement", "lancer", "rayonnage", "eclat", "cri", "mort", "ambiance");
        register("plumacier", "pas", "voix", "estoc", "rature", "calligraphie", "eclat", "cri", "mort", "ambiance");
        register("astrolabe", "pas", "voix", "orbite", "comete", "alignement", "eclat", "cri", "mort", "ambiance");
    }

    private BiblioMobs() {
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
