package com.mmorpg.client.anim;

import com.mmorpg.entity.CastAnim;

import java.util.EnumMap;
import java.util.Map;

/**
 * Bibliotheque des animations du joueur : une par competence (corps entier) et les enchainements d'attaque de base
 * par type d'arme. Arme dans la main droite, bouclier (Paladin) et main qui bande l'arc dans la gauche ; le miroir est
 * applique aux gauchers. Conventions des canaux : voir {@link Pose}.
 */
public final class BodyAnims {
    private BodyAnims() {
    }

    private static final Map<CastAnim, Clip> CAST = new EnumMap<>(CastAnim.class);

    private static void cast(CastAnim a, boolean full, String... keys) {
        CAST.put(a, new Clip(a.name(), full, keys));
    }

    static {
        // =================================================================== GUERRIER
        cast(CastAnim.POWER_STRIKE, true, "0|",
                "0.12|bx=.15 by=.2 rax=-.7 ray=.2 lax=-.5 rlx=-.15 llx=-.15",
                "0.33|bx=-.3 by=.45 rax=-3.0 ray=.2 raz=.15 lax=-2.75 lay=-.3 laz=-.1 rlx=.25 llx=-.45 hx=-.25",
                "0.45o|bx=.6 by=-.3 rax=-.5 ray=-.3 lax=-.7 lay=.4 rlx=.5 llx=-.65 hx=.2",
                "0.7|bx=.5 by=-.35 rax=-.35 ray=-.45 lax=-.55 lay=.45 rlx=.5 llx=-.65 hx=.15",
                "1|");
        cast(CastAnim.WAR_CRY, true, "0|",
                "0.2|bx=.4 rax=-.5 ray=-.5 raz=-.1 lax=-.5 lay=.5 laz=.1 hx=.35 rlz=.1 llz=-.1 shake=.3",
                "0.32o|bx=-.35 hx=-.55 rax=-2.55 raz=.85 lax=-2.55 laz=-.85 rlz=.25 llz=-.25 shake=1",
                "0.78|bx=-.3 hx=-.5 rax=-2.5 raz=.9 lax=-2.5 laz=-.9 rlz=.25 llz=-.25 shake=1",
                "1|");
        cast(CastAnim.WHIRLWIND, true, "0|",
                "0.2|bx=.3 by=.95 bz=-.05 rax=.45 ray=.5 raz=.55 lax=-1.0 lay=.7 rlz=.25 llz=-.25 llx=-.25 yaw=35",
                "0.27o|bx=.18 by=-.25 bz=.12 rax=-.15 ray=.4 raz=1.05 lax=-.15 lay=-.3 laz=-1.0 rlz=.3 llz=-.3 yaw=-10",
                "0.83l|bx=.18 by=-.25 bz=.12 rax=-.15 ray=.4 raz=1.05 lax=-.15 lay=-.3 laz=-1.0 rlz=.3 llz=-.3 yaw=-1080",
                "0.92|bx=.35 by=-.45 rax=-1.0 ray=-.6 raz=.3 lax=-.5 laz=-.5 rlz=.2 llz=-.2 rlx=.2 llx=-.3 yaw=-1095",
                "1|yaw=-1080");
        cast(CastAnim.CHARGE, true, "0|",
                "0.1|bx=.45 by=-.5 rax=.5 raz=.25 lax=-1.25 laz=-.2 hx=-.35 rlx=-.75 llx=.65 pitch=-8",
                "0.3|bx=.5 by=-.5 rax=.55 raz=.25 lax=-1.3 laz=-.2 hx=-.4 rlx=.7 llx=-.8 pitch=-10",
                "0.5|bx=.5 by=-.5 rax=.55 raz=.25 lax=-1.3 laz=-.2 hx=-.4 rlx=-.8 llx=.7 pitch=-10",
                "0.68|bx=.5 by=-.5 rax=.5 raz=.25 lax=-1.3 hx=-.4 rlx=.6 llx=-.7 pitch=-8",
                "0.82o|bx=.25 by=.35 rax=-1.65 ray=-.35 lax=-.4 laz=-.3 rlx=.45 llx=-.55",
                "1|");
        cast(CastAnim.RAGE, true, "0|",
                "0.22|bx=.55 hx=-.35 rax=-.85 ray=-.55 lax=-.85 lay=.55 rlz=.15 llz=-.15 rlx=.15 llx=-.2 shake=.8",
                "0.36o|bx=-.35 hx=-.6 rax=-.25 raz=.75 lax=-.25 laz=-.75 rlz=.25 llz=-.25 shake=1",
                "0.85|bx=-.3 hx=-.5 rax=-.3 raz=.7 lax=-.3 laz=-.7 rlz=.25 llz=-.25 shake=.6",
                "1|");
        // 30 ticks : envol a 4, plongeon a 16 (vitesse posee par le serveur), impact a 22
        cast(CastAnim.DIVINE_FURY, true, "0|",
                "0.08|bx=.4 rax=.5 lax=.5 rlx=-.35 llx=-.35 hx=-.3",
                "0.18o|bx=-.2 hx=-.3 rax=-3.0 ray=.2 lax=-2.95 lay=-.2 rlx=.35 llx=.3 air=1",
                "0.45|bx=-.35 hx=-.35 rax=-3.1 ray=.15 lax=-3.0 lay=-.15 rlx=-1.2 llx=-.85 air=1 pitch=12",
                "0.62|bx=.35 hx=-.1 rax=-1.6 lax=-1.6 rlx=-.5 llx=.2 air=1 pitch=-22",
                "0.74o|bx=.75 hx=.15 rax=-.25 ray=-.2 lax=-.35 lay=.25 rlx=-.7 llx=.5 rlz=.2 llz=-.2",
                "0.88|bx=.65 hx=.1 rax=-.25 ray=-.2 lax=-.35 lay=.25 rlx=-.7 llx=.5 rlz=.2 llz=-.2",
                "1|");
        cast(CastAnim.FRAGILE_STRIKE, true, "0|",
                "0.25|by=.6 bx=-.1 rax=-2.6 ray=.6 raz=.5 lax=-.6 laz=-.2 rlx=.15 llx=-.25",
                "0.45o|by=-.6 bx=.4 rax=-.6 ray=-.8 raz=-.1 lax=-.2 laz=-.4 rlx=.4 llx=-.55",
                "0.75|by=-.5 bx=.35 rax=-.5 ray=-.8 lax=-.2 laz=-.4 rlx=.4 llx=-.55",
                "1|");
        cast(CastAnim.EXECUTION, true, "0|",
                "0.15|bx=.3 rax=-.4 lax=-.4 rlx=-.3 llx=-.3",
                "0.35|bx=-.4 hx=-.25 rax=-3.1 ray=.1 lax=-3.0 lay=-.1 up=.25 rlx=-.35 llx=.25 air=1",
                "0.48o|bx=.75 hx=.2 rax=-.3 lax=-.4 lay=.3 rlx=-.65 llx=.6 rlz=.12 llz=-.12",
                "0.78|bx=.65 hx=.15 rax=-.3 lax=-.4 lay=.3 rlx=-.65 llx=.6 rlz=.12 llz=-.12",
                "1|");
        cast(CastAnim.SPIN_SLASH, true, "0|",
                "0.15|bx=.25 by=.85 rax=.45 ray=.5 raz=.55 lax=-1.0 lay=.7 rlz=.22 llz=-.22 yaw=30",
                "0.22o|bx=.15 by=-.2 bz=.1 rax=-.15 ray=.4 raz=1.05 lax=-.15 lay=-.3 laz=-1.0 rlz=.28 llz=-.28 yaw=-10",
                "0.6l|bx=.15 by=-.2 bz=.1 rax=-.15 ray=.4 raz=1.05 lax=-.15 lay=-.3 laz=-1.0 rlz=.28 llz=-.28 yaw=-360",
                "0.75|bx=.35 by=-.45 rax=-.9 ray=-.6 raz=.3 lax=-.5 laz=-.5 rlz=.2 llz=-.2 rlx=.2 llx=-.3 yaw=-370",
                "1|yaw=-360");
        cast(CastAnim.SECOND_WIND, true, "0|",
                "0.3|bx=-.25 hx=-.5 rax=-.55 raz=.75 lax=-.55 laz=-.75 up=.04 rlz=.08 llz=-.08",
                "0.8|bx=-.2 hx=-.4 rax=-.5 raz=.7 lax=-.5 laz=-.7 up=.03 rlz=.08 llz=-.08",
                "1|");
        // =================================================================== MAGE
        cast(CastAnim.FIREBALL, true, "0|",
                "0.3|by=.65 bx=-.1 lax=-.7 lay=.95 laz=-.2 rax=-.45 raz=.3 rlx=.2 llx=-.3 hx=.05",
                "0.45o|by=-.6 bx=.3 lax=-1.6 laim=1 lay=-.1 rax=.35 raz=.4 rlx=.35 llx=-.5",
                "0.75|by=-.5 bx=.25 lax=-1.5 laim=1 rax=.3 raz=.4 rlx=.35 llx=-.5",
                "1|");
        cast(CastAnim.FROST_NOVA, true, "0|",
                "0.3|bx=-.1 rax=-.95 ray=-.55 lax=-.95 lay=.55 raz=-.1 laz=.1",
                "0.45o|bx=.25 rax=-1.6 ray=-.15 lax=-1.6 lay=.15 raim=1 laim=1 rlx=.3 llx=-.45",
                "0.8|bx=.2 rax=-1.55 ray=-.15 lax=-1.55 lay=.15 raim=1 laim=1 rlx=.3 llx=-.45 shake=.3",
                "1|");
        cast(CastAnim.CHAIN_LIGHTNING, true, "0|",
                "0.25|by=.4 rax=-2.5 raz=.45 lax=-1.0 laz=-.4 rlx=.15 llx=-.2",
                "0.42o|by=-.3 bx=.2 rax=-1.6 raim=1 lax=-2.7 laz=-.5 rlx=.25 llx=-.4 shake=.6",
                "0.82|by=-.25 bx=.15 rax=-1.55 raim=1 lax=-2.6 laz=-.5 rlx=.25 llx=-.4 shake=.6",
                "1|");
        cast(CastAnim.BLINK, true, "0|",
                "0.35|bx=.45 rax=-.85 ray=-.7 lax=-.85 lay=.7 rlx=-.35 llx=-.35 hx=.2",
                "0.55o|bx=-.25 hx=-.3 rax=-.4 raz=1.3 lax=-.4 laz=-1.3 rlz=.25 llz=-.25 up=.15 air=.5",
                "1|");
        cast(CastAnim.MANA_SHIELD, true, "0|",
                "0.3|bx=-.15 hx=-.4 rax=-2.9 ray=-.3 lax=-2.9 lay=.3",
                "0.6o|bx=.1 rax=-.6 raz=1.2 lax=-.6 laz=-1.2 rlz=.15 llz=-.15",
                "0.85|bx=.1 rax=-.6 raz=1.15 lax=-.6 laz=-1.15 rlz=.15 llz=-.15",
                "1|");
        cast(CastAnim.METEOR, true, "0|",
                "0.15|bx=.3 rax=-.4 lax=-.4 rlx=-.2 llx=-.2",
                "0.42|bx=-.4 hx=-.6 rax=-3.0 ray=.1 lax=-3.0 lay=-.1 rlz=.15 llz=-.15 up=.12 air=.4 shake=.4",
                "0.6|bx=-.42 hx=-.6 rax=-3.05 ray=.1 lax=-3.05 lay=-.1 rlz=.15 llz=-.15 up=.15 air=.4 shake=1",
                "0.74o|bx=.35 hx=.15 rax=-1.3 raim=1 lax=-1.3 laim=1 rlx=.35 llx=-.5",
                "0.9|bx=.3 rax=-1.25 raim=1 lax=-1.25 laim=1 rlx=.35 llx=-.5",
                "1|");
        cast(CastAnim.SPEAR_THROW, true, "0|",
                "0.35|by=.7 bx=-.2 rax=-2.6 ray=.5 raz=.3 lax=-1.25 lay=-.4 rlx=.3 llx=-.4",
                "0.5o|by=-.55 bx=.35 rax=-1.4 raim=1 lax=.2 laz=-.3 rlx=.1 llx=-.55",
                "0.8|by=-.45 bx=.3 rax=-1.3 raim=1 lax=.15 laz=-.3 rlx=.1 llx=-.55",
                "1|");
        cast(CastAnim.DRAGON_BREATH, true, "0|",
                "0.25|bx=-.35 hx=-.4 rax=-.35 raz=.55 lax=-.35 laz=-.55",
                "0.4o|bx=.35 hx=.1 rax=-1.5 ray=-.25 lax=-1.5 lay=.25 raim=.8 laim=.8 rlx=.35 llx=-.45 rlz=.1 llz=-.1 shake=1",
                "0.85|bx=.3 hx=.1 rax=-1.45 ray=-.25 lax=-1.45 lay=.25 raim=.8 laim=.8 rlx=.35 llx=-.45 rlz=.1 llz=-.1 shake=1",
                "1|");
        cast(CastAnim.IMPLOSION, true, "0|",
                "0.3|by=-.3 bx=.2 rax=-1.7 raim=1 lax=-.6 laz=-.2 rlx=.2 llx=-.4",
                "0.55o|by=.5 bx=-.25 rax=-.7 ray=.6 raz=.1 lax=-1.4 laz=-.6 rlx=.3 llx=-.2 shake=.4",
                "0.85|by=.45 bx=-.2 rax=-.7 ray=.6 lax=-1.35 laz=-.6 rlx=.3 llx=-.2",
                "1|");
        String sit = "rlx=-1.45 rly=.35 rlz=.08 llx=-1.45 lly=-.35 llz=-.08 up=-.55 air=1 rax=-.75 raz=.2 lax=-.75 laz=-.2 bx=.08 hx=.25";
        cast(CastAnim.MEDITATE, true, "0|", "0.15|" + sit, "0.85|" + sit, "1|");
        // =================================================================== ARCHER (arc dans la main droite)
        cast(CastAnim.SUMMON, true, "0|",
                "0.28|rlx=-1.25 llx=.85 bx=.35 rax=-.3 raz=.1 lax=-.8 laz=-.2 hx=.2",
                "0.52o|bx=-.3 hx=-.45 rax=-2.9 raz=.3 lax=-.5 laz=-.5 rlz=.15 llz=-.15 shake=.5",
                "0.85|bx=-.25 hx=-.4 rax=-2.85 raz=.3 lax=-.5 laz=-.5 rlz=.15 llz=-.15",
                "1|");
        cast(CastAnim.ARROW_RAIN, true, "0|",
                "0.32|by=-.4 bx=-.45 hx=-.9 rax=-2.7 ray=-.1 lax=-2.5 lay=.5 rlz=.2 llz=-.2 rlx=-.15 shake=.3",
                "0.5o|by=-.4 bx=-.4 hx=-.85 rax=-2.75 ray=-.1 lax=-2.0 laz=-.85 rlz=.2 llz=-.2 rlx=-.15",
                "0.8|by=-.35 bx=-.35 hx=-.8 rax=-2.7 lax=-1.9 laz=-.8 rlz=.2 llz=-.2 rlx=-.15",
                "1|");
        cast(CastAnim.BACKFLIP, true, "0|",
                "0.1|bx=.35 rax=.5 lax=.5 rlx=-.3 llx=-.3",
                "0.2o|bx=.1 rax=-2.6 lax=-2.6 air=1 pitch=40 up=.3",
                "0.45|bx=.45 rax=-1.0 lax=-1.0 rlx=-1.4 llx=-1.4 air=1 pitch=180 up=.6",
                "0.72|bx=.3 rax=-1.2 lax=-1.2 rlx=-.6 llx=-.5 air=1 pitch=330 up=.25",
                "0.85o|bx=.35 rax=-.4 raz=.55 lax=-.4 laz=-.55 rlx=-.3 llx=.35 pitch=360",
                "1|pitch=360");
        cast(CastAnim.CHARGED_SHOT, true, "0|",
                "0.45|by=-.55 bx=-.1 rax=-1.57 raim=1 lax=-1.57 laim=1 lay=.75 rlz=.2 llz=-.2 rlx=-.3 llx=.15 shake=.7",
                "0.55o|by=-.5 bx=-.25 rax=-1.85 raim=1 lax=-1.1 lay=.2 laz=-.9 rlz=.2 llz=-.2 rlx=-.3 llx=.15",
                "0.85|by=-.45 bx=-.2 rax=-1.75 raim=1 lax=-1.0 laz=-.85 rlz=.2 llz=-.2 rlx=-.3 llx=.15",
                "1|");
        cast(CastAnim.FAN_SHOT, true, "0|",
                "0.25|by=-.9 rax=-1.57 raim=1 ray=.55 lax=-1.57 laim=1 lay=1.1 rlz=.2 llz=-.2",
                "0.7l|by=-.2 rax=-1.57 raim=1 ray=-.55 lax=-1.57 laim=1 lay=0 rlz=.2 llz=-.2",
                "0.78o|by=-.2 rax=-1.6 raim=1 ray=-.55 lax=-1.0 laz=-.8 rlz=.2 llz=-.2",
                "1|");
        cast(CastAnim.STORM, true, "0|",
                "0.25|up=.45 air=1 bx=-.3 hx=-.7 rax=-2.8 raz=.3 lax=-2.75 laz=-.35 rlx=.15 llx=.3 shake=.4",
                "0.85|up=.5 air=1 bx=-.32 hx=-.7 rax=-2.85 raz=.3 lax=-2.8 laz=-.35 rlx=.2 llx=.35 shake=.5",
                "1|");
        cast(CastAnim.QUICK_SHOT, false, "0|",
                "0.38|by=-.5 rax=-1.57 raim=1 lax=-1.57 laim=1 lay=.6",
                "0.52o|by=-.45 bx=-.1 rax=-1.7 raim=1 lax=-1.15 laz=-.75",
                "1|");
        cast(CastAnim.RECOIL_SHOT, true, "0|",
                "0.35|by=-.5 rax=-1.57 raim=1 lax=-1.57 laim=1 lay=.6 rlz=.12 llz=-.12",
                "0.48o|by=-.4 bx=-.35 rax=-1.9 raim=1 lax=-1.1 laz=-.8 rlx=-.45 llx=.3 pitch=10 up=.2 air=1",
                "0.75|by=-.3 bx=-.1 rax=-1.6 raim=1 lax=-.8 laz=-.6 rlx=-.2 llx=.25",
                "1|");
        cast(CastAnim.DODGE, true, "0|",
                "0.15o|bx=.5 hx=-.4 rlx=-.65 llx=.55 rax=-.85 raz=.45 lax=-.85 laz=-.45 pitch=-10",
                "0.7|bx=.45 hx=-.35 rlx=-.6 llx=.5 rax=-.8 raz=.45 lax=-.8 laz=-.45 pitch=-8",
                "1|");
        cast(CastAnim.LIGHT_STEP, true, "0|",
                "0.2|bx=.25 rax=.3 lax=.3",
                "0.45o|up=.35 air=1 rlx=-.45 llx=.3 rax=-.65 raz=.4 lax=.3 laz=-.3 bx=-.05",
                "0.7|bx=.15 rlx=-.15 llx=.15 rax=-.3 lax=-.1",
                "1|");
        // =================================================================== PALADIN (marteau a droite, bouclier a gauche)
        cast(CastAnim.SHIELD_BASH, true, "0|",
                "0.3|by=-.45 lax=-.8 lay=.35 rax=-.5 raz=.2 rlx=.15 llx=-.15",
                "0.45o|by=.6 bx=.3 lax=-1.6 laim=1 lay=-.15 rax=.2 raz=.3 rlx=.35 llx=-.6",
                "0.75|by=.5 bx=.25 lax=-1.5 laim=1 rax=.2 raz=.3 rlx=.35 llx=-.6",
                "1|");
        cast(CastAnim.TAUNT, true, "0|",
                "0.18|lax=-1.25 lay=.6 rax=-2.4 ray=-.2 by=.15 hx=-.1",
                "0.28o|lax=-1.25 lay=.6 rax=-1.2 ray=-.5 by=-.1 shake=.4",
                "0.4|lax=-1.25 lay=.6 rax=-2.4 ray=-.2 by=.15",
                "0.5o|lax=-1.25 lay=.6 rax=-1.2 ray=-.5 by=-.1 shake=.4",
                "0.66o|bx=-.3 hx=-.45 rax=-.6 raz=1.0 lax=-.6 laz=-1.0 rlz=.22 llz=-.22 shake=.5",
                "0.88|bx=-.25 hx=-.4 rax=-.6 raz=.95 lax=-.6 laz=-.95 rlz=.22 llz=-.22",
                "1|");
        cast(CastAnim.FORTRESS, true, "0|",
                "0.4o|bx=.3 hx=-.2 lax=-1.5 lay=.45 rax=-.45 raz=.25 rlz=.3 llz=-.3 rlx=.15 llx=-.3",
                "0.85|bx=.3 hx=-.2 lax=-1.5 lay=.45 rax=-.45 raz=.25 rlz=.3 llz=-.3 rlx=.15 llx=-.3",
                "1|");
        // 18 ticks : saut en vrille marteau leve, impact a 7
        cast(CastAnim.GROUND_SLAM, true, "0|",
                "0.1|bx=.35 rax=.3 lax=.3 rlx=-.3 llx=-.3",
                "0.2o|bx=-.2 hx=-.2 rax=-3.0 lax=-2.8 lay=-.2 rlx=-.45 llx=.2 up=.5 air=1 yaw=-60",
                "0.36l|bx=-.15 rax=-2.9 lax=-2.7 rlx=-.45 llx=.2 up=.25 air=1 yaw=-330",
                "0.41o|bx=.7 hx=.2 rax=-.4 ray=-.2 lax=-.6 lay=.3 rlx=-.6 llx=.55 rlz=.15 llz=-.15 yaw=-360",
                "0.7|bx=.6 hx=.15 rax=-.4 ray=-.2 lax=-.6 lay=.3 rlx=-.6 llx=.55 rlz=.15 llz=-.15 yaw=-360",
                "1|yaw=-360");
        cast(CastAnim.HOLY_AURA, true, "0|",
                "0.3|rlx=-1.2 llx=.8 bx=.3 hx=.45 rax=-.95 lax=-.5 laz=-.15",
                "0.58o|bx=-.25 hx=-.5 rax=-2.2 raz=.6 lax=-2.2 laz=-.6 up=.1 rlz=.1 llz=-.1",
                "0.85|bx=-.2 hx=-.45 rax=-2.15 raz=.6 lax=-2.15 laz=-.6 up=.08 rlz=.1 llz=-.1",
                "1|");
        cast(CastAnim.TITAN, true, "0|",
                "0.3|bx=-.2 hx=-.4 rax=-.25 raz=2.2 lax=-.25 laz=-2.2 rlz=.25 llz=-.25 shake=1",
                "0.42|bx=-.25 hx=-.45 rax=-.3 raz=2.3 lax=-.3 laz=-2.3 rlz=.25 llz=-.25 shake=1",
                "0.58o|bx=.55 hx=.1 lax=-.9 lay=-.1 rax=-.5 raz=.15 rlx=-.5 llx=.45",
                "0.85|bx=.5 lax=-.9 rax=-.5 raz=.15 rlx=-.5 llx=.45",
                "1|");
        cast(CastAnim.HOOK, true, "0|",
                "0.3o|by=-.4 bx=.25 rax=-1.6 raim=1 lax=-.4 laz=-.2 llx=-.4 rlx=.2",
                "0.6o|by=.5 bx=-.3 rax=-.3 ray=.5 lax=-.9 lay=.4 rlx=-.2 llx=.35",
                "0.85|by=.4 bx=-.2 rax=-.3 ray=.4 lax=-.9 lay=.4 rlx=-.15 llx=.3",
                "1|");
        // 16 ticks : un tour marteau tendu, ecrasement a 9
        cast(CastAnim.SPIN_SLAM, true, "0|",
                "0.15|bx=.25 by=.85 rax=.45 ray=.5 raz=.55 lax=-1.0 lay=.4 rlz=.22 llz=-.22 yaw=30",
                "0.2o|bx=.15 by=-.2 bz=.1 rax=-.15 ray=.4 raz=1.05 lax=-1.0 lay=.45 rlz=.28 llz=-.28 yaw=-10",
                "0.45l|bx=-.1 by=-.1 rax=-2.6 ray=.3 raz=.4 lax=-1.0 lay=.45 rlz=.25 llz=-.25 yaw=-330",
                "0.56o|bx=.65 hx=.2 rax=-.4 ray=-.2 lax=-.9 lay=.5 rlx=-.5 llx=.5 rlz=.12 llz=-.12 yaw=-360",
                "0.8|bx=.55 hx=.15 rax=-.4 ray=-.2 lax=-.9 lay=.5 rlx=-.5 llx=.5 rlz=.12 llz=-.12 yaw=-360",
                "1|yaw=-360");
        cast(CastAnim.SHIELD_RAISE, true, "0|",
                "0.35o|lax=-2.9 laz=-.15 rax=-.6 raz=.4 hx=-.45 bx=-.15 rlz=.15 llz=-.15",
                "0.85|lax=-2.85 laz=-.15 rax=-.6 raz=.4 hx=-.4 bx=-.12 rlz=.15 llz=-.15",
                "1|");
        cast(CastAnim.BLESSING, true, "0|",
                "0.35o|rax=-2.85 raz=.2 lax=-1.0 laz=-.8 hx=-.5 bx=-.2 rlz=.1 llz=-.1",
                "0.85|rax=-2.8 raz=.2 lax=-1.0 laz=-.8 hx=-.45 bx=-.18 rlz=.1 llz=-.1",
                "1|");
        // anciennes animations generiques
        CAST.put(CastAnim.RAISE, CAST.get(CastAnim.SPEAR_THROW));
        CAST.put(CastAnim.CHANNEL, CAST.get(CastAnim.FROST_NOVA));
        CAST.put(CastAnim.AIM, CAST.get(CastAnim.QUICK_SHOT));
        CAST.put(CastAnim.SPIN, CAST.get(CastAnim.SPIN_SLASH));
        CAST.put(CastAnim.BASH, CAST.get(CastAnim.FRAGILE_STRIKE));
        CAST.put(CastAnim.SLAM, CAST.get(CastAnim.POWER_STRIKE));
        CAST.put(CastAnim.LEAP, CAST.get(CastAnim.WAR_CRY));
        CAST.put(CastAnim.SHIELD, CAST.get(CastAnim.SHIELD_BASH));
        for (CastAnim a : CastAnim.values()) if (!CAST.containsKey(a)) throw new IllegalStateException("animation manquante : " + a);
    }

    public static Clip cast(CastAnim a) {
        return CAST.get(a);
    }

    // =================================================================== ATTAQUES DE BASE (progression du coup 0..1)
    public enum Weapon { NONE, SWORD, AXE, HAMMER, STAFF, BOW, OTHER }

    private static Clip atk(String name, String... keys) {
        return new Clip(name, true, keys);
    }

    private static final Clip[] SWORD = {
            atk("epee_1",
                    "0|by=.55 bx=-.05 rax=-1.45 ray=1.25 raz=.5 lax=-.3 laz=-.2 rlx=.2 llx=-.2",
                    "0.4o|by=-.6 bx=.2 rax=-1.5 ray=-1.0 raz=.1 lax=-.1 laz=-.35 rlx=.3 llx=-.4",
                    "0.7|by=-.5 bx=.15 rax=-1.2 ray=-1.1 lax=-.1 laz=-.3 rlx=.3 llx=-.4",
                    "1|rax=-.3"),
            atk("epee_2",
                    "0|by=-.5 rax=-.9 ray=-1.0 raz=-.1 lax=-.2 laz=-.3 rlx=.25 llx=-.3",
                    "0.4o|by=.55 bx=.1 rax=-2.3 ray=.9 raz=.4 lax=-.5 laz=-.4 rlx=.2 llx=-.35 hx=-.05",
                    "0.7|by=.45 rax=-2.0 ray=.8 raz=.4 rlx=.2 llx=-.35",
                    "1|rax=-.3"),
            atk("epee_3",
                    "0|bx=-.25 by=.15 rax=-2.9 ray=.15 lax=-2.6 lay=-.25 rlx=.1 llx=-.3 hx=-.15",
                    "0.42o|bx=.5 by=-.1 rax=-.6 ray=-.1 lax=-.75 lay=.35 rlx=.4 llx=-.55 hx=.15",
                    "0.7|bx=.4 rax=-.5 lax=-.6 lay=.35 rlx=.4 llx=-.55",
                    "1|rax=-.3")};
    private static final Clip[] AXE = {
            atk("hache_1",
                    "0|by=.5 bx=-.15 rax=-2.7 ray=.7 raz=.5 lax=-.5 laz=-.3 rlx=.2 llx=-.3",
                    "0.42o|by=-.5 bx=.45 rax=-.5 ray=-.7 raz=-.1 lax=-.2 laz=-.4 rlx=.35 llx=-.5",
                    "0.72|by=-.45 bx=.4 rax=-.45 ray=-.75 rlx=.35 llx=-.5",
                    "1|rax=-.3"),
            atk("hache_2",
                    "0|by=.7 bx=.05 rax=-1.4 ray=1.3 raz=.6 lax=-.4 laz=-.25 rlz=.12 llz=-.12",
                    "0.42o|by=-.7 bx=.3 rax=-1.45 ray=-1.05 raz=.1 lax=-.15 laz=-.4 rlz=.12 llz=-.12 rlx=.3 llx=-.4",
                    "0.72|by=-.6 bx=.25 rax=-1.2 ray=-1.1 rlz=.12 llz=-.12 rlx=.3 llx=-.4",
                    "1|rax=-.3"),
            SWORD[2]};
    private static final Clip[] HAMMER = {
            atk("marteau_1",
                    "0|bx=-.2 by=.4 rax=-2.9 ray=.3 raz=.2 lax=-1.0 lay=.45 rlx=.15 llx=-.35 hx=-.1",
                    "0.45o|bx=.55 by=-.25 rax=-.55 ray=-.15 lax=-.9 lay=.5 rlx=.35 llx=-.55 hx=.15",
                    "0.72|bx=.45 by=-.2 rax=-.5 lax=-.9 lay=.5 rlx=.35 llx=-.55",
                    "1|rax=-.3 lax=-.4 lay=.2"),
            atk("marteau_2",
                    "0|by=.7 rax=-1.3 ray=1.3 raz=.6 lax=-1.1 lay=.45 rlz=.15 llz=-.15",
                    "0.42o|by=-.55 bx=.2 rax=-1.4 ray=-.9 lax=-.9 lay=.4 rlz=.15 llz=-.15 rlx=.25 llx=-.3",
                    "0.72|by=-.5 bx=.15 rax=-1.2 ray=-1.0 lax=-.9 lay=.4 rlz=.15 llz=-.15",
                    "1|rax=-.3 lax=-.4 lay=.2")};
    private static final Clip[] STAFF = {
            atk("baton_1",
                    "0|by=.4 bx=-.1 rax=-.7 ray=.4 raz=.2 lax=-.4 laz=-.2 rlx=.15 llx=-.2",
                    "0.35o|by=-.35 bx=.25 rax=-1.6 raim=1 ray=-.1 lax=.25 laz=-.35 rlx=.3 llx=-.45",
                    "0.7|by=-.3 bx=.2 rax=-1.5 raim=1 lax=.2 laz=-.3 rlx=.3 llx=-.45",
                    "1|rax=-.3"),
            atk("baton_2",
                    "0|by=-.45 rax=-1.0 ray=-.9 lax=-.3 laz=-.3 llx=-.25 rlx=.15",
                    "0.38o|by=.4 bx=.15 rax=-1.3 ray=.9 raz=.5 lax=-1.55 laim=1 lay=.1 llx=-.35 rlx=.25",
                    "0.7|by=.35 rax=-1.2 ray=.8 raz=.5 lax=-1.5 laim=1 llx=-.35 rlx=.25",
                    "1|rax=-.3")};
    private static final Clip[] PUNCH = {
            atk("poing_1",
                    "0|by=.35 rax=-.6 ray=.3 lax=-.8 lay=.3",
                    "0.35o|by=-.35 bx=.15 rax=-1.55 raim=1 lax=-.6 lay=.4 rlx=.15 llx=-.25",
                    "1|"),
            atk("poing_2",
                    "0|by=-.35 lax=-.6 lay=-.3 rax=-.8 ray=-.3",
                    "0.35o|by=.35 bx=.15 lax=-1.55 laim=1 rax=-.6 ray=-.4 rlx=-.25 llx=.15",
                    "1|")};
    private static final Clip[] TOOL = {
            atk("outil",
                    "0|rax=-.6 by=.1",
                    "0.35o|by=.25 bx=-.05 rax=-2.1 raim=.5",
                    "0.7o|by=-.15 bx=.1 rax=-.6 raim=.5",
                    "1|rax=-.3")};

    /** Coup de base pour cette arme ; combo = rang du coup dans l'enchainement. */
    public static Clip attack(Weapon w, int combo) {
        Clip[] set = switch (w) {
            case SWORD -> SWORD;
            case AXE -> AXE;
            case HAMMER -> HAMMER;
            case STAFF -> STAFF;
            case NONE -> PUNCH;
            default -> TOOL;
        };
        return set[Math.floorMod(combo, set.length)];
    }
}
