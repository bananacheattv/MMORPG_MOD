package com.mmorpg.hub;

import com.mmorpg.MMORPG;
import com.mmorpg.entity.hub.ClassMasterEntity;
import com.mmorpg.registry.ModEntities;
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

import java.util.Optional;

/**
 * Zone d'essai posee a la main par un operateur (/mmorpg essai zone) : le hub construit par les joueurs n'a pas la salle d'epreuve
 * du plan genere. Elle remplace entierement cette salle pour les essais de classe.
 */
public class TrialZone extends SavedData {
    /** Marque des PNJ d'essai poses a la main (/mmorpg essai pnj) : la protection du hub les garde. */
    public static final String TAG = "mmorpg_essai";
    private static final Codec<TrialZone> CODEC = RecordCodecBuilder.create(i -> i.group(
            BlockPos.CODEC.optionalFieldOf("spawn").forGetter(d -> Optional.ofNullable(d.spawn)),
            ResourceKey.codec(Registries.DIMENSION).optionalFieldOf("dimension", Level.OVERWORLD).forGetter(d -> d.dimension),
            Codec.FLOAT.optionalFieldOf("yaw", 0F).forGetter(d -> d.yaw),
            Codec.INT.optionalFieldOf("radius", 16).forGetter(d -> d.radius)
    ).apply(i, (s, dim, yaw, r) -> {
        TrialZone z = new TrialZone();
        z.spawn = s.orElse(null);
        z.dimension = dim;
        z.yaw = yaw;
        z.radius = r;
        return z;
    }));
    public static final SavedDataType<TrialZone> TYPE = new SavedDataType<>(MMORPG.id("trial_zone"), TrialZone::new, CODEC);

    private BlockPos spawn;
    private ResourceKey<Level> dimension = Level.OVERWORLD;
    private float yaw;
    private int radius = 16;

    public static TrialZone get(MinecraftServer server) {
        return server.overworld().getDataStorage().computeIfAbsent(TYPE);
    }

    public boolean defined() {
        return spawn != null;
    }

    public int radius() {
        return radius;
    }

    public float yaw() {
        return yaw;
    }

    public ServerLevel level(MinecraftServer server) {
        return spawn == null ? null : server.getLevel(dimension);
    }

    public Vec3 arrival() {
        return Vec3.atBottomCenterOf(spawn);
    }

    /** Sortir de ce volume met fin a l'essai. */
    public boolean contains(Level level, Vec3 at) {
        return spawn != null && level.dimension().equals(dimension) && new AABB(spawn).inflate(radius, 0, radius).expandTowards(0, 24, 0).expandTowards(0, -8, 0).contains(at);
    }

    public void set(ResourceKey<Level> dim, BlockPos pos, float facing, int r) {
        dimension = dim;
        spawn = pos.immutable();
        yaw = facing;
        radius = r;
        setDirty();
    }

    public void clear() {
        spawn = null;
        setDirty();
    }

    /** Pose le Gardien de l'epreuve (dialogue : essayer, choisir, quitter). */
    public static boolean spawnMaster(ServerLevel level, Vec3 pos, float yaw) {
        ClassMasterEntity npc = ModEntities.CLASS_MASTER.get().create(level, EntitySpawnReason.COMMAND);
        if (npc == null) return false;
        npc.snapTo(pos.x, pos.y, pos.z, yaw, 0F);
        npc.setYHeadRot(yaw);
        npc.setYBodyRot(yaw);
        npc.setup(ClassMasterEntity.EPREUVE);
        npc.addTag(TAG);
        return level.addFreshEntity(npc);
    }

    public static int removeMasters(ServerLevel level, Vec3 around) {
        var found = level.getEntitiesOfClass(ClassMasterEntity.class, new AABB(around, around).inflate(5), e -> e.entityTags().contains(TAG));
        found.forEach(e -> e.discard());
        return found.size();
    }
}
