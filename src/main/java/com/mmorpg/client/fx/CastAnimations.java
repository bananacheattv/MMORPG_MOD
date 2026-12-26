package com.mmorpg.client.fx;

import com.mmorpg.MMORPG;
import com.mmorpg.client.anim.BodyAnims;
import com.mmorpg.client.anim.Clip;
import com.mmorpg.client.anim.Pose;
import com.mmorpg.client.anim.PlayerAnimator;
import com.mmorpg.entity.CastAnim;
import com.mmorpg.item.RpgWeaponItem;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.Minecraft;
import net.minecraft.client.entity.ClientAvatarEntity;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import net.minecraft.tags.ItemTags;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.Avatar;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.BowItem;
import net.minecraft.world.item.CrossbowItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.RenderHandEvent;
import net.neoforged.neoforge.client.renderstate.AvatarRenderStateModifier;
import net.neoforged.neoforge.client.renderstate.RegisterRenderStateModifiersEvent;

import java.util.HashMap;
import java.util.Map;

/**
 * Animations du joueur : competences recues du serveur (corps entier, vues par tous les joueurs proches),
 * enchainements des coups de base, saut ; prepare les donnees de {@link PlayerAnimator} a chaque image et anime la
 * main a la 1re personne.
 */
@EventBusSubscriber(modid = MMORPG.MODID, value = Dist.CLIENT)
public final class CastAnimations {
    private record Anim(CastAnim kind, float start, int duration) {
    }

    /** Suivi par joueur : enchainement des coups et temps passe en l'air. */
    private static final class Track {
        float lastSwing;
        int combo;
        float lastSwingTime = -1000;
        float lastGround;
        float air;
    }

    private static final Map<Integer, Anim> ACTIVE = new HashMap<>();
    private static final Map<Integer, Track> TRACKS = new HashMap<>();
    /** Vitrine de developpement : rotation ajoutee au rendu du joueur local (vue de 3/4). */
    public static float devViewYaw;
    /** Vitrine : horloge imposee (ticks de jeu, NaN = horloge du monde). */
    public static float devClock = Float.NaN;

    /** Vitrine : demarche et coups imposes au joueur local (NaN / null = desactive). */
    public static final class Dev {
        public static float walkPos, walkSpeed = Float.NaN, air, vy, attackP = Float.NaN, bowDraw = Float.NaN;
        public static boolean sprint;
        public static int combo;
        public static BodyAnims.Weapon attackWeapon;

        public static void reset() {
            walkSpeed = Float.NaN; attackP = Float.NaN; bowDraw = Float.NaN;
            air = 0; vy = 0; sprint = false; attackWeapon = null; combo = 0;
        }
    }

    private CastAnimations() {
    }

    public static void start(int entityId, int anim, int duration) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) return;
        ACTIVE.put(entityId, new Anim(CastAnim.byId(anim), now(), Math.max(1, duration)));
    }

    private static float now() {
        if (!Float.isNaN(devClock)) return devClock;
        Minecraft mc = Minecraft.getInstance();
        return mc.level == null ? 0 : mc.level.getGameTime() + mc.getDeltaTracker().getGameTimeDeltaPartialTick(true);
    }

    /** Progression 0..1 de l'animation en cours, ou -1. */
    private static float progress(Anim a) {
        float p = (now() - a.start) / a.duration;
        return p >= 0 && p <= 1 ? p : -1;
    }

    private static Anim active(int id) {
        Anim a = ACTIVE.get(id);
        if (a == null) return null;
        if (progress(a) < 0) {
            ACTIVE.remove(id);
            return null;
        }
        return a;
    }

    /** Poids d'une animation de competence : entree en 1,5 tick, sortie sur les 3 derniers ticks. */
    private static float weight(Anim a, float p) {
        float e = p * a.duration;
        return Mth.clamp(e / 1.5f, 0, 1) * Mth.clamp((a.duration - e) / 3f, 0, 1);
    }

    /** Rotation (degres) ajoutee au corps par l'animation en cours (vrilles), NaN sinon. Sert aux trainees de lame. */
    public static float yawOffset(int entityId) {
        Anim a = active(entityId);
        if (a == null) return Float.NaN;
        float p = progress(a);
        float[] v = BodyAnims.cast(a.kind).eval(p, new float[Pose.N]);
        return Mth.wrapDegrees(v[Pose.YAW]) * weight(a, p);
    }

    public static BodyAnims.Weapon weapon(ItemStack stack) {
        if (stack.isEmpty()) return BodyAnims.Weapon.NONE;
        if (stack.getItem() instanceof RpgWeaponItem w) {
            return switch (w.kind()) {
                case SWORD -> BodyAnims.Weapon.SWORD;
                case AXE -> BodyAnims.Weapon.AXE;
                case HAMMER -> BodyAnims.Weapon.HAMMER;
                case STAFF -> BodyAnims.Weapon.STAFF;
                case BOW -> BodyAnims.Weapon.BOW;
            };
        }
        if (stack.getItem() instanceof BowItem || stack.getItem() instanceof CrossbowItem) return BodyAnims.Weapon.BOW;
        if (stack.is(ItemTags.SWORDS) || stack.is(Items.TRIDENT)) return BodyAnims.Weapon.SWORD;
        if (stack.is(ItemTags.AXES)) return BodyAnims.Weapon.AXE;
        if (stack.is(Items.MACE)) return BodyAnims.Weapon.HAMMER;
        return BodyAnims.Weapon.OTHER;
    }

    @SubscribeEvent
    public static void onRegisterModifiers(RegisterRenderStateModifiersEvent event) {
        event.registerAvatarEntityModifier(new AvatarRenderStateModifier() {
            @Override
            public <T extends Avatar & ClientAvatarEntity> void accept(T avatar, AvatarRenderState state) {
                frame(avatar, state);
            }
        });
    }

    private static void frame(Avatar avatar, AvatarRenderState s) {
        int id = avatar.getId();
        float t = now();
        Track tr = TRACKS.computeIfAbsent(id, k -> new Track());
        PlayerAnimator.Frame f = new PlayerAnimator.Frame();
        f.weapon = weapon(avatar.getMainHandItem());
        f.sprinting = avatar.isSprinting();
        f.vy = (float) avatar.getDeltaMovement().y;
        boolean flying = avatar instanceof Player pl && pl.getAbilities().flying;
        if (avatar.onGround() || flying || s.isPassenger || s.swimAmount > 0 || avatar.isInWater()) tr.lastGround = t;
        float airTicks = t - tr.lastGround;
        f.air = Mth.clamp((airTicks - 1.5f) / 3f, 0, 1);

        // ---- coup de base : un nouveau coup enchaine sur le precedent s'il arrive vite
        float sw = s.swingAnimation;
        if (sw > 0 && s.currentSwing != null) {
            if (tr.lastSwing <= 0 || sw < tr.lastSwing - 0.2f) {
                tr.combo = t - tr.lastSwingTime < 24 ? tr.combo + 1 : 0;
                tr.lastSwingTime = t;
            }
            boolean bowShot = f.weapon == BodyAnims.Weapon.BOW;
            if (!bowShot) {
                Clip c = BodyAnims.attack(f.weapon, tr.combo);
                float[] pose = c.eval(sw, new float[Pose.N]);
                boolean leftSwing = s.currentSwing.hand().asArm(s.mainArm) == HumanoidArm.LEFT;
                f.attack = leftSwing ? Pose.mirror(pose) : pose;
                f.attackW = Mth.clamp(sw / 0.06f, 0, 1) * Mth.clamp((1 - sw) / 0.3f, 0, 1);
            }
        }
        tr.lastSwing = sw;
        if (avatar == Minecraft.getInstance().player) dev(s, f);

        // ---- competence
        Anim a = active(id);
        if (a != null) {
            float p = progress(a);
            Clip c = BodyAnims.cast(a.kind);
            float[] pose = c.eval(p, new float[Pose.N]);
            if (s.mainArm == HumanoidArm.LEFT) pose = Pose.mirror(pose);
            float w = weight(a, p);
            f.cast = pose;
            f.castW = w;
            f.castFull = c.full;
            s.bodyRot += Mth.wrapDegrees(pose[Pose.YAW]) * w;
            f.rootPitch = Mth.wrapDegrees(pose[Pose.PITCH]) * w;
            f.rootRoll = Mth.wrapDegrees(pose[Pose.ROLL]) * w;
            f.rootUp = pose[Pose.UP] * w;
        }
        if (devViewYaw != 0 && avatar == Minecraft.getInstance().player) s.bodyRot += devViewYaw;
        s.setRenderData(PlayerAnimator.KEY, f);
        if (TRACKS.size() > 256) TRACKS.keySet().removeIf(k -> Minecraft.getInstance().level == null || Minecraft.getInstance().level.getEntity(k) == null);
    }

    private static void dev(AvatarRenderState s, PlayerAnimator.Frame f) {
        if (!Float.isNaN(Dev.walkSpeed)) {
            s.walkAnimationPos = Dev.walkPos;
            s.walkAnimationSpeed = Dev.walkSpeed;
            f.sprinting = Dev.sprint;
            f.air = Dev.air;
            f.vy = Dev.vy;
        }
        if (Dev.attackWeapon != null && !Float.isNaN(Dev.attackP)) {
            float sw = Dev.attackP;
            f.attack = BodyAnims.attack(Dev.attackWeapon, Dev.combo).eval(sw, new float[Pose.N]);
            f.attackW = Mth.clamp(sw / 0.06f, 0, 1) * Mth.clamp((1 - sw) / 0.3f, 0, 1);
        }
        if (!Float.isNaN(Dev.bowDraw)) {
            s.isUsingItem = true;
            s.useItemHand = InteractionHand.MAIN_HAND;
            s.ticksUsingItem = Dev.bowDraw;
            if (s.mainArm == HumanoidArm.RIGHT) s.rightArmPose = net.minecraft.client.model.HumanoidModel.ArmPose.BOW_AND_ARROW;
            else s.leftArmPose = net.minecraft.client.model.HumanoidModel.ArmPose.BOW_AND_ARROW;
        }
    }

    /** Vue a la 1re personne : la main accompagne le geste de la competence. */
    @SubscribeEvent
    public static void onRenderHand(RenderHandEvent event) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null) return;
        if (event.getHand() == InteractionHand.OFF_HAND && com.mmorpg.server.PaladinOffhand.shield(mc.player.getOffhandItem()) && mc.player.isUsingItem() && mc.player.getUsedItemHand() == InteractionHand.OFF_HAND) {
            float raised = Math.min(1, mc.player.getTicksUsingItem() / 5f);
            event.getPoseStack().translate(.1f * raised, 0, -.12f * raised);
        }
        Anim a = active(mc.player.getId());
        if (a == null || event.getHand() != (a.kind.fp == CastAnim.Fp.SHIELD ? InteractionHand.OFF_HAND : InteractionHand.MAIN_HAND)) return;
        float p = progress(a);
        PoseStack ps = event.getPoseStack();
        switch (a.kind.fp) {
            case RAISE, LEAP -> {
                float k = Mth.sin(p * Mth.PI);
                ps.translate(0, 0.28f * k, -0.12f * k);
                ps.rotate(Axis.XP.rotationDegrees(-40 * k));
            }
            case CHANNEL, AIM -> {
                float k = Math.min(1, p * 4) * (p > 0.8f ? (1 - p) / 0.2f : 1);
                ps.translate(-0.18f * k, 0.1f * k, -0.28f * k);
            }
            case BASH, SHIELD -> {
                float k = Mth.sin(p * Mth.PI);
                ps.translate(-0.12f * k, 0, -0.5f * k);
            }
            case SLAM -> {
                if (p < 0.45f) {
                    float k = p / 0.45f;
                    ps.translate(0, 0.32f * k, 0);
                    ps.rotate(Axis.XP.rotationDegrees(-55 * k));
                } else {
                    float k = (p - 0.45f) / 0.55f;
                    ps.translate(0, 0.32f * (1 - k) - 0.15f * Mth.sin(k * Mth.PI), 0);
                    ps.rotate(Axis.XP.rotationDegrees(-55 * (1 - k) + 35 * Mth.sin(k * Mth.PI)));
                }
            }
            case SPIN -> {
                // grand balayage horizontal de la lame pendant la vrille
                float k = Mth.sin(p * Mth.PI);
                ps.translate(0.25f * Mth.sin(p * Mth.TWO_PI * 2), 0.05f * k, -0.15f * k);
                ps.rotate(Axis.YP.rotationDegrees(40 * Mth.sin(p * Mth.TWO_PI * 2)));
                ps.rotate(Axis.ZP.rotationDegrees(-25 * k));
            }
        }
    }
}
