package com.mmorpg.network;

import com.mmorpg.MMORPG;
import io.netty.buffer.ByteBuf;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;

/** Demande au client d'ouvrir un ecran (choix de classe, forge, teleporteur...). */
public record S2COpenScreen(int screen, CompoundTag extra) implements CustomPacketPayload {
    public static final int CLASS_SELECT = 0;
    /** Etat de l'atelier d'architecte (pas d'ecran) : selection, presse-papiers, historique, message. */
    public static final int ARCHITECT_STATE = 92;
    public static final int FORGE = 1;
    public static final int TELEPORTER = 2;
    public static final int TELEPORTER_SETUP = 3;
    public static final int QUEST_GIVER = 4;
    public static final int SHOP = 5;
    public static final int QUEST_EDITOR = 6;
    public static final int LUCKY_BLOCK = 7;
    public static final int LUCKY_RESULT = 8;
    public static final int LOOT_EDITOR = 9;
    public static final int CRATE = 10;
    /** Resultat d'ouverture d'une caisse (reste dans l'interface de la caisse). */
    public static final int CRATE_RESULT = 44;
    /** Dialogue d'un Maitre de classe / de l'epreuve. */
    public static final int CLASS_MASTER = 11;
    /** Lancement de la cinematique d'arrivee (definition JSON et origine du hub). */
    public static final int CINEMATIC = 12;
    /** Etat de l'essai de classe (pas d'ecran) : actif, classe, niveau. */
    public static final int TRIAL_STATE = 13;
    public static final int DUNGEON_MASTER = 14;
    /** Fiche d'entree d'un donjon, au passage de son arche. */
    public static final int DUNGEON_PORTAL = 96;
    /** Menu du Maitre des mines (etages, niveaux, minerais). */
    public static final int MINE_MASTER = 15;
    /** Presse de compression (minerais compresses). */
    public static final int COMPRESSOR = 16;
    /** Banque d'Aeloria (solde et coffre) et hotel des ventes. */
    public static final int BANK = 17;
    public static final int AUCTION = 18;
    /** Pancarte des quetes hebdomadaires. */
    public static final int WEEKLY = 32;
    /** Gestion complete d'un joueur par un operateur (/adminjoueurs). */
    public static final int ADMIN_PLAYERS = 34;
    /** Interrupteurs des fonctionnalites (/fonctionnalites). */
    public static final int ADMIN_FEATURES = 35;
    /** Proposition automatique de quete (fenetre « Accepter la quete »). */
    public static final int QUEST_OFFER = 36;
    /** Scene cinematique de l'histoire principale (StoryBook). */
    public static final int STORY_SCENE = 61;
    /** Invitation à rejoindre le boss de guilde lancé (Accepter / Refuser). */
    public static final int GUILD_RAID_INVITE = 37;
    /** Reglage du niveau d'un bloc de lumiere invisible. */
    public static final int LIGHT_BLOCK = 38;
    /** Menu du donjon de setup (enregistrer le modele, butins des coffres). */
    public static final int DUNGEON_SETUP = 39;
    /** Selection de personnage a la connexion. */
    public static final int CHARACTERS = 40;
    /** Carte du donjon (salles découvertes, clés, chrono). */
    public static final int DUNGEON_MAP = 70;
    /** Panneau de moderation complet (/moderation). */
    public static final int MODERATION = 80;
    /** Liste d'amis avec statuts (/amis). */
    public static final int FRIENDS = 41;
    public static final int PORTAL_TOOL = 43;
    /** Creation des zones de chasse avec la baguette de zone (clic droit dans le vide, deux coins choisis). */
    public static final int HUNT_ZONE_TOOL = 45;
    /** Compte à rebours de photo de groupe (pas d'écran). */
    public static final int PHOTO = 42;
    /** Boite aux lettres (courrier) et nombre de lettres en attente (drapeau des boites, pas d'ecran). */
    public static final int MAIL = 90, MAIL_STATE = 91;
    public static final int SPAWN_EDITOR = 19;
    public static final int ADVENTURE_SUMMARY = 20;
    public static final int MERCHANT_EDITOR = 21;
    public static final int ALCHEMY=95;
    public static final int PREMIUM_STORE=28,ARENA_HUD=29,ARENA_RESULTS=30,PVP_STORE=31,TRADE=33;
    public static final int GUILD=22,ARENA=23,ARENA_READY=24,HUB_TUTORIAL=25,ARMOR_STAND_EDITOR=26,HUB_GUIDE=27;

    public static final Type<S2COpenScreen> TYPE = new Type<>(MMORPG.id("open_screen"));
    public static final StreamCodec<ByteBuf, S2COpenScreen> CODEC = StreamCodec.composite(
            ByteBufCodecs.VAR_INT, S2COpenScreen::screen,
            ByteBufCodecs.COMPOUND_TAG, S2COpenScreen::extra,
            S2COpenScreen::new);

    public static S2COpenScreen classSelect() {
        return new S2COpenScreen(CLASS_SELECT, new CompoundTag());
    }

    public static S2COpenScreen compressor(BlockPos pos) {
        CompoundTag t = new CompoundTag();
        t.putLong("pos", pos.asLong());
        return new S2COpenScreen(COMPRESSOR, t);
    }

    public static S2COpenScreen forge(BlockPos pos) {
        CompoundTag t = new CompoundTag();
        t.putLong("pos", pos.asLong());
        return new S2COpenScreen(FORGE, t);
    }

    @Override
    public Type<? extends CustomPacketPayload> type() {
        return TYPE;
    }
}
