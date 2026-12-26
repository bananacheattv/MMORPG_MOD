package com.mmorpg.client.fx;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import org.joml.Quaternionf;
import org.joml.Vector3f;

/**
 * Particules deterministes des effets : chaque particule est tiree d'une graine (effet + numero), sa position est calculee
 * analytiquement a partir de l'age de l'effet (vitesse, frottement de l'air, gravite) : aucun etat a garder, rendu identique
 * image par image (captures figees) et cout nul quand l'effet disparait.
 */
public final class FxPart {
    /** Reglages d'une particule, remplis par {@link Init}. */
    public static final class P {
        public float x, y, z, vx, vy, vz, born, life = 10, s0 = 0.3f, s1 = 0.3f, drag, grav, roll, spin, alpha = 1;
        public int color = 0xFFFFFF;
        /** Ne descend pas sous ce niveau (sol), NaN = aucun. */
        public float floor = Float.NaN;

        void reset() {
            x = y = z = vx = vy = vz = born = drag = grav = roll = spin = 0;
            life = 10;
            s0 = s1 = 0.3f;
            alpha = 1;
            color = 0xFFFFFF;
            floor = Float.NaN;
        }
    }

    public interface Init {
        void init(RandomSource r, int i, P p);
    }

    /** Apparence : planche animee (fumee, flamme, explosion), trainee etiree selon la vitesse, ou simple point. */
    public enum Look { SHEET, STREAK, POINT }

    private FxPart() {
    }

    /** Position et vitesse de la particule a l'age local a (ticks depuis sa naissance). */
    static void at(P p, float a, Vector3f pos, Vector3f vel) {
        float k = p.drag;
        float e = k > 1e-4f ? (float) Math.exp(-k * a) : 1;
        float f = k > 1e-4f ? (1 - e) / k : a;
        float gy = k > 1e-4f ? p.grav * (a - f) / k : 0.5f * p.grav * a * a;
        pos.set(p.x + p.vx * f, p.y + p.vy * f - gy, p.z + p.vz * f);
        float gv = k > 1e-4f ? p.grav * (1 - e) / k : p.grav * a;
        vel.set(p.vx * e, p.vy * e - gv, p.vz * e);
        if (!Float.isNaN(p.floor) && pos.y < p.floor) {
            pos.y = p.floor;
            vel.set(vel.x * 0.2f, 0, vel.z * 0.2f);
        }
    }

    /**
     * Dessine n particules a l'age global {@code age} de l'effet.
     * alphaCurve : l'opacite suit un fondu d'entree rapide puis une sortie en fin de vie ; multipliee par {@code master}.
     */
    public static void draw(VertexConsumer b, PoseStack.Pose pose, Quaternionf cam, long seed, int n, float age, float master, Look look,
                            boolean premul, int light, Init init) {
        P p = new P();
        Vector3f pos = new Vector3f(), vel = new Vector3f();
        for (int i = 0; i < n; i++) {
            p.reset();
            init.init(RandomSource.create(seed * 341873128712L + i * 132897987541L), i, p);
            float a = age - p.born;
            if (a < 0 || a > p.life) continue;
            float k = a / p.life;
            at(p, a, pos, vel);
            float size = Mth.lerp(k, p.s0, p.s1);
            float al = p.alpha * master * Math.min(1, a / 1.5f) * (1 - k * k);
            if (al <= 0.003f) continue;
            int col = premul ? FxDraw.col(p.color, al) : FxDraw.colA(p.color, al);
            switch (look) {
                case SHEET -> {
                    float[] uv = FxDraw.frame((int) (k * 16));
                    FxDraw.billboardUV(b, pose, cam, pos.x, pos.y, pos.z, size, p.roll + p.spin * a, uv[0], uv[1], uv[2], uv[3], col, light);
                }
                case POINT -> FxDraw.billboardUV(b, pose, cam, pos.x, pos.y, pos.z, size, p.roll + p.spin * a, 0, 0, 1, 1, col, light);
                case STREAK -> {
                    float sp = vel.length();
                    Vector3f tail = new Vector3f(vel).mul(-Math.max(0.15f, Math.min(1.6f, sp * 2.2f)) / Math.max(1e-3f, sp)).add(pos);
                    FxDraw.ribbon(b, pose, cam, tail, pos, size * 0.25f, size, 0, 1, col, col);
                }
            }
        }
    }
}
