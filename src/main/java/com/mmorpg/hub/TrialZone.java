package com.mmorpg.hub;

import com.mmorpg.MMORPG;
import com.mmorpg.entity.hub.ClassMasterEntity;
import com.mmorpg.registry.ModEntities;
import com.mmorpg.rpg.PlayerClass;
import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.level.saveddata.SavedDataType;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

import java.util.HashMap;
import java.util.Map;
import java.util.Optional;

/**
 * Zones d'essai posees a la main par un operateur (/mmorpg essai zone <classe>) : une zone et un Maitre par classe. Elles remplacent
 * la salle d'epreuve du plan genere. L'ancienne zone commune (champ {@code shared}) reste lue pour les classes sans zone.
 */
public class TrialZone extends SavedData {
    /** Marque des PNJ d'essai poses a la main (/mmorpg essai pnj) : la protection du hub les garde. */
    public static final String TAG = "mmorpg_essai";

    public record Spot(BlockPos pos, ResourceKey<Level> dimension, float yaw, int radius) {
        static final Codec<Spot> CODEC = RecordCodecBuilder.create(i -> i.group(
                BlockPos.CODEC.fieldOf("spawn").forGetter(Spot::pos),
                ResourceKey.codec(Registries.DIMENSION).optionalFieldOf("dimension", Level.OVERWORLD).forGetter(Spot::dimension),
                Codec.FLOAT.optionalFieldOf("yaw", 0F).forGetter(Spot::yaw),
                Codec.INT.optionalFieldOf("radius", 16).forGetter(Spot::radius)
        ).apply(i, Spot::new));

        public ServerLevel level(MinecraftServer server) {
            return server.getLevel(dimension);
        }

        public Vec3 arrival() {
            return Vec3.atBottomCenterOf(pos);
        }

        /** Sortir de ce volume met fin a l'essai. */
        public boolean contains(Level level, Vec3 at) {
            return level.dimension().equals(dimension) && new AABB(pos).inflate(radius, 0, radius).expandTowards(0, 24, 0).expandTowards(0, -8, 0).contains(at);
        }
    }

    private static final Codec<TrialZone> CODEC = RecordCodecBuilder.create(i -> i.group(
            BlockPos.CODEC.optionalFieldOf("spawn").forGetter(d -> Optional.ofNullable(d.shared).map(Spot::pos)),
            ResourceKey.codec(Registries.DIMENSION).optionalFieldOf("dimension", Level.OVERWORLD).forGetter(d -> d.shared == null ? Level.OVERWORLD : d.shared.dimension()),
            Codec.FLOAT.optionalFieldOf("yaw", 0F).forGetter(d -> d.shared == null ? 0F : d.shared.yaw()),
            Codec.INT.optionalFieldOf("radius", 16).forGetter(d -> d.shared == null ? 16 : d.shared.radius()),
            Codec.unboundedMap(Codec.STRING, Spot.CODEC).optionalFieldOf("classes", Map.of()).forGetter(d -> d.classes)
    ).apply(i, (s, dim, yaw, r, classes) -> {
        TrialZone z = new TrialZone();
        z.shared = s.map(pos -> new Spot(pos, dim, yaw, r)).orElse(null);
        z.classes.putAll(classes);
        return z;
    }));
    public static final SavedDataType<TrialZone> TYPE = new SavedDataType<>(MMORPG.id("trial_zone"), TrialZone::new, CODEC);

    private Spot shared;
    private final Map<String, Spot> classes = new HashMap<>();

    public static TrialZone get(MinecraftServer server) {
        return server.overworld().getDataStorage().computeIfAbsent(TYPE);
    }

    /** Zone de la classe, sinon l'ancienne zone commune, sinon null. */
    public @Nullable Spot spot(PlayerClass cls) {
        return classes.getOrDefault(cls.id(), shared);
    }

    public void set(PlayerClass cls, ResourceKey<Level> dim, BlockPos pos, float facing, int r) {
        classes.put(cls.id(), new Spot(pos.immutable(), dim, facing, r));
        setDirty();
    }

    public void clear(PlayerClass cls) {
        classes.remove(cls.id());
        setDirty();
    }

    public void clearAll() {
        classes.clear();
        shared = null;
        setDirty();
    }

    /** Pose le Maitre de la classe (dialogue : essayer, choisir, quitter). */
    public static boolean spawnMaster(ServerLevel level, Vec3 pos, float yaw, int kind) {
        ClassMasterEntity npc = ModEntities.CLASS_MASTER.get().create(level, EntitySpawnReason.COMMAND);
        if (npc == null) return false;
        npc.snapTo(pos.x, pos.y, pos.z, yaw, 0F);
        npc.setYHeadRot(yaw);
        npc.setYBodyRot(yaw);
        npc.setup(kind);
        npc.addTag(TAG);
        return level.addFreshEntity(npc);
    }

    public static int removeMasters(ServerLevel level, Vec3 around) {
        var found = level.getEntitiesOfClass(ClassMasterEntity.class, new AABB(around, around).inflate(5), e -> e.entityTags().contains(TAG));
        found.forEach(e -> e.discard());
        return found.size();
    }
}
