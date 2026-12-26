package com.mmorpg.client.anim;

import net.minecraft.util.Mth;

/**
 * Animation par poses cle. Chaque cle s'ecrit "temps[easing]|canaux" avec un temps de 0 a 1 ; l'easing (s par defaut)
 * regle l'arrivee sur la cle : s = doux, o = depart sec (coup, impact), i = acceleration, l = lineaire (rotations).
 */
public final class Clip {
    public final String name;
    /** Corps entier : les jambes et le bassin suivent l'animation (sinon ils continuent de marcher). */
    public final boolean full;
    private final float[] times;
    private final char[] ease;
    private final float[][] poses;

    public Clip(String name, boolean full, String... keys) {
        this.name = name;
        this.full = full;
        times = new float[keys.length];
        ease = new char[keys.length];
        poses = new float[keys.length][];
        for (int i = 0; i < keys.length; i++) {
            String k = keys[i];
            int bar = k.indexOf('|');
            String head = bar < 0 ? k : k.substring(0, bar);
            char last = head.charAt(head.length() - 1);
            if (Character.isLetter(last)) {
                ease[i] = last;
                head = head.substring(0, head.length() - 1);
            } else ease[i] = 's';
            times[i] = Float.parseFloat(head);
            poses[i] = Pose.parse(bar < 0 ? "" : k.substring(bar + 1));
            if (i > 0 && times[i] < times[i - 1]) throw new IllegalArgumentException(name + " : cles non triees");
        }
    }

    private static float ease(char e, float t) {
        return switch (e) {
            case 'l' -> t;
            case 'o' -> 1 - (1 - t) * (1 - t) * (1 - t);
            case 'i' -> t * t * t;
            default -> t * t * (3 - 2 * t);
        };
    }

    /** Pose a l'instant p (0..1). */
    public float[] eval(float p, float[] out) {
        if (p <= times[0]) return copy(poses[0], out);
        int n = times.length;
        if (p >= times[n - 1]) return copy(poses[n - 1], out);
        int i = 1;
        while (times[i] < p) i++;
        float span = times[i] - times[i - 1];
        float t = span <= 0 ? 1 : Mth.clamp((p - times[i - 1]) / span, 0, 1);
        return Pose.lerp(poses[i - 1], poses[i], ease(ease[i], t), out);
    }

    private static float[] copy(float[] src, float[] out) {
        System.arraycopy(src, 0, out, 0, Pose.N);
        return out;
    }
}
