package com.mmorpg.client.anim;

import java.util.HashMap;
import java.util.Map;

/**
 * Pose du corps entier sous forme de canaux (radians sauf mention). Conventions du modele humanoide :
 * <ul>
 *   <li>bx &gt; 0 penche le torse en avant (autour des hanches), by &gt; 0 recule l'epaule droite, bz &gt; 0 incline vers la droite ;</li>
 *   <li>bras : x &lt; 0 leve le bras vers l'avant (-pi/2 horizontal, -pi a la verticale), y &gt; 0 l'amene vers la droite du personnage,
 *       z &gt; 0 ecarte le bras droit (z &lt; 0 ecarte le bras gauche) ;</li>
 *   <li>jambes : x &lt; 0 avance la jambe, z &gt; 0 ecarte la jambe droite (z &lt; 0 la gauche) ;</li>
 *   <li>yaw (degres) fait tourner tout le corps, pitch (degres, &gt; 0 en arriere) et roll le basculent, up (blocs) le souleve ;</li>
 *   <li>raim/laim (0..1) font suivre au bras la direction du regard ; air (0..1) libere les pieds du sol ;
 *       shake (0..1) fait trembler le haut du corps ; sink (pixels) affaisse le torse.</li>
 * </ul>
 * Les pieds restent poses au sol (air = 0) : les hanches descendent quand les jambes s'ecartent.
 */
public final class Pose {
    public static final int HX = 0, HY = 1, HZ = 2, BX = 3, BY = 4, BZ = 5,
            RAX = 6, RAY = 7, RAZ = 8, LAX = 9, LAY = 10, LAZ = 11,
            RLX = 12, RLY = 13, RLZ = 14, LLX = 15, LLY = 16, LLZ = 17,
            HIPX = 18, HIPZ = 19, SINK = 20, YAW = 21, PITCH = 22, ROLL = 23, UP = 24,
            RAIM = 25, LAIM = 26, AIR = 27, SHAKE = 28;
    public static final int N = 29;
    private static final String[] NAMES = {"hx", "hy", "hz", "bx", "by", "bz", "rax", "ray", "raz", "lax", "lay", "laz",
            "rlx", "rly", "rlz", "llx", "lly", "llz", "hipx", "hipz", "sink", "yaw", "pitch", "roll", "up", "raim", "laim", "air", "shake"};
    private static final Map<String, Integer> INDEX = new HashMap<>();

    static {
        for (int i = 0; i < N; i++) INDEX.put(NAMES[i], i);
    }

    /** Canaux des jambes et du bassin (remplaces seulement par les animations "corps entier"). */
    public static final int[] LOWER = {RLX, RLY, RLZ, LLX, LLY, LLZ, HIPX, HIPZ, AIR};

    private Pose() {
    }

    /** Lit une pose ecrite "rax=-2.9 ray=.2 ..." ; les canaux absents valent 0 (pose de repos). */
    public static float[] parse(String spec) {
        float[] v = new float[N];
        for (String tok : spec.trim().split("\\s+")) {
            if (tok.isEmpty()) continue;
            int eq = tok.indexOf('=');
            Integer i = INDEX.get(tok.substring(0, eq));
            if (i == null) throw new IllegalArgumentException("canal inconnu : " + tok);
            v[i] = Float.parseFloat(tok.substring(eq + 1));
        }
        return v;
    }

    public static float[] lerp(float[] a, float[] b, float t, float[] out) {
        for (int i = 0; i < N; i++) out[i] = a[i] + (b[i] - a[i]) * t;
        return out;
    }

    /** Miroir gauche/droite (personnage gaucher, attaque de la main gauche). */
    public static float[] mirror(float[] v) {
        float[] m = v.clone();
        m[HY] = -v[HY]; m[HZ] = -v[HZ]; m[BY] = -v[BY]; m[BZ] = -v[BZ];
        m[RAX] = v[LAX]; m[RAY] = -v[LAY]; m[RAZ] = -v[LAZ];
        m[LAX] = v[RAX]; m[LAY] = -v[RAY]; m[LAZ] = -v[RAZ];
        m[RLX] = v[LLX]; m[RLY] = -v[LLY]; m[RLZ] = -v[LLZ];
        m[LLX] = v[RLX]; m[LLY] = -v[RLY]; m[LLZ] = -v[RLZ];
        m[HIPX] = -v[HIPX]; m[YAW] = -v[YAW]; m[ROLL] = -v[ROLL];
        m[RAIM] = v[LAIM]; m[LAIM] = v[RAIM];
        return m;
    }
}
