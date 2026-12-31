package com.mmorpg.hub;

/** Repliques des cinq guides de la citadelle : guide, page, puis titre et paragraphes. Donnees pures, doublees par les voix. */
public final class HubGuideLines {
    /** Noms des guides, dans l'ordre des pages. */
    public static final String[] NAMES = {"Sélène · Archiviste", "Kaël · Éclaireur", "Borin · Maître artisan", "Élyra · Gardienne des guildes", "Néria · Capitaine"};

    private HubGuideLines() {
    }

    /** Partie parlee d'une page : ses paragraphes, sans le titre. */
    public static String spoken(int guide, int page) {
        String[] t = PAGES[guide][page];
        return String.join(" ", java.util.Arrays.copyOfRange(t, 1, t.length));
    }

    public static final String[][][] PAGES = {
        {{"Une nouvelle histoire","Bienvenue à la Citadelle ! Je suis Sélène, l’archiviste. Ici commence ta route vers le niveau 100.","Tu progresseras avec les quêtes, les boss, la forge et tes compagnons."},{"Trouve ta voie","Les quatre Maîtres de classe t’attendent dans leurs pavillons : Guerrier, Mage, Archer et Paladin.","Essaie leurs compétences avant de confirmer ton choix. Tu recevras un équipement de niveau 1."}},
        {{"L’aventure se prépare","Je suis Kaël. Une classe choisie, traverse le portail du spawn pour rejoindre les ateliers et les marchands.","Dans les mines, cherche les minerais. Dans les plaines, chasse et récolte. Les donjons abritent les boss."},{"Pars avec ton groupe","Les portails physiques donnent accès aux mines, plaines et donjons.","En groupe, seul le meneur lance le départ. Les membres prêts le suivent ; à la sortie, consulte ton résumé de gains."}},
        {{"Une arme se mérite","Borin, maître artisan. Les boss et les quêtes donnent les parchemins des équipements que tu veux fabriquer.","Apprends le parchemin correspondant, réunis les matériaux, puis utilise la forge arcanique."},{"Entretiens tes outils","Dans Amélioration, applique les runes d’Abondance, Prospection, Célérité et Ténacité.","Chaque rune possède cinq rangs. Les prix et les effets sont visibles avant de dépenser ton or."}},
        {{"Des racines communes","Je suis Élyra. Une guilde réunit des membres, une banque d’or et une progression commune jusqu’au niveau 10.","Chaque passage demande de l’XP, un gardien d’Yggdrasil vaincu et 10 000 or de guilde."},{"Unis face aux gardiens","Les buffs profitent à tous les membres : 1 000 or par buff pendant une heure.","Un gardien vaincu peut être rejoué après six heures. Les groupes servent aux expéditions. Je gère la fondation des guildes et les invitations ; tout le reste se fait dans le hall de ta guilde."}},
        {{"L’épreuve des équipes","Capitaine Néria. L’arène de feu accueille deux équipes de cinq ; les dunes, deux équipes de trois.","Tu affrontes des héros de ta tranche de vingt niveaux. L’inscription te laisse sur place jusqu’au groupe complet."},{"Contrôle le cristal","Une fois le groupe complet, confirme l’invitation. Frappe le cristal mobile pour le prendre aux couleurs de ton équipe.","Le cristal rapporte un point toutes les deux secondes, une élimination dix. La première équipe à 500 points gagne."}}
    };
}
