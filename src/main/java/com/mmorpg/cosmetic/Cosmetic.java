package com.mmorpg.cosmetic;

import java.util.ArrayList;
import java.util.List;

/** Cosmetiques : particules (auras, ailes, halos, trainees), accessoires 3D, apparences d'arme et d'armure. */
public enum Cosmetic {
    TRAINEE_COEURS("trainee_coeurs", "Traînée de Cœurs", Category.TRAINEE, -1, 0xFFFF6080,
            "Des cœurs s'échappent de vos pas."),
    AURA_FLAMMES("aura_flammes", "Aura de Flammes", Category.AURA, -1, 0xFFFF8020,
            "Une double hélice de flammes tourbillonne autour de vous."),
    HALO_DORE("halo_dore", "Halo Doré", Category.HALO, -1, 0xFFFFD040,
            "Un anneau de lumière dorée tourne au-dessus de votre tête."),
    TRAINEE_ETOILES("trainee_etoiles", "Traînée d'Étoiles", Category.TRAINEE, -1, 0xFFFFFFA0,
            "Une pluie d'étoiles scintillantes suit chacun de vos pas."),
    AILES_ANGELIQUES("ailes_angeliques", "Ailes Angéliques", Category.AILES, -1, 0xFFF0F8FF,
            "De grandes ailes de lumière blanche battent dans votre dos."),
    COURONNE_INFERNALE("couronne_infernale", "Couronne Infernale", Category.HALO, -1, 0xFFFF4020,
            "Une couronne de flammes infernales flotte au-dessus de vous."),
    VORTEX_NEANT("vortex_neant", "Vortex du Néant", Category.AURA, -1, 0xFFB040FF,
            "Un tourbillon d'énergie du Néant vous enveloppe."),
    AURA_GIVRE("aura_givre", "Aura de Givre", Category.AURA, -1, 0xFF90E0FF,
            "Des flocons glacés dansent en spirale autour de vous."),
    AURA_ARCANE("aura_arcane", "Aura Arcanique", Category.AURA, -1, 0xFFC080FF,
            "Des runes arcaniques orbitent autour de votre corps."),
    AILES_DEMONIAQUES("ailes_demoniaques", "Ailes Démoniaques", Category.AILES, -1, 0xFFFF3010,
            "Des ailes de flammes sombres se déploient dans votre dos."),
    AILES_FEE("ailes_fee", "Ailes de Fée", Category.AILES, -1, 0xFFFF90E0,
            "De délicates ailes irisées scintillent dans votre dos."),
    AILES_DRAGON("ailes_dragon", "Ailes du Dragon du Néant", Category.AILES, -1, 0xFF9040FF,
            "D'immenses ailes violettes de dragon battent lentement."),
    COURONNE_GIVRE("couronne_givre", "Couronne de Givre", Category.HALO, -1, 0xFFB0F0FF,
            "Une couronne de cristaux de glace scintille au-dessus de vous."),
    TRAINEE_NOTES("trainee_notes", "Traînée Mélodique", Category.TRAINEE, -1, 0xFF60FF90,
            "Des notes de musique jaillissent sur votre passage."),
    SILLAGE_ARDENT("sillage_ardent", "Sillage Ardent", Category.TRAINEE, -1, 0xFFFF6010,
            "Vos pas laissent une traînée de braises."),
    COURONNE_DU_NEANT("couronne_du_neant", "Couronne du Néant", Category.COIFFE, -1, 0xFFB080FF, "Couronne 3D aux cristaux flottants."),
    AILES_CELESTES("ailes_celestes", "Ailes Célestes", Category.DOS, -1, 0xFFB0E8FF, "Ailes 3D animées, attachées à votre dos."),
    CHAPEAU_ARCHIMAGE("chapeau_archimage", "Chapeau d’Archimage", Category.COIFFE, -1, 0xFF9070E0, "Un chapeau enchanté en trois dimensions."),
    MASQUE_KITSUNE("masque_kitsune", "Masque Kitsune", Category.VISAGE, -1, 0xFFFFD8C0, "Masque de renard animé."),
    SAC_ALCHIMISTE("sac_alchimiste", "Sac d’Alchimiste", Category.DOS, -1, 0xFF80B060, "Sac à fioles animé, porté dans le dos."),
    DRAGON_EPAULE("dragon_epaule", "Dragon d’Épaule", Category.EPAULES, -1, 0xFF90C090, "Un petit dragon animé perché sur votre épaule."),
    CORNES_INFERNALES("cornes_infernales", "Cornes Infernales", Category.COIFFE, -1, 0xFFFF7050, "Grandes cornes de basalte fendu de lave, anneaux d'or, braise flottante."),
    CAPE_ROYALE("cape_royale", "Cape Royale", Category.DOS, -1, 0xFFFFC050, "Une cape royale animée."),
    CARQUOIS_SYLVESTRE("carquois_sylvestre", "Carquois Sylvestre", Category.DOS, -1, 0xFF90C060, "Un carquois sylvestre en trois dimensions."),
    EPAULIERES_GIVRE("epaulieres_givre", "Épaulières de Givre", Category.EPAULES, -1, 0xFF90D8FF, "Deux épaulières aux cristaux animés."),
    MANTEAU_CELESTE("manteau_celeste", "Manteau Céleste", Category.DOS, -1, 0xFFE8D8FF, "Un manteau céleste en trois dimensions."),
    COURONNE_SOLAIRE("couronne_solaire", "Couronne Solaire", Category.COIFFE, -1, 0xFFFFC040, "Une couronne d'or aux rayons de soleil pulsants."),
    CASQUE_VALKYRIE("casque_valkyrie", "Casque de Valkyrie", Category.COIFFE, -1, 0xFFD8E4F4, "Un casque d'acier orné de deux ailes qui battent."),
    TRICORNE_CORSAIRE("tricorne_corsaire", "Tricorne de Corsaire", Category.COIFFE, -1, 0xFFC02030, "Un tricorne noir à tête de mort et plume rouge."),
    COURONNE_LAURIERS("couronne_lauriers", "Couronne de Lauriers", Category.COIFFE, -1, 0xFF70C040, "Des lauriers dorés, couronne des champions."),
    CHAPEAU_SORCIERE("chapeau_sorciere", "Chapeau de Sorcière", Category.COIFFE, -1, 0xFF8040C8, "Un chapeau pointu et ses étoiles flottantes."),
    KABUTO_SAMOURAI("kabuto_samourai", "Kabuto du Samouraï", Category.COIFFE, -1, 0xFFC83030, "Un casque écarlate au croissant doré."),
    DIADEME_LUNE("diademe_lune", "Diadème de Lune", Category.COIFFE, -1, 0xFFA0C8FF, "Un diadème d'argent, croissant et étoiles en orbite."),
    MASQUE_VENITIEN("masque_venitien", "Masque Vénitien", Category.VISAGE, -1, 0xFFF4EEE4, "Un masque de porcelaine et d'or, plume au vent."),
    MASQUE_ONI("masque_oni", "Masque d'Oni", Category.VISAGE, -1, 0xFFD82A2A, "Laque rouge, sourcils et crocs d'or, yeux de braise, cornes d'ivoire."),
    MASQUE_DOCTEUR_PESTE("masque_docteur_peste", "Masque du Docteur de la Peste", Category.VISAGE, -1, 0xFFCDB48A, "Cuir cousu, long bec riveté, verres ambrés cerclés de laiton."),
    LUNETTES_STEAMPUNK("lunettes_steampunk", "Lunettes Steampunk", Category.VISAGE, -1, 0xFF58E0E8, "Oculaires de laiton aux verres lumineux, engrenage qui tourne, monocle relevé."),
    EPAULIERES_PHENIX("epaulieres_phenix", "Épaulières du Phénix", Category.EPAULES, -1, 0xFFFF6A20, "Des épaulières écarlates couronnées de flammes."),
    EPAULIERES_CHEVALIER_OR("epaulieres_chevalier_or", "Épaulières du Chevalier d'Or", Category.EPAULES, -1, 0xFFE8B838, "De lourdes épaulières dorées serties de saphirs."),
    HIBOU_EPAULE("hibou_epaule", "Hibou d'Épaule", Category.EPAULES, -1, 0xFF9A6C40, "Un hibou fauve aux yeux d'ambre qui tourne la tête."),
    AILES_PHENIX("ailes_phenix", "Ailes de Phénix", Category.DOS, -1, 0xFFFF7A20, "Des ailes de plumes de feu et une queue ardente."),
    AILES_LIBELLULE("ailes_libellule", "Ailes de Libellule", Category.DOS, -1, 0xFF9AF0FF, "Quatre ailes translucides qui vibrent vite."),
    CAPE_VAMPIRE("cape_vampire", "Cape de Vampire", Category.DOS, -1, 0xFFB01830, "Drap noir, haut col évasé, doublure pourpre brodée, agrafes à rubis."),
    SAC_AVENTURIER("sac_aventurier", "Sac d'Aventurier", Category.DOS, -1, 0xFF8A5A30, "Sac, couchage, casserole et lanterne vacillante."),
    BOUCLIER_CROISE("bouclier_croise", "Bouclier du Croisé", Category.DOS, -1, 0xFF2850B8, "Bouclier bleu et épée dans le dos."),
    REACTEUR_VAPEUR("reacteur_vapeur", "Réacteur à Vapeur", Category.DOS, -1, 0xFFD8A840, "Réservoirs de cuivre, cadran, engrenage et vapeur."),
    // lot 3 (06/12) : modeles originaux inspires des packs fournis par le joueur
    AILES_VOLTAIQUES("ailes_voltaiques", "Ailes voltaïques", Category.DOS, -1, 0xFF40E0F0, "Armature noire et plumes-lames cyan et violettes chargées d'éclairs."),
    AILES_DE_FORGE("ailes_de_forge", "Ailes de forge", Category.DOS, -1, 0xFFFF9020, "Armature d'acier noir articulée, lames de braise orange et or."),
    AILES_DEVOREUSES("ailes_devoreuses", "Ailes dévoreuses", Category.DOS, -1, 0xFF5AB040, "Armature d'acier et membranes de feuilles carnivores."),
    AILES_DES_COEURS("ailes_des_coeurs", "Ailes des cœurs", Category.DOS, -1, 0xFFE0388C, "Bras d'or et de ruban rose, plumes roses, petits cœurs lumineux."),
    CARQUOIS_DES_COEURS("carquois_des_coeurs", "Carquois des cœurs", Category.DOS, -1, 0xFFE0388C, "Étui rose cerclé d'or, flèches à pointe en cœur."),
    CAPUCHE_DEVOREUSE("capuche_devoreuse", "Capuche dévoreuse", Category.COIFFE, -1, 0xFF4C9A3A, "Mâchoire de plante carnivore posée sur la tête, crocs et gros yeux."),
    COURONNE_DES_COEURS("couronne_des_coeurs", "Couronne des cœurs", Category.COIFFE, -1, 0xFFE0388C, "Bandeau rouge cerclé d'or, cœur lumineux, petites ailes, flèche."),
    // lot 4 (26/12) : nouveaux cosmetiques portes, modeles originaux
    AILES_ASTRALES("ailes_astrales", "Ailes astrales", Category.DOS, -1, 0xFF8F4CF0, "Bras d'or et voiles de nébuleuse semés d'étoiles lumineuses."),
    AILES_AURORE("ailes_aurore", "Ailes de l'aurore", Category.DOS, -1, 0xFFFF70B4, "Quatre ailes de papillon translucides, du rose à l'or, qui battent doucement."),
    COURONNE_ROI_DRAGON("couronne_roi_dragon", "Couronne du roi-dragon", Category.COIFFE, -1, 0xFFE8B838, "Or ciselé, tête de dragon aux yeux de rubis et ailes d'or déployées."),
    LOUP_LUNE_NOIRE("loup_lune_noire", "Loup de la lune noire", Category.VISAGE, -1, 0xFF5378D8, "Masque de bal en velours noir, filigrane d'argent et plumes de nuit."),
    RENARD_SPECTRAL_EPAULE("renard_spectral_epaule", "Renard spectral", Category.EPAULES, -1, 0xFF4FE0F0, "Un petit renard couché sur l'épaule, ses trois queues de lumière ondulent."),
    // apparences d'arme : remplacent le modele de l'arme tenue de la meme famille (WeaponSkins), sans changer ses statistiques
    LAME_BRAISE("lame_braise", "Lame de braise", Category.ARMES, -1, 0xFFE8402A, "Apparence de toute arme : lame d'obsidienne à cœur de braise, garde en ailes de dragon."),
    BATON_GIVRE("baton_givre", "Bâton du givre éternel", Category.ARMES, -1, 0xFF70B0FF, "Apparence de toute arme : quatre griffes de glace autour d'un cristal lumineux."),
    MARTEAU_SOLAIRE("marteau_solaire", "Marteau solaire", Category.ARMES, -1, 0xFFFFD050, "Apparence de toute arme : tête d'argent et d'orchidée frappée d'un soleil d'or."),
    FAUX_INFERNALE("faux_infernale", "Faux infernale", Category.ARMES, -1, 0xFFA040E0, "Apparence de toute arme : grande faux au manche d'obsidienne, lame courbe au sillon violet, volute d'ivoire."),
    LAME_DEVOREUSE("lame_devoreuse", "Lame dévoreuse", Category.ARMES, -1, 0xFF4C9A3A, "Apparence de toute arme : lame d'acier couverte de feuilles carnivores, mâchoires à la garde, cœur d'ambre."),
    HACHE_DEVOREUSE("hache_devoreuse", "Hache dévoreuse", Category.ARMES, -1, 0xFF3E8A30, "Apparence de toute arme : fer en grande feuille dentée cerclée d'argent, ergot de feuille, ambre."),
    MARTEAU_DEVOREUR("marteau_devoreur", "Marteau dévoreur", Category.ARMES, -1, 0xFF3E8A30, "Apparence de toute arme : gousse de métal vert cerclée d'acier, crocs d'ivoire, feuilles."),
    FAUX_DEVOREUSE("faux_devoreuse", "Faux dévoreuse", Category.ARMES, -1, 0xFF5AB040, "Apparence de toute arme : longue lame-feuille courbe à nervure lumineuse, barbelures d'ivoire."),
    LANCE_DEVOREUSE("lance_devoreuse", "Lance dévoreuse", Category.ARMES, -1, 0xFF4C9A3A, "Apparence de toute arme : pointe-feuille d'acier et de métal vert, glands de feuilles, ambre."),
    BATON_DEVOREUR("baton_devoreur", "Bâton dévoreur", Category.ARMES, -1, 0xFF5AB040, "Apparence de toute arme : plante carnivore ouverte au sommet, graine d'ambre lumineuse."),
    LAME_DES_COEURS("lame_des_coeurs", "Lame des cœurs", Category.ARMES, -1, 0xFFE0388C, "Apparence de toute arme : lame de cristal rose, garde de marbre cerclée d'or, cœur lumineux."),
    HACHE_DES_COEURS("hache_des_coeurs", "Hache des cœurs", Category.ARMES, -1, 0xFFE0388C, "Apparence de toute arme : double fer en cœur de métal rose, nœud de ruban rouge."),
    MARTEAU_DES_COEURS("marteau_des_coeurs", "Marteau des cœurs", Category.ARMES, -1, 0xFFE0388C, "Apparence de toute arme : masse de marbre cerclée d'or, embouts roses, cœurs gravés."),
    LANCE_DES_COEURS("lance_des_coeurs", "Lance des cœurs", Category.ARMES, -1, 0xFFE0388C, "Apparence de toute arme : longue pointe de cristal rose, collier d'or au cœur, rubans rouges."),
    BATON_DES_COEURS("baton_des_coeurs", "Bâton des cœurs", Category.ARMES, -1, 0xFFFF70B4, "Apparence de toute arme : grand cœur rose lumineux dans un anneau d'or, petits cœurs en orbite."),
    LAME_BIFIDE("lame_bifide", "Lame bifide", Category.ARMES, -1, 0xFF40E0F0, "Apparence de toute arme : acier noir fendu en deux pointes, cœur cyan lumineux, garde de cuivre."),
    // apparences d'armure : panoplie complete dessinee a la place de l'armure portee (les statistiques restent celles de l'armure)
    ARMURE_PALADIN_SOLAIRE("armure_paladin_solaire", "Armure du Paladin solaire", Category.ARMURES, -1, 0xFFD048A8, "Plates d'orchidée et d'argent, heaume à cimier d'or, soleil sur le plastron."),
    ARMURE_BRAISE("armure_braise", "Armure de braise", Category.ARMURES, -1, 0xFFE0342A, "Obsidienne et écailles écarlates, heaume cornu, regard de braise."),
    ARMURE_GIVRE("armure_givre", "Sentinelle de givre", Category.ARMURES, -1, 0xFF94CDEB, "Acier bleu et argent, éclats de glace, étoile de givre sur le plastron.");

    public enum Category {
        AURA("Auras"), AILES("Ailes"), HALO("Halos"), TRAINEE("Traînées"),
        COIFFE("Coiffes"), DOS("Dos"), VISAGE("Visage"), EPAULES("Épaules"),
        ARMES("Armes"), ARMURES("Armures");

        public final String label;

        Category(String label) {
            this.label = label;
        }
    }

    public final String id;
    public final String label;
    public final Category category;
    /** Niveau requis pour le debloquer automatiquement, ou -1 s'il s'obtient dans un Coffre Cosmetique. */
    public final int unlockLevel;
    public final int color;
    public final String description;

    Cosmetic(String id, String label, Category category, int unlockLevel, int color, String description) {
        this.id = id;
        this.label = label;
        this.category = category;
        this.unlockLevel = unlockLevel;
        this.color = color;
        this.description = description;
    }

    public static Cosmetic byId(String id) {
        for (Cosmetic c : values()) {
            if (c.id.equals(id)) return c;
        }
        return null;
    }

    public static List<Cosmetic> ofCategory(Category cat) {
        List<Cosmetic> list = new ArrayList<>();
        for (Cosmetic c : values()) {
            if (c.category == cat) list.add(c);
        }
        return list;
    }

    public String unlockText() {
        return unlockLevel > 0 ? "Débloqué au niveau " + unlockLevel : "Obtenu dans un Coffre Cosmétique";
    }

    public boolean hasModel() { return category.ordinal() >= Category.COIFFE.ordinal(); }
    /** Apparence d'arme ou d'armure : dessinee par CosmeticSkins (pas par le calque des accessoires). */
    public boolean isSkin() { return category == Category.ARMES || category == Category.ARMURES; }
}
