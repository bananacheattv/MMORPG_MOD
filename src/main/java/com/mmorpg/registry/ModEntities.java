package com.mmorpg.registry;

import com.mmorpg.MMORPG;
import com.mmorpg.entity.MagicProjectile;
import com.mmorpg.entity.PetEntity;
import com.mmorpg.entity.RpgMonster;
import com.mmorpg.entity.boss.RpgBoss;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.neoforged.neoforge.event.entity.EntityAttributeCreationEvent;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

import java.util.LinkedHashMap;
import java.util.Map;

public final class ModEntities {
    public static final DeferredRegister.Entities ENTITIES = DeferredRegister.createEntities(MMORPG.MODID);
    /** Entites disposant d'un oeuf d'apparition (monstres et boss) : vide depuis la suppression des monstres du mod. */
    public static final Map<String, DeferredHolder<EntityType<?>, ? extends EntityType<?>>> SPAWNABLE = new LinkedHashMap<>();




    public static final DeferredHolder<EntityType<?>, EntityType<MagicProjectile>> MAGIC_PROJECTILE =
            ENTITIES.registerEntityType("projectile_magique", MagicProjectile::new, MobCategory.MISC,
                    b -> b.sized(0.4F, 0.4F).clientTrackingRange(16).updateInterval(1));
    public static final DeferredHolder<EntityType<?>, EntityType<com.mmorpg.entity.SpellProjectile>> SPELL_PROJECTILE =
            ENTITIES.registerEntityType("projectile_sort", com.mmorpg.entity.SpellProjectile::new, MobCategory.MISC,
                    b -> b.sized(0.35F, 0.35F).clientTrackingRange(16).updateInterval(1));
    public static final DeferredHolder<EntityType<?>, EntityType<com.mmorpg.entity.SkillFxEntity>> SKILL_FX =
            ENTITIES.registerEntityType("effet_competence", com.mmorpg.entity.SkillFxEntity::new, MobCategory.MISC,
                    b -> b.sized(0.2F, 0.2F).clientTrackingRange(16).updateInterval(1).noSave().fireImmune());
    public static final DeferredHolder<EntityType<?>, EntityType<com.mmorpg.entity.NpcEntity>> NPC =
            ENTITIES.registerEntityType("pnj", com.mmorpg.entity.NpcEntity::new, MobCategory.MISC,
                    b -> b.sized(0.6F, 1.95F).clientTrackingRange(32));
    public static final DeferredHolder<EntityType<?>, EntityType<com.mmorpg.entity.hub.HubGuideEntity>> HUB_GUIDE =
            ENTITIES.registerEntityType("guide_hub", com.mmorpg.entity.hub.HubGuideEntity::new, MobCategory.MISC,
                    b -> b.sized(.7F,2.15F).clientTrackingRange(32));
    /** Les montures sont affichees 2x plus grandes que leur modele. */
    public static final float MOUNT_SCALE = 2f;
    /** Une entite par monture 3D (taille et hauteur de selle propres). */
    public static final Map<com.mmorpg.mount.MountType, DeferredHolder<EntityType<?>, EntityType<com.mmorpg.entity.MountEntity>>> MOUNTS =
            new java.util.EnumMap<>(com.mmorpg.mount.MountType.class);
    private static net.minecraft.world.phys.Vec3[] attachments(com.mmorpg.mount.MountType m) {
        var out = new net.minecraft.world.phys.Vec3[m.seats.length];
        for (int i = 0; i < out.length; i++) out[i] = new net.minecraft.world.phys.Vec3(m.seats[i][0] * m.scale(), m.seat * m.scale() + .1f, m.seats[i][1] * m.scale());
        return out;
    }
    static {
        for (var m : com.mmorpg.mount.MountType.values()) {
            MOUNTS.put(m, ENTITIES.registerEntityType("monture_" + m.id, com.mmorpg.entity.MountEntity::new, MobCategory.CREATURE,
                    b -> b.sized(m.width * m.scale(), m.height * m.scale()).eyeHeight(m.height * m.scale() * .9f)
                            .passengerAttachments(attachments(m)).clientTrackingRange(16)));
        }
    }
    public static final DeferredHolder<EntityType<?>, EntityType<com.mmorpg.entity.dummy.TrainingDummyEntity>> TRAINING_DUMMY =
            ENTITIES.registerEntityType("mannequin_entrainement", com.mmorpg.entity.dummy.TrainingDummyEntity::new, MobCategory.MISC,
                    b -> b.sized(1.0F, 2.0F).fireImmune().clientTrackingRange(16).noSummon());
    public static final DeferredHolder<EntityType<?>, EntityType<com.mmorpg.entity.hub.ClassMasterEntity>> CLASS_MASTER =
            ENTITIES.registerEntityType("maitre_classe", com.mmorpg.entity.hub.ClassMasterEntity::new, MobCategory.MISC,
                    b -> b.sized(0.7F, 2.1F).fireImmune().clientTrackingRange(16).noSummon());
    public static final DeferredHolder<EntityType<?>, EntityType<com.mmorpg.entity.MascotEntity>> MASCOT =
            ENTITIES.registerEntityType("mascotte", com.mmorpg.entity.MascotEntity::new, MobCategory.MISC,
                    b -> b.sized(1.1F, 1.5F).fireImmune().clientTrackingRange(16).noSummon());
    public static final DeferredHolder<EntityType<?>, EntityType<PetEntity>> PET =
            ENTITIES.registerEntityType("familier", PetEntity::new, MobCategory.MISC,
                    b -> b.sized(0.5F, 0.5F).clientTrackingRange(16).updateInterval(1));

    private ModEntities() {
    }
    public static final java.util.List<DeferredHolder<EntityType<?>,EntityType<com.mmorpg.competition.GuildGuardian>>> GUILD_GUARDIANS=new java.util.ArrayList<>();
    static {for(int i=0;i<10;i++){final int tier=i;var def=com.mmorpg.guild.Yggdrasil.ALL[i];GUILD_GUARDIANS.add(ENTITIES.registerEntityType("yggdrasil_"+def.id(),(type,level)->new com.mmorpg.competition.GuildGuardian(type,level,tier),MobCategory.MONSTER,b->b.sized(def.width(),def.height()).fireImmune().noSave().clientTrackingRange(32)));}}
    public static final DeferredHolder<EntityType<?>,EntityType<com.mmorpg.competition.ArenaDrone>> ARENA_DRONE=ENTITIES.registerEntityType("drone_arene",com.mmorpg.competition.ArenaDrone::new,MobCategory.MISC,b->b.sized(1,1).fireImmune().noSave().clientTrackingRange(16).updateInterval(1));
    public static final DeferredHolder<EntityType<?>,EntityType<com.mmorpg.competition.ArenaCrystal>> ARENA_CRYSTAL=ENTITIES.registerEntityType("cristal_arene",com.mmorpg.competition.ArenaCrystal::new,MobCategory.MISC,b->b.sized(2.4F,3.5F).fireImmune().noSave().clientTrackingRange(16).updateInterval(1));


    private static <T extends EntityType<?>> DeferredHolder<EntityType<?>, T> mob(String key, DeferredHolder<EntityType<?>, T> holder) {
        SPAWNABLE.put(key, holder);
        return holder;
    }

    public static void registerAttributes(EntityAttributeCreationEvent event) {
        GUILD_GUARDIANS.forEach(t->event.put(t.get(),RpgBoss.createBossAttributes().build()));
        event.put(ARENA_DRONE.get(),RpgMonster.createAttributes().build());
        event.put(ARENA_CRYSTAL.get(),RpgMonster.createAttributes().build());
        for (var mount : MOUNTS.values()) event.put(mount.get(), net.minecraft.world.entity.animal.equine.AbstractHorse.createBaseHorseAttributes()
                .add(net.minecraft.world.entity.ai.attributes.Attributes.MAX_HEALTH, 20).build());
        event.put(HUB_GUIDE.get(), com.mmorpg.entity.NpcEntity.createAttributes().build());
        event.put(NPC.get(), com.mmorpg.entity.NpcEntity.createAttributes().build());
        event.put(MASCOT.get(), com.mmorpg.entity.NpcEntity.createAttributes().build());
        event.put(CLASS_MASTER.get(), com.mmorpg.entity.hub.ClassMasterEntity.createAttributes().build());
        event.put(TRAINING_DUMMY.get(), com.mmorpg.entity.dummy.TrainingDummyEntity.createAttributes().build());
    }
}
