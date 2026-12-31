package com.mmorpg.entity.donjonmob.horloge;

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

/** Mobs exclusifs de la Tour de l'Horloge : Rouagier, Pendulier, Coucoulame, Remontoir, Chronophage. */
public final class HorlogeMobs {
    public static final int LAITON = 0xE4BC48, BLANC = 0xFFF4D0, CUIVRE = 0xDC8850, TEMPS = 0x54D0A4, ROUGE = 0xE05048, BOIS = 0xA87844;

    private static final Map<String, DeferredHolder<SoundEvent, SoundEvent>> SOUNDS = new HashMap<>();

    public static final DeferredHolder<EntityType<?>, EntityType<RouagierEntity>> ROUAGIER = mob("rouagier", RouagierEntity::new, 1.4F, 2.2F,
            () -> attributes(560, 0.25, 16, 0.9));
    public static final DeferredHolder<EntityType<?>, EntityType<PendulierEntity>> PENDULIER = mob("pendulier", PendulierEntity::new, 1.0F, 2.8F,
            () -> attributes(520, 0.23, 10, 0.7));
    public static final DeferredHolder<EntityType<?>, EntityType<CoucoulameEntity>> COUCOULAME = mob("coucoulame", CoucoulameEntity::new, 1.0F, 1.2F,
            () -> attributes(240, 0.25, 4, 0.2));
    public static final DeferredHolder<EntityType<?>, EntityType<RemontoirEntity>> REMONTOIR = mob("remontoir", RemontoirEntity::new, 0.9F, 2.8F,
            () -> attributes(340, 0.24, 10, 0.4));
    public static final DeferredHolder<EntityType<?>, EntityType<ChronophageEntity>> CHRONOPHAGE = mob("chronophage", ChronophageEntity::new, 1.0F, 2.7F,
            () -> attributes(400, 0.23, 6, 0.5));

    static {
        register("rouagier", "pas", "voix", "dents", "roulade", "engrenages", "eclat", "cri", "mort", "ambiance");
        register("pendulier", "pas", "voix", "balance", "pendule", "minuit", "eclat", "cri", "mort", "ambiance");
        register("coucoulame", "pas", "voix", "plumes", "pique", "coucou", "eclat", "cri", "mort", "ambiance");
        register("remontoir", "pas", "voix", "baionnette", "salve", "ressort", "eclat", "cri", "mort", "ambiance");
        register("chronophage", "pas", "voix", "aiguilles", "sablier", "arret", "eclat", "cri", "mort", "ambiance");
    }

    private HorlogeMobs() {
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
