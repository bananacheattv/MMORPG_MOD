package com.mmorpg.client.model.donjonmob;

import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.SubmitNodeCollector;
import org.joml.Quaternionf;

import java.util.HashMap;
import java.util.Map;

/**
 * Peintres des tirs et des zones des mobs de donjon, par style : chaque mob declare les siens (son client, ex.
 * {@code mine.MineMobsClient}). Les identifiants de style sont les constantes STYLE_* de la classe du mob.
 */
public final class MobFxStyles {
    /** Dessine un tir (repere centre sur le tir). */
    public interface ShotPainter {
        void paint(MobShotRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam);
    }

    /** Dessine une zone (repere centre sur la zone, au sol). */
    public interface HazardPainter {
        void paint(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam);
    }

    static final Map<Integer, ShotPainter> SHOTS = new HashMap<>();
    static final Map<Integer, HazardPainter> HAZARDS = new HashMap<>();

    private MobFxStyles() {
    }

    public static void shot(int style, ShotPainter p) {
        SHOTS.put(style, p);
    }

    public static void hazard(int style, HazardPainter p) {
        HAZARDS.put(style, p);
    }
}
