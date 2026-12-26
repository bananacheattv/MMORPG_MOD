package com.mmorpg.client.anim;

import com.mmorpg.MMORPG;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import net.minecraft.client.renderer.entity.state.HumanoidRenderState;
import net.minecraft.util.Mth;
import net.minecraft.util.context.ContextKey;
import net.minecraft.world.entity.HumanoidArm;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import static com.mmorpg.client.anim.Pose.*;

/**
 * Animation du corps entier du joueur (tous les joueurs visibles) : demarche (marche, course, saut, accroupi),
 * posture de tir a l'arc, coups de base et animations de competences. Le haut du corps pivote autour des hanches et
 * emporte la tete et les bras ; les pieds restent au sol quand les jambes s'ecartent. Les armures et les cosmetiques,
 * dessines avec le meme etat de rendu, suivent la pose.
 */
public final class PlayerAnimator {
    public static final ContextKey<Frame> KEY = new ContextKey<>(MMORPG.id("body_anim"));

    /** Donnees d'animation d'un joueur pour une image (remplies par CastAnimations a l'extraction de l'etat de rendu). */
    public static final class Frame {
        public BodyAnims.Weapon weapon = BodyAnims.Weapon.NONE;
        public boolean sprinting;
        /** 0..1 : en l'air (saut, chute). */
        public float air;
        public float vy;
        public float[] attack;
        public float attackW;
        public float[] cast;
        public float castW;
        public boolean castFull;
        public float rootPitch, rootRoll, rootUp;
        /** Pose resolue (7 parties x 6 valeurs), partagee par le corps, les armures et les cosmetiques. */
        float[] solved;
    }

    private static final int PARTS = 7;

    private PlayerAnimator() {
    }

    /** Fin de HumanoidModel.setupAnim pour un joueur. */
    public static void apply(HumanoidModel<?> m, HumanoidRenderState hs) {
        if (!(hs instanceof AvatarRenderState s)) return;
        Frame f = s.getRenderData(KEY);
        if (f == null) return;
        if (s.isFallFlying || s.swimAmount > 0 || s.isSpectator || s.isVisuallySwimming) return;
        if (f.solved == null) f.solved = solve(m, s, f);
        if (f.solved.length == 0) return;
        float[] v = f.solved;
        set(m.head, v, 0);
        set(m.body, v, 1);
        set(m.rightArm, v, 2);
        set(m.leftArm, v, 3);
        set(m.rightLeg, v, 4);
        set(m.leftLeg, v, 5);
    }

    private static void set(ModelPart p, float[] v, int i) {
        int o = i * 6;
        p.x = v[o]; p.y = v[o + 1]; p.z = v[o + 2];
        p.xRot = v[o + 3]; p.yRot = v[o + 4]; p.zRot = v[o + 5];
    }

    private static boolean plainArm(HumanoidModel.ArmPose p) {
        return p == HumanoidModel.ArmPose.EMPTY || p == HumanoidModel.ArmPose.ITEM;
    }

    // ------------------------------------------------------------------ pose de base (demarche)
    private static float[] base(HumanoidModel<?> m, AvatarRenderState s, Frame f) {
        float[] b = new float[N];
        float age = s.ageInTicks;
        boolean ride = s.isPassenger;
        float spd = ride ? 0 : Mth.clamp(s.walkAnimationSpeed, 0, 1.3f);
        float ph = s.walkAnimationPos * 0.6662f;
        float sprint = f.sprinting && !s.isCrouching ? 1 : 0;
        float c = Mth.cos(ph), sn = Mth.sin(ph);
        boolean rightItem = s.rightArmPose == HumanoidModel.ArmPose.ITEM, leftItem = s.leftArmPose == HumanoidModel.ArmPose.ITEM;
        float legAmp = 0.85f + 0.3f * sprint, armAmp = 0.65f + 0.5f * sprint;
        // jambes : foulee ; bras : balancier oppose, plus court arme en main
        b[RLX] = c * legAmp * spd;
        b[LLX] = -c * legAmp * spd;
        b[RLZ] = 0.035f;
        b[LLZ] = -0.035f;
        b[RAX] = -c * armAmp * spd * (rightItem ? 0.6f : 1) - 0.2f * sprint * spd + (rightItem ? -0.32f : 0);
        b[LAX] = c * armAmp * spd * (leftItem ? 0.6f : 1) - 0.2f * sprint * spd + (leftItem ? -0.32f : 0);
        b[RAZ] = 0.05f + 0.05f * spd + 0.025f * (Mth.sin(age * 0.067f) + 1);
        b[LAZ] = -(0.05f + 0.05f * spd + 0.025f * (Mth.sin(age * 0.067f + 1) + 1));
        // torse : contre-rotation des epaules, leger roulis, penche en avant en courant, respiration a l'arret
        b[BY] = -c * 0.14f * spd;
        b[BZ] = sn * 0.025f * spd;
        b[BX] = 0.26f * sprint * Math.min(1, spd) + 0.018f * Mth.sin(age * 0.09f) * (1 - Math.min(1, spd));
        // les hanches s'abaissent un peu quand les jambes s'ecartent (balancement naturel)
        b[AIR] = 1 - (0.35f + 0.15f * sprint);
        if (s.isCrouching) {
            b[BX] = 0.5f;
            b[HIPZ] = 3.6f;
            b[SINK] = 1.8f;
            b[RLX] *= 0.7f;
            b[LLX] *= 0.7f;
        }
        // bras tenus par une pose vanilla particuliere (arc, bouclier, arbalete, longue-vue...) : on garde la pose
        boolean bow = s.rightArmPose == HumanoidModel.ArmPose.BOW_AND_ARROW || s.leftArmPose == HumanoidModel.ArmPose.BOW_AND_ARROW;
        if (bow) {
            boolean right = s.rightArmPose == HumanoidModel.ArmPose.BOW_AND_ARROW;
            float draw = Mth.clamp(s.ticksUsingItem / 20f, 0, 1);
            float still = 1 - Math.min(1, spd * 1.5f);
            b[BY] = (right ? -0.45f : 0.45f) * (0.6f + 0.4f * draw);
            b[BX] = -0.05f * draw;
            b[RLZ] = 0.035f + 0.13f * still;
            b[LLZ] = -0.035f - 0.13f * still;
            b[RLX] += (right ? -0.22f : 0.15f) * still;
            b[LLX] += (right ? 0.15f : -0.22f) * still;
            b[SHAKE] = draw >= 1 ? 0.12f : 0;
        }
        if (!plainArm(s.rightArmPose)) {
            b[RAX] = m.rightArm.xRot; b[RAY] = m.rightArm.yRot - b[BY]; b[RAZ] = m.rightArm.zRot;
        }
        if (!plainArm(s.leftArmPose)) {
            b[LAX] = m.leftArm.xRot; b[LAY] = m.leftArm.yRot - b[BY]; b[LAZ] = m.leftArm.zRot;
        }
        if (ride) {          // a cheval : jambes et bras de la pose vanilla
            b[RLX] = m.rightLeg.xRot; b[RLY] = m.rightLeg.yRot; b[RLZ] = m.rightLeg.zRot;
            b[LLX] = m.leftLeg.xRot; b[LLY] = m.leftLeg.yRot; b[LLZ] = m.leftLeg.zRot;
            if (plainArm(s.rightArmPose)) b[RAX] += -0.6f;
            if (plainArm(s.leftArmPose)) b[LAX] += -0.6f;
            b[AIR] = 1;
        }
        // en l'air : une jambe repliee devant, bras ecartes pour l'equilibre
        if (f.air > 0 && !ride && !s.isCrouching) {
            float a = f.air;
            boolean rising = f.vy > 0;
            mix(b, RLX, rising ? -0.95f : -0.45f, a);
            mix(b, LLX, rising ? 0.5f : 0.3f, a);
            mix(b, RLZ, 0.1f, a);
            mix(b, LLZ, -0.12f, a);
            mix(b, BX, rising ? 0.12f : -0.08f, a);
            mix(b, HX, rising ? -0.1f : 0.1f, a);
            if (plainArm(s.rightArmPose)) { mix(b, RAX, rising ? -0.95f : -0.55f, a); mix(b, RAZ, 0.45f, a); }
            if (plainArm(s.leftArmPose)) { mix(b, LAX, rising ? 0.35f : -0.5f, a); mix(b, LAZ, -0.5f, a); }
            mix(b, AIR, 1, a);
        }
        return b;
    }

    private static void mix(float[] v, int i, float target, float w) {
        v[i] += (target - v[i]) * w;
    }

    // ------------------------------------------------------------------ resolution
    private static float[] solve(HumanoidModel<?> m, AvatarRenderState s, Frame f) {
        if (s.isPassenger && f.castW <= 0 && f.attackW <= 0) return new float[0];
        float[] v = base(m, s, f);
        float still = 1 - Math.min(1, Mth.clamp(s.walkAnimationSpeed, 0, 1.3f) * 1.5f);
        if (f.attack != null && f.attackW > 0) layer(v, f.attack, f.attackW, f.attackW * still * (s.isPassenger ? 0 : 1));
        if (f.cast != null && f.castW > 0) layer(v, f.cast, f.castW, (f.castFull && !s.isPassenger) ? f.castW : 0);
        float sh = v[SHAKE];
        if (sh > 0) {
            float t = s.ageInTicks;
            v[BX] += sh * 0.03f * Mth.sin(t * 5.1f);
            v[BY] += sh * 0.04f * Mth.sin(t * 4.3f + 1);
            v[RAX] += sh * 0.06f * Mth.sin(t * 6.7f);
            v[LAX] += sh * 0.06f * Mth.sin(t * 7.3f + 2);
            v[HX] += sh * 0.03f * Mth.sin(t * 5.9f);
        }
        return resolve(v, s.xRot * Mth.DEG_TO_RAD, s.yRot * Mth.DEG_TO_RAD);
    }

    /** Superpose une pose : haut du corps avec le poids w, jambes et bassin avec le poids wLegs. */
    private static void layer(float[] v, float[] pose, float w, float wLegs) {
        for (int i = 0; i < N; i++) {
            if (i == YAW || i == PITCH || i == ROLL || i == UP) continue;
            float wi = isLower(i) ? wLegs : w;
            v[i] += (pose[i] - v[i]) * wi;
        }
    }

    private static boolean isLower(int i) {
        for (int k : LOWER) if (k == i) return true;
        return false;
    }

    private static final Vector3f DOWN = new Vector3f(0, 12, 0);

    private static float footY(float x, float y, float z) {
        return new Quaternionf().rotationZYX(z, y, x).transform(new Vector3f(DOWN)).y;
    }

    /** Positions et angles finaux des six parties a partir des canaux. */
    static float[] resolve(float[] v, float lookX, float lookY) {
        float[] out = new float[PARTS * 6];
        float drop = Math.max(0, 12 - Math.max(footY(v[RLX], v[RLY], v[RLZ]), footY(v[LLX], v[LLY], v[LLZ]))) * Mth.clamp(1 - v[AIR], 0, 1);
        Vector3f hipLegs = new Vector3f(v[HIPX], 12 + drop, v[HIPZ]);
        Vector3f hip = new Vector3f(hipLegs).add(0, v[SINK], 0);
        Quaternionf body = new Quaternionf().rotationZYX(v[BZ], v[BY], v[BX]);
        Vector3f neck = body.transform(new Vector3f(0, -12, 0)).add(hip);
        // tete : suit le regard, ne compense qu'en partie l'inclinaison du torse
        Quaternionf head = new Quaternionf(body).mul(new Quaternionf().rotationZYX(v[HZ], lookY - v[BY] * 0.8f + v[HY], lookX - v[BX] * 0.85f + v[HX]));
        put(out, 0, neck, head);
        put(out, 1, neck, body);
        // bras : attaches aux epaules, entraines par le torse ; aim = suivre le regard
        float aimR = v[RAIM], aimL = v[LAIM];
        Quaternionf ra = new Quaternionf(body).mul(new Quaternionf().rotationZYX(v[RAZ],
                v[RAY] + aimR * (lookY - v[BY]), v[RAX] + aimR * (lookX - v[BX])));
        Quaternionf la = new Quaternionf(body).mul(new Quaternionf().rotationZYX(v[LAZ],
                v[LAY] + aimL * (lookY - v[BY]), v[LAX] + aimL * (lookX - v[BX])));
        put(out, 2, body.transform(new Vector3f(-5, -10, 0)).add(hip), ra);
        put(out, 3, body.transform(new Vector3f(5, -10, 0)).add(hip), la);
        // jambes : attachees aux hanches
        int o = 4 * 6;
        out[o] = hipLegs.x - 1.9f; out[o + 1] = hipLegs.y; out[o + 2] = hipLegs.z;
        out[o + 3] = v[RLX]; out[o + 4] = v[RLY]; out[o + 5] = v[RLZ];
        o = 5 * 6;
        out[o] = hipLegs.x + 1.9f; out[o + 1] = hipLegs.y; out[o + 2] = hipLegs.z;
        out[o + 3] = v[LLX]; out[o + 4] = v[LLY]; out[o + 5] = v[LLZ];
        return out;
    }

    private static void put(float[] out, int i, Vector3f pos, Quaternionf q) {
        Vector3f e = q.getEulerAnglesZYX(new Vector3f());
        int o = i * 6;
        out[o] = pos.x; out[o + 1] = pos.y; out[o + 2] = pos.z;
        out[o + 3] = e.x; out[o + 4] = e.y; out[o + 5] = e.z;
    }

    // ------------------------------------------------------------------ transformation du corps entier
    /** Fin de AvatarRenderer.setupRotations : salto, bascule et elevation du corps entier. */
    public static void root(AvatarRenderState s, PoseStack ps) {
        Frame f = s.getRenderData(KEY);
        if (f == null || s.isFallFlying || s.swimAmount > 0) return;
        if (f.rootPitch == 0 && f.rootRoll == 0 && f.rootUp == 0) return;
        float pivot = 0.9f;
        ps.translate(0, f.rootUp + pivot, 0);
        if (f.rootPitch != 0) ps.rotate(Axis.XP.rotationDegrees(f.rootPitch));
        if (f.rootRoll != 0) ps.rotate(Axis.ZP.rotationDegrees(f.rootRoll));
        ps.translate(0, -pivot, 0);
    }

    /** Pour les gauchers : l'arme est dans la main gauche. */
    public static boolean leftHanded(AvatarRenderState s) {
        return s.mainArm == HumanoidArm.LEFT;
    }
}
