package com.mmorpg.entity;

import com.mmorpg.server.QuestManager;
import com.mmorpg.server.ShopManager;
import net.minecraft.network.chat.Component;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;

/** PNJ des villes : Maitre des Quetes ou Marchand. Immobile, invulnerable et persistant. */
public class NpcEntity extends PathfinderMob {
    @Override
    public boolean shouldRenderAtSqrDistance(double distance) {
        return com.mmorpg.util.RenderDist.entity(distance);
    }

    public enum Role {
        QUETES("Maître des Quêtes"), MARCHAND("Marchand"), DONJON("Maître des donjons"), MINES("Maître des mines"), SORTIE("Passeur"), BOUTIQUE("Boutique d’Aeloria"), PVP("Intendant des arènes"), PAROLE("Parle seulement"), MUET("Silencieux");

        public final String label;

        Role(String label) {
            this.label = label;
        }

        public static Role byId(int id) {
            Role[] v = values();
            return id >= 0 && id < v.length ? v[id] : QUETES;
        }
    }
    public static final String[] APPEARANCES={"Villageois 1","Villageois 2","Villageois 3","Villageois 4","Sélène","Kaël","Borin","Élyra","Néria","Maître Guerrier","Maître Mage","Maître Archer","Maître Paladin","Gardien de l’épreuve","Vieux sage","Chevalier","Templier","Templier ancien","Armure matelassée","Marchand ambulant",
        "Maëlys (accueil)","Orin (artisan)","Lysandre (intendante)","Érian (rôdeur)","Capitaine Vaël (capitaine)","Thorgal (forgeron)","Brenn (garde-chasse)","Orion (veilleur du Néant)","Sora (veilleuse des tombes)","Ashe (chasseur de braises)","Maître des classes"};
    public static final String[] AUTHORED_MODELS={"selene","kael","borin","elyra","neria","master_guerrier","master_mage","master_archer","master_paladin","master_epreuve","vieux_sage","chevalier","templier","templier_ancien","armure_valheim","marchand",
        "maelys","orin","lysandre","erian","vael","thorgal","brenn","orion","sora","ashe","maitre_classes"};
    /** Les 20 personnages de quête (les mêmes que les voix) : identifiant de modèle et nom. */
    public static final String[] QUEST_IDS={"selene","kael","borin","elyra","neria","maelys","orin","lysandre","erian","vael","thorgal","brenn","orion","sora","ashe","maitre_classes","master_guerrier","master_mage","master_archer","master_paladin"};
    public static final String[] QUEST_NAMES={"Sélène","Kaël","Borin","Élyra","Néria","Maëlys","Orin","Lysandre","Érian","Capitaine Vaël","Thorgal","Brenn","Orion","Sora","Ashe","Maître des classes","Maître Guerrier","Maître Mage","Maître Archer","Maître Paladin"};
    public static int questSkin(int i){return 4+java.util.Arrays.asList(AUTHORED_MODELS).indexOf(QUEST_IDS[i]);}
    public static final int SKINS = APPEARANCES.length;
    private static final EntityDataAccessor<Integer> ROLE = SynchedEntityData.defineId(NpcEntity.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> SKIN = SynchedEntityData.defineId(NpcEntity.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> POSE = SynchedEntityData.defineId(NpcEntity.class, EntityDataSerializers.INT);
    public static final float[] SCALES={.5f,.75f,1f,1.25f,1.5f,2f,2.5f,3f,4f,5f,6f,8f,10f};
    public static final String[] POSES={"Debout","Assis"};
    public int poseStyle(){return this.entityData.get(POSE);}
    public void setPoseStyle(int v){this.entityData.set(POSE,Math.floorMod(v,POSES.length));}
    public void setNpcScale(float v){var a=getAttribute(Attributes.SCALE);if(a!=null)a.setBaseValue(Math.clamp(v,.25f,10f));}
    private String group = "";
    private String dialogue="";
    public String dialogue(){return dialogue;}
    public void setDialogue(String value){dialogue=value;}
    private String merchantShop = "";
    public String merchantShop() {return merchantShop;}
    public void setMerchantShop(String json) {merchantShop=json;}
    private String zone = "Sans zone";

    public String zone() { return zone; }
    public void setZone(String zone) { this.zone = zone; }

    @Override public void tick() {
        super.tick();
        if (tickCount % 40 == 0 && level() instanceof ServerLevel sl)
            com.mmorpg.world.NpcDirectory.get(sl.getServer()).record(this);
    }

    public NpcEntity(EntityType<? extends PathfinderMob> type, Level level) {
        super(type, level);
        this.setPersistenceRequired();
    }

    public static AttributeSupplier.Builder createAttributes() {
        return PathfinderMob.createMobAttributes().add(Attributes.SCALE, 1.0).add(Attributes.MAX_HEALTH, 20).add(Attributes.MOVEMENT_SPEED, 0.0);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(ROLE, 0);
        builder.define(SKIN, 0);
        builder.define(POSE, 0);
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(1, new LookAtPlayerGoal(this, Player.class, 80.0F));
        this.goalSelector.addGoal(2, new RandomLookAroundGoal(this));
    }

    public void setup(Role role, String name, int skin, String group) {
        this.entityData.set(ROLE, role.ordinal());
        this.entityData.set(SKIN, Math.floorMod(skin, SKINS));
        this.group = group == null ? "" : group;
        this.setCustomName(Component.literal(name));
    }

    public Role role() {
        return Role.byId(this.entityData.get(ROLE));
    }

    public int skin() {
        return this.entityData.get(SKIN);
    }

    public String group() {
        return group;
    }

    public String displayName() {
        return this.hasCustomName() ? this.getCustomName().getString() : role().label;
    }

    @Override
    protected InteractionResult mobInteract(Player player, InteractionHand hand) {
        if (player instanceof ServerPlayer sp && hand == InteractionHand.MAIN_HAND) {
            if(player.getItemInHand(hand).is(com.mmorpg.registry.ModItems.NPC_EDITOR.get())){
                com.mmorpg.item.NpcEditorItem.edit(sp,this);return InteractionResult.SUCCESS;
            }
            QuestManager.onNpcTalk(sp, this);
            switch (role()) {
                case PVP -> com.mmorpg.competition.PvpProgression.open(sp,"");
                case BOUTIQUE -> com.mmorpg.store.PremiumStore.open(sp,"");
                case QUETES -> QuestManager.talk(sp, this);
                case MARCHAND -> ShopManager.open(sp,this);
                case DONJON -> com.mmorpg.dungeon.DungeonMaster.open(sp, this);
                case MINES -> com.mmorpg.mine.MineManager.open(sp, this);
                case SORTIE -> com.mmorpg.dungeon.InstanceManager.leaveNow(sp, this.group());
                case PAROLE -> { if (!dialogue.isEmpty()) com.mmorpg.server.MascotGuide.say(sp, displayName(), dialogue); }
                default -> {}
            }
        }
        return InteractionResult.SUCCESS;
    }

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float damage) {
        if (source.is(DamageTypeTags.BYPASSES_INVULNERABILITY)) {
            return super.hurtServer(level, source, damage);
        }
        return false;
    }

    @Override
    public boolean isPushable() {
        return false;
    }

    @Override
    public boolean removeWhenFarAway(double distSqr) {
        return false;
    }

    @Override
    protected void addAdditionalSaveData(ValueOutput output) {
        super.addAdditionalSaveData(output);
        output.putInt("NpcRole", this.entityData.get(ROLE));
        output.putInt("NpcSkin", this.entityData.get(SKIN));
        output.putString("NpcGroup", group);output.putString("NpcDialogue",dialogue);
        output.putString("MerchantShop",merchantShop);
        output.putString("NpcZone", zone);output.putInt("NpcPose", this.entityData.get(POSE));
    }

    @Override
    protected void readAdditionalSaveData(ValueInput input) {
        super.readAdditionalSaveData(input);
        this.entityData.set(ROLE, input.getIntOr("NpcRole", 0));
        this.entityData.set(SKIN, input.getIntOr("NpcSkin", 0));
        this.group = input.getStringOr("NpcGroup", "");this.dialogue=input.getStringOr("NpcDialogue","");
        this.merchantShop = input.getStringOr("MerchantShop", "");
        this.zone = input.getStringOr("NpcZone", "Sans zone");this.entityData.set(POSE, input.getIntOr("NpcPose", 0));
    }
}
