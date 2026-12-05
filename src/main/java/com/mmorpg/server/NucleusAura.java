package com.mmorpg.server;

import com.mmorpg.rpg.Buff;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;

/**
 * Aura visuelle des nucléus (appelée toutes les 4 ticks) : cercle lumineux aux pieds, de la couleur de l'attribut,
 * spirale montante, puis anneau à mi-corps et étincelles pour les meilleures qualités ; cercle d'or extérieur pour le Culte de Salem.
 */
public final class NucleusAura {
    private NucleusAura() {}

    /** Plusieurs nucléus d'un même attribut se cumulent : une seule aura, celle du plus fort. */
    static boolean strongest(com.mmorpg.rpg.PlayerData d, Buff b) {
        for (Buff o : d.buffs.values()) if (o != b && o.type.nucleus() && o.type.nucleusStat() == b.type.nucleusStat() && rank(o) > rank(b)) return false;
        return true;
    }

    private static double rank(Buff b) { return b.magnitude2 > 0 ? 99 : b.magnitude; }

    public static void tick(ServerPlayer p, Buff b, long now) {
        ServerLevel sl = p.level();
        int rgb = b.type.color & 0xFFFFFF;
        boolean salem = b.magnitude2 > 0;
        int tier = salem ? 4 : b.magnitude >= .12 ? 3 : b.magnitude >= .08 ? 2 : b.magnitude >= .06 ? 1 : 0;
        double x = p.getX(), y = p.getY(), z = p.getZ();
        double spin = now * 0.09 + b.type.nucleusStat().ordinal() * 1.3;
        // cercle au sol, decale par attribut pour que plusieurs auras se superposent sans se cacher
        double r = .75 + (b.type.nucleusStat().ordinal() % 4) * .07;
        int n = 10 + 2 * tier;
        for (int i = 0; i < n; i++) {
            double a = spin + i * Math.PI * 2 / n;
            sl.sendParticles(new DustParticleOptions(rgb, .8f + .1f * tier), x + Math.cos(a) * r, y + .06, z + Math.sin(a) * r, 1, 0, 0, 0, 0);
        }
        // spirale montante
        for (int k = 0; k < 2; k++) {
            double h = ((now / 4 + k * 5) % 10) / 10.0 * 2.1, a = spin * 3 + k * Math.PI;
            sl.sendParticles(new DustParticleOptions(rgb, .6f), x + Math.cos(a) * .5, y + h, z + Math.sin(a) * .5, 1, 0, 0, 0, 0);
        }
        if (tier >= 2) {                     // anneau incline a mi-corps
            for (int i = 0; i < 8; i++) {
                double a = -spin * 1.6 + i * Math.PI / 4;
                sl.sendParticles(new DustParticleOptions(rgb, .55f), x + Math.cos(a) * .95, y + 1.0 + Math.sin(a) * .25, z + Math.sin(a) * .95, 1, 0, 0, 0, 0);
            }
        }
        if (tier >= 3 && now % 8 == 0) sl.sendParticles(ParticleTypes.END_ROD, x, y + 1, z, 2, .45, .7, .45, .01);
        if (salem) {                         // cercle d'or exterieur + eclats
            for (int i = 0; i < 16; i++) {
                double a = -spin * .7 + i * Math.PI / 8;
                sl.sendParticles(new DustParticleOptions(0xF0BE46, 1.1f), x + Math.cos(a) * 1.35, y + .1 + (i % 2) * .08, z + Math.sin(a) * 1.35, 1, 0, 0, 0, 0);
            }
            if (now % 8 == 0) sl.sendParticles(ParticleTypes.WAX_ON, x, y + 1.1, z, 3, .7, .8, .7, .02);
        }
    }
}
