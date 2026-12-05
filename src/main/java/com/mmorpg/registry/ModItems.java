package com.mmorpg.registry;

import com.mmorpg.MMORPG;
import com.mmorpg.item.ItemDefs;
import com.mmorpg.item.PetEggItem;
import com.mmorpg.item.RpgArmorItem;
import com.mmorpg.item.RpgBowItem;
import com.mmorpg.item.RpgConsumableItem;
import com.mmorpg.item.RpgItemDef;
import com.mmorpg.item.RpgMaterialItem;
import com.mmorpg.item.RpgStaffItem;
import com.mmorpg.item.RpgWeaponItem;
import com.mmorpg.item.SummonKeyItem;
import com.mmorpg.pet.PetType;
import com.mmorpg.rpg.Rarity;
import net.minecraft.core.component.DataComponents;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.SpawnEggItem;
import net.minecraft.world.item.component.UseCooldown;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

import java.util.ArrayList;
import java.util.EnumMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.function.Supplier;

public final class ModItems {
    public static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(MMORPG.MODID);
    public static final DeferredItem<com.mmorpg.item.SpawnEditorItem> SPAWN_EDITOR = ITEMS.registerItem("outil_spawn", com.mmorpg.item.SpawnEditorItem::new);
    public static final DeferredItem<com.mmorpg.item.ArchitectWandItem> ARCHITECT_WAND = ITEMS.registerItem("baguette_architecte", com.mmorpg.item.ArchitectWandItem::new);
    public static final DeferredItem<com.mmorpg.item.NpcEditorItem> NPC_EDITOR = ITEMS.registerItem("outil_pnj", com.mmorpg.item.NpcEditorItem::new);

    static {for(int i=0;i<10;i++)ITEMS.registerSimpleItem("trophee_boss_"+i,p->p.stacksTo(1));}
    public static final DeferredItem<Item> MYSTERY_CUBE=ITEMS.registerSimpleItem("cube_mystere",p->p.stacksTo(1));
    public static final DeferredItem<com.mmorpg.item.ArmorStandEditorItem> ARMOR_STAND_EDITOR=ITEMS.registerItem("outil_armure",com.mmorpg.item.ArmorStandEditorItem::new);
    public static final List<DeferredItem<Item>> PALADIN_SHIELDS=new ArrayList<>();
    static {for(int tier=0;tier<5;tier++)PALADIN_SHIELDS.add(ITEMS.registerItem("bouclier_paladin_"+tier,com.mmorpg.item.PaladinShieldItem::new));}

    public static final List<DeferredItem<? extends Item>> WEAPONS = new ArrayList<>();
    public static final List<DeferredItem<? extends Item>> ARMORS = new ArrayList<>();
    public static final List<DeferredItem<? extends Item>> MATERIALS = new ArrayList<>();
    public static final List<DeferredItem<? extends Item>> CONSUMABLES = new ArrayList<>();
    public static final List<DeferredItem<? extends Item>> SUMMONS = new ArrayList<>();
    public static final List<DeferredItem<? extends Item>> SPAWN_EGGS = new ArrayList<>();
    public static final Map<String, DeferredItem<? extends Item>> BY_ID = new LinkedHashMap<>();
    public static final List<DeferredItem<com.mmorpg.item.BackpackItem>> BACKPACKS=new ArrayList<>();
    static {for(int i=0;i<4;i++){final int tier=i;String id="sac_a_dos_"+i;var item=ITEMS.registerItem(id,p->new com.mmorpg.item.BackpackItem(p,tier));BACKPACKS.add(item);BY_ID.put(id,item);}}
    static {
        for (int tier = 1; tier <= com.mmorpg.crafting.ForgeProgression.TIERS; tier++) {
            final int t = tier;
            String id = "parchemin_forge_" + t;
            var item = ITEMS.registerItem(id, p -> new com.mmorpg.item.ForgeScrollItem(p, t));
            BY_ID.put(id, item);
        }
        for (var recipe : com.mmorpg.crafting.ForgeRecipes.all()) {
            int tier=com.mmorpg.crafting.ForgeProgression.required(recipe);if(tier==0)continue;
            String id=com.mmorpg.crafting.ForgeProgression.blueprint(recipe);
            var item=ITEMS.registerItem(id,p->new com.mmorpg.item.ForgeScrollItem(p,recipe.id(),tier));
            CONSUMABLES.add(item);BY_ID.put(id,item);
        }
        // Registry tombstones keep existing character snapshots readable during removal of old tool plans.
        String[] tiers={"verdite","argentite","ambrasite","glacium","neantite"};int[] levels={1,18,38,55,75};
        for(String kind:new String[]{"hache","pelle"})for(int i=0;i<tiers.length;i++){
            String recipe=kind+"_"+tiers[i],id="parchemin_plan_"+recipe;int tier=com.mmorpg.crafting.ForgeProgression.tier(levels[i]);
            var item=ITEMS.registerItem(id,p->new com.mmorpg.item.ForgeScrollItem(p,recipe,tier));BY_ID.put(id,item);
        }
    }
    /** Nucléus de stats : 4 attributs x 5 qualités, permanents (non consommés), un seul actif par attribut. */
    static {
        String[] ids = {"force", "agilite", "vitalite", "intelligence"};
        String[] names = {"Force", "Agilité", "Vitalité", "Intelligence"};
        com.mmorpg.rpg.BuffType[] types = {com.mmorpg.rpg.BuffType.NUCLEUS_FORCE, com.mmorpg.rpg.BuffType.NUCLEUS_AGILITE, com.mmorpg.rpg.BuffType.NUCLEUS_VITALITE, com.mmorpg.rpg.BuffType.NUCLEUS_INTELLIGENCE};
        String[] suf = {"", "_eclatant", "_colore", "_radieux", "_salem"};
        double[] pct = {4, 6, 8, 12, 10};
        double[] spd = {0, 0, 0, 0, 10};
        int[] min = {60, 60, 60, 60, 1440};
        Rarity[] rar = {Rarity.PEU_COMMUN, Rarity.RARE, Rarity.EPIQUE, Rarity.LEGENDAIRE, Rarity.MYTHIQUE};
        for (int s = 0; s < 4; s++) for (int t = 0; t < 5; t++) {
            final int fs = s, ft = t;
            String id = "nucleus_" + ids[s] + suf[t];
            var item = ITEMS.registerItem(id, p -> new com.mmorpg.item.NucleusItem(p, rar[ft], types[fs], pct[ft], spd[ft], min[ft], names[fs]));
            CONSUMABLES.add(item); BY_ID.put(id, item);
        }
    }
    public static final DeferredItem<RpgMaterialItem> FIOLE_RUNIQUE = material("fiole_runique", Rarity.COMMUN, "Récipient alchimique façonné à partir de Verdite et de poussière d'âme.");
    static {for(int i=0;i<com.mmorpg.mine.ToolRunes.IDS.length;i++)material(com.mmorpg.mine.ToolRunes.IDS[i],Rarity.RARE,com.mmorpg.mine.ToolRunes.EFFECTS[i]+". À sertir dans un outil à la forge, cinq rangs maximum.");}
    public static final Map<PetType, DeferredItem<PetEggItem>> PET_EGGS = new EnumMap<>(PetType.class);
    /** Mannequins d'entrainement (objets de placement), par variante. */
    public static final Map<String, DeferredItem<com.mmorpg.item.TrainingDummyItem>> DUMMY_ITEMS = new java.util.LinkedHashMap<>();
    static {
        String[] ids = {"mannequin_entrainement", "mannequin_blinde", "mannequin_magique", "mannequin_duelliste"};
        Rarity[] rar = {Rarity.PEU_COMMUN, Rarity.RARE, Rarity.RARE, Rarity.EPIQUE};
        String[] lore = {"Paille et bois : il encaisse tout sans broncher.", "Plastron d'acier : forte défense physique.", "Runes et cristal : forte résistance magique.",
                "Il annonce son coup puis frappe : esquivez, ou encaissez (jamais mortel)."};
        for (int i = 0; i < ids.length; i++) {
            int v = i;
            DUMMY_ITEMS.put(com.mmorpg.entity.dummy.TrainingDummyEntity.VARIANTS[i], ITEMS.registerItem(ids[i],
                    p -> new com.mmorpg.item.TrainingDummyItem(p, rar[v], v, lore[v])));
        }
    }
    public static final Map<PetType, DeferredItem<Item>> PET_SPRITES = new EnumMap<>(PetType.class);
    public static final Map<ItemDefs.Element, DeferredItem<Item>> PROJECTILE_SPRITES = new EnumMap<>(ItemDefs.Element.class);

    // ------------------------------------------------------------------ materiaux de monstres
    public static final DeferredItem<RpgMaterialItem> OREILLE_GOBELIN = material("oreille_gobelin", Rarity.COMMUN, "Butin des Gobelins des plaines et forêts.");
    public static final DeferredItem<RpgMaterialItem> FERRAILLE_GOBELINE = material("ferraille_gobeline", Rarity.COMMUN, "Métal récupéré par les Gobelins.");
    public static final DeferredItem<RpgMaterialItem> CROC_LOUP = material("croc_loup", Rarity.COMMUN, "Arraché aux Loups Sombres des forêts nocturnes.");
    public static final DeferredItem<RpgMaterialItem> FOURRURE_SOMBRE = material("fourrure_sombre", Rarity.PEU_COMMUN, "Pelage épais des Loups Sombres.");
    public static final DeferredItem<RpgMaterialItem> OS_MAUDIT = material("os_maudit", Rarity.PEU_COMMUN, "Imprégné de la malédiction des Squelettes Maudits.");
    public static final DeferredItem<RpgMaterialItem> POUSSIERE_AME = material("poussiere_ame", Rarity.PEU_COMMUN, "Résidu d'âme des morts-vivants.");
    public static final DeferredItem<RpgMaterialItem> DEFENSE_ORC = material("defense_orc", Rarity.RARE, "Défense d'un Orc Guerrier.");
    public static final DeferredItem<RpgMaterialItem> ACIER_ORC = material("acier_orc", Rarity.RARE, "Acier brut forgé par les Orcs.");
    public static final DeferredItem<RpgMaterialItem> NOYAU_FLAMME = material("noyau_flamme", Rarity.RARE, "Cœur brûlant d'un Élémentaire de Feu.");
    public static final DeferredItem<RpgMaterialItem> ECLAT_GIVRE = material("eclat_givre", Rarity.RARE, "Éclat glacé laissé par les Spectres de Givre.");
    public static final DeferredItem<RpgMaterialItem> CRISTAL_ARCANIQUE = material("cristal_arcanique", Rarity.EPIQUE, "Cristal arraché aux Golems de Cristal.");
    public static final DeferredItem<RpgMaterialItem> ESSENCE_NEANT = material("essence_neant", Rarity.EPIQUE, "Énergie pure des Chevaliers du Néant.");
    // butin de boss
    public static final DeferredItem<RpgMaterialItem> COURONNE_ROI_GOBELIN = material("couronne_roi_gobelin", Rarity.RARE, "Trophée du Roi Gobelin.");
    public static final DeferredItem<RpgMaterialItem> PHYLACTERE_LICHE = material("phylactere_liche", Rarity.EPIQUE, "Le réceptacle de l'âme de la Liche Ancienne.");
    public static final DeferredItem<RpgMaterialItem> COEUR_INFERNAL = material("coeur_infernal", Rarity.EPIQUE, "Le cœur ardent du Seigneur Démon Ignis.");
    public static final DeferredItem<RpgMaterialItem> COEUR_GLACE_ETERNELLE = material("coeur_glace_eternelle", Rarity.LEGENDAIRE, "Le cœur gelé du Titan de Glace.");
    public static final DeferredItem<RpgMaterialItem> FRAGMENT_DIVIN = material("fragment_divin", Rarity.MYTHIQUE, "Un éclat de divinité arraché à l'Avatar du Néant.");
    // materiaux generiques
    public static final DeferredItem<RpgMaterialItem> PIERRE_AMELIORATION = material("pierre_amelioration", Rarity.PEU_COMMUN, "Permet d'améliorer un équipement de +1 à +8 à la Forge Arcanique.");
    public static final DeferredItem<RpgMaterialItem> PIERRE_AMELIORATION_SUP = material("pierre_amelioration_sup", Rarity.EPIQUE, "Permet d'améliorer un équipement de +9 à +20 à la Forge Arcanique.");
    public static final DeferredItem<RpgMaterialItem> TREFLE_CHANCE = material("trefle_chance", Rarity.PEU_COMMUN,
            "Garantit la réussite d'une amélioration de +1 à +4 à la Forge Arcanique (consommé).");
    public static final DeferredItem<RpgMaterialItem> TREFLE_QUATRE_FEUILLES = material("trefle_quatre_feuilles", Rarity.RARE,
            "Garantit la réussite d'une amélioration de +5 à +8 à la Forge Arcanique (consommé).");
    public static final DeferredItem<RpgMaterialItem> TREFLE_DORE = material("trefle_dore", Rarity.EPIQUE,
            "Garantit la réussite d'une amélioration de +9 à +12 à la Forge Arcanique (consommé).");
    public static final DeferredItem<RpgMaterialItem> TREFLE_CELESTE = material("trefle_celeste", Rarity.LEGENDAIRE,
            "Garantit la réussite d'une amélioration de +13 à +16 à la Forge Arcanique (consommé).");
    public static final DeferredItem<RpgMaterialItem> TREFLE_DIVIN = material("trefle_divin", Rarity.MYTHIQUE,
            "Garantit la réussite d'une amélioration de +17 à +20 à la Forge Arcanique (consommé).");
    public static final DeferredItem<RpgMaterialItem> ALLIAGE_CELESTE = material("alliage_celeste", Rarity.MYTHIQUE, "Alliage de fin de progression pour les panoplies mythiques de classe.");
    public static final DeferredItem<RpgMaterialItem> LINGOT_MITHRIL = material("lingot_mithril", Rarity.RARE, "Métal léger et résistant, façonné à la Forge Arcanique.");
    public static final DeferredItem<RpgMaterialItem> LINGOT_ADAMANTITE = material("lingot_adamantite", Rarity.EPIQUE, "Le métal le plus dur du monde connu.");
    // lingots des Mines d'Aeloria (voir com.mmorpg.mine) : donnes directement par les minerais, utilises par les recettes de la Forge
    public static final DeferredItem<RpgMaterialItem> LINGOT_VERDITE = material("lingot_verdite", Rarity.COMMUN, "Extrait des veines vertes des Mines d'Aeloria.");
    public static final DeferredItem<RpgMaterialItem> LINGOT_ARGENTITE = material("lingot_argentite", Rarity.PEU_COMMUN, "Extrait des galeries d'argentite des Mines d'Aeloria.");
    public static final DeferredItem<RpgMaterialItem> LINGOT_AMBRASITE = material("lingot_ambrasite", Rarity.RARE, "Un métal incandescent des profondeurs des Mines d'Aeloria.");
    public static final DeferredItem<RpgMaterialItem> LINGOT_GLACIUM = material("lingot_glacium", Rarity.EPIQUE, "Un métal glacé qui ne fond jamais, extrait au cœur des Mines d'Aeloria.");
    public static final DeferredItem<RpgMaterialItem> LINGOT_NEANTITE = material("lingot_neantite", Rarity.LEGENDAIRE, "Le métal du Néant, extrait dans l'abîme des Mines d'Aeloria.");
    public static final DeferredItem<RpgMaterialItem> LINGOT_AELIUM = material("lingot_aelium", Rarity.RARE, "Lingot rare, parfois libéré d'une veine des Mines d'Aeloria. Indispensable aux armures de niveau 25 et plus.");
    public static final DeferredItem<RpgMaterialItem> LINGOT_ORICHALQUE = material("lingot_orichalque", Rarity.EPIQUE, "Lingot épique, rarement libéré d'une veine profonde. Indispensable aux armures de niveau 50 et plus.");
    public static final DeferredItem<RpgMaterialItem> LINGOT_ASTRALIUM = material("lingot_astralium", Rarity.LEGENDAIRE, "Lingot légendaire, tombé d'une veine une fois par génération. Indispensable aux armures de niveau 75 et plus.");
    public static final DeferredItem<RpgMaterialItem> COMPRESSE_VERDITE = material("compresse_verdite", Rarity.PEU_COMMUN, "Verdite comprimée à la Presse de compression. Entre dans les armures et outils de premier rang.");
    public static final DeferredItem<RpgMaterialItem> COMPRESSE_ARGENTITE = material("compresse_argentite", Rarity.RARE, "Argentite comprimée à la Presse de compression.");
    public static final DeferredItem<RpgMaterialItem> COMPRESSE_AMBRASITE = material("compresse_ambrasite", Rarity.EPIQUE, "Ambrasite comprimée à la Presse de compression.");
    public static final DeferredItem<RpgMaterialItem> COMPRESSE_GLACIUM = material("compresse_glacium", Rarity.LEGENDAIRE, "Glacium comprimé à la Presse de compression.");
    public static final DeferredItem<RpgMaterialItem> COMPRESSE_NEANTITE = material("compresse_neantite", Rarity.MYTHIQUE, "Néantite comprimée à la Presse de compression : le sommet de la métallurgie d'Aeloria.");
    // cultures d'Aeloria (voir farm/FarmCrops) : recoltes et aliments
    public static final DeferredItem<RpgMaterialItem> RACINE_LUEUR = material("racine_lueur", Rarity.COMMUN, "Racine qui luit doucement dans l'obscurité. Entre dans les potions de mana.");
    public static final DeferredItem<RpgMaterialItem> BLE_ARGENT = material("ble_argent", Rarity.PEU_COMMUN, "Épis argentés cultivés par les fermiers d'Aeloria. Se cuisent en pain d'argent.");
    public static final DeferredItem<RpgMaterialItem> BAIE_AMBREE = material("baie_ambree", Rarity.RARE, "Baie gorgée de soleil. Se cuisine en confiture ambrée.");
    public static final DeferredItem<RpgMaterialItem> FLEUR_GIVRE = material("fleur_givre", Rarity.EPIQUE, "Fleur qui ne fane jamais. Distillée en élixir de givre.");
    public static final DeferredItem<RpgMaterialItem> ORCHIDEE_NEANT = material("orchidee_neant", Rarity.LEGENDAIRE, "Orchidée née du Néant. Son nectar guérit les pires blessures.");
    public static final DeferredItem<RpgConsumableItem> PAIN_ARGENT = potion("pain_argent", Rarity.PEU_COMMUN, RpgConsumableItem.Kind.HEAL, 700, "Rend 700 PV.");
    public static final DeferredItem<RpgConsumableItem> CONFITURE_AMBREE = potion("confiture_ambree", Rarity.RARE, RpgConsumableItem.Kind.HEAL, 1800, "Rend 1800 PV.");
    public static final DeferredItem<RpgConsumableItem> ELIXIR_GIVRE = potion("elixir_givre", Rarity.EPIQUE, RpgConsumableItem.Kind.MANA, 1300, "Rend 1300 points de mana.");
    public static final DeferredItem<RpgConsumableItem> NECTAR_NEANT = potion("nectar_neant", Rarity.LEGENDAIRE, RpgConsumableItem.Kind.HEAL, 4000, "Rend 4000 PV.");
    public static final DeferredItem<RpgMaterialItem> TISSU_ENCHANTE = material("tissu_enchante", Rarity.RARE, "Étoffe tissée de poussière d'âme.");
    public static final DeferredItem<RpgMaterialItem> CUIR_RENFORCE = material("cuir_renforce", Rarity.PEU_COMMUN, "Cuir renforcé de fourrure sombre.");
    // ---- materiaux de butin supplementaires (monstres, zones des monstres importes) et intermediaires de la Forge
    public static final DeferredItem<RpgMaterialItem> SOIE_ARAIGNEE = material("soie_araignee", Rarity.COMMUN, "Soie résistante filée par les araignées.");
    public static final DeferredItem<RpgMaterialItem> GRIFFE_LOUP = material("griffe_loup", Rarity.COMMUN, "Griffe acérée des Loups Sombres.");
    public static final DeferredItem<RpgMaterialItem> INSIGNE_BANDIT = material("insigne_bandit", Rarity.PEU_COMMUN, "Insigne arraché aux bandits arbalétriers.");
    public static final DeferredItem<RpgMaterialItem> ICHOR_CRYPTES = material("ichor_cryptes", Rarity.PEU_COMMUN, "Fluide verdâtre des morts-vivants des cryptes.");
    public static final DeferredItem<RpgMaterialItem> SANG_ORC = material("sang_orc", Rarity.PEU_COMMUN, "Sang épais et bouillonnant des Orcs Guerriers.");
    public static final DeferredItem<RpgMaterialItem> CENDRE_ARDENTE = material("cendre_ardente", Rarity.PEU_COMMUN, "Cendre encore brûlante des Élémentaires de Feu.");
    public static final DeferredItem<RpgMaterialItem> CRANE_MAUDIT = material("crane_maudit", Rarity.RARE, "Un crâne qui murmure encore des malédictions.");
    public static final DeferredItem<RpgMaterialItem> VOILE_SPECTRAL = material("voile_spectral", Rarity.RARE, "Lambeau translucide arraché aux Spectres de Givre.");
    public static final DeferredItem<RpgMaterialItem> GEMME_BRUTE = material("gemme_brute", Rarity.RARE, "Gemme non taillée extraite des Golems de Cristal.");
    public static final DeferredItem<RpgMaterialItem> PLAQUE_NEANT = material("plaque_neant", Rarity.EPIQUE, "Fragment d'armure des Chevaliers du Néant.");
    public static final DeferredItem<RpgMaterialItem> ECORCE_ANCIENNE = material("ecorce_ancienne", Rarity.COMMUN, "Écorce dure des créatures de la Forêt ancienne.");
    public static final DeferredItem<RpgMaterialItem> SEVE_LUMINEUSE = material("seve_lumineuse", Rarity.PEU_COMMUN, "Sève dorée qui brille dans l'obscurité.");
    public static final DeferredItem<RpgMaterialItem> COEUR_RACINE = material("coeur_racine", Rarity.RARE, "Le cœur vivant du Colosse racine.");
    public static final DeferredItem<RpgMaterialItem> MUCUS_ACIDE = material("mucus_acide", Rarity.COMMUN, "Substance corrosive des créatures du Marais.");
    public static final DeferredItem<RpgMaterialItem> VENIN_MARAIS = material("venin_marais", Rarity.PEU_COMMUN, "Venin violacé des crapauds et sorciers des marais.");
    public static final DeferredItem<RpgMaterialItem> ECAILLE_HYDRE = material("ecaille_hydre", Rarity.RARE, "Écaille brillante de l'Hydre des marais.");
    public static final DeferredItem<RpgMaterialItem> FRAGMENT_OSSUAIRE = material("fragment_ossuaire", Rarity.COMMUN, "Débris d'os des Cryptes.");
    public static final DeferredItem<RpgMaterialItem> RELIQUE_FUNERAIRE = material("relique_funeraire", Rarity.PEU_COMMUN, "Anneau rituel des gardes funéraires.");
    public static final DeferredItem<RpgMaterialItem> COURONNE_CRYPTES = material("couronne_cryptes", Rarity.RARE, "La couronne rouillée du Roi des cryptes.");
    public static final DeferredItem<RpgMaterialItem> FOURRURE_POLAIRE = material("fourrure_polaire", Rarity.COMMUN, "Fourrure épaisse des bêtes des Terres gelées.");
    public static final DeferredItem<RpgMaterialItem> CARAPACE_GIVREE = material("carapace_givree", Rarity.PEU_COMMUN, "Carapace gelée des scarabées polaires.");
    public static final DeferredItem<RpgMaterialItem> CROC_WYRM = material("croc_wyrm", Rarity.RARE, "Croc glacé du Wyrm boréal.");
    public static final DeferredItem<RpgMaterialItem> CARAPACE_CUIVRE = material("carapace_cuivre", Rarity.COMMUN, "Plaques métalliques des scorpions de cuivre.");
    public static final DeferredItem<RpgMaterialItem> BANDELETTE_ANCIENNE = material("bandelette_ancienne", Rarity.PEU_COMMUN, "Bandelette imprégnée de magie des momies.");
    public static final DeferredItem<RpgMaterialItem> BRAISE_DJINN = material("braise_djinn", Rarity.RARE, "Braise éternelle d'un Djinn des braises.");
    public static final DeferredItem<RpgMaterialItem> ECLAT_ASTRAL = material("eclat_astral", Rarity.PEU_COMMUN, "Éclat cristallin tombé du Néant astral.");
    public static final DeferredItem<RpgMaterialItem> POUSSIERE_ETOILE = material("poussiere_etoile", Rarity.RARE, "Poussière scintillante des créatures astrales.");
    public static final DeferredItem<RpgMaterialItem> ECLAT_FRACTURE = material("eclat_fracture", Rarity.EPIQUE, "Morceau de réalité brisée laissé par les êtres du vide.");
    public static final DeferredItem<RpgMaterialItem> BOIS_ENCHANTE = material("bois_enchante", Rarity.PEU_COMMUN, "Bois ancien imprégné de sève lumineuse.");
    public static final DeferredItem<RpgMaterialItem> BRONZE_RUNIQUE = material("bronze_runique", Rarity.RARE, "Alliage de cuivre gravé de runes.");
    public static final DeferredItem<RpgMaterialItem> TISSU_SPECTRAL = material("tissu_spectral", Rarity.RARE, "Étoffe tissée de soie et de voile spectral.");
    public static final DeferredItem<RpgMaterialItem> CUIR_POLAIRE = material("cuir_polaire", Rarity.RARE, "Cuir renforcé doublé de fourrure polaire.");
    public static final DeferredItem<RpgMaterialItem> ACIER_STELLAIRE = material("acier_stellaire", Rarity.EPIQUE, "Adamantite forgée avec de la poussière d'étoile.");
    // ---- materiaux propres a chaque monstre (zones importees, araignee venimeuse)
    public static final DeferredItem<RpgMaterialItem> MOUSSE_VIVANTE = material("mousse_vivante", Rarity.COMMUN, "Mousse qui pousse encore sur le dos des Mousseux.");
    public static final DeferredItem<RpgMaterialItem> DEFENSE_RONCE = material("defense_ronce", Rarity.PEU_COMMUN, "Défense couverte d'épines d'un Sanglier ronce.");
    public static final DeferredItem<RpgMaterialItem> PLUME_SYLVESTRE = material("plume_sylvestre", Rarity.PEU_COMMUN, "Plume d'empennage des Archers sylvestres.");
    public static final DeferredItem<RpgMaterialItem> CHAPEAU_LUISANT = material("chapeau_luisant", Rarity.PEU_COMMUN, "Chapeau phosphorescent d'un Veilleur champignon.");
    public static final DeferredItem<RpgMaterialItem> NOEUD_RACINE = material("noeud_racine", Rarity.RARE, "Bois noueux arraché au Colosse racine.");
    public static final DeferredItem<RpgMaterialItem> PEAU_CRAPAUD = material("peau_crapaud", Rarity.COMMUN, "Peau visqueuse et résistante des Crapauds venimeux.");
    public static final DeferredItem<RpgMaterialItem> PERLE_ACIDE = material("perle_acide", Rarity.PEU_COMMUN, "Perle corrosive formée dans les Limaces acides.");
    public static final DeferredItem<RpgMaterialItem> LANTERNE_LUCIOLE = material("lanterne_luciole", Rarity.PEU_COMMUN, "Abdomen lumineux d'une Luciole géante.");
    public static final DeferredItem<RpgMaterialItem> ROSEAU_ENCHANTE = material("roseau_enchante", Rarity.PEU_COMMUN, "Roseau ensorcelé par les Sorciers des roseaux.");
    public static final DeferredItem<RpgMaterialItem> CROC_HYDRE = material("croc_hydre", Rarity.RARE, "Croc venimeux de l'Hydre des marais.");
    public static final DeferredItem<RpgMaterialItem> PHALANGE_OSSELET = material("phalange_osselet", Rarity.COMMUN, "Petits os des Osselets des cryptes.");
    public static final DeferredItem<RpgMaterialItem> PATTE_ARAIGNEE = material("patte_araignee", Rarity.PEU_COMMUN, "Patte osseuse et acérée.");
    public static final DeferredItem<RpgMaterialItem> ECUSSON_FUNERAIRE = material("ecusson_funeraire", Rarity.PEU_COMMUN, "Écusson des Gardes funéraires.");
    public static final DeferredItem<RpgMaterialItem> MAILLON_SPECTRAL = material("maillon_spectral", Rarity.RARE, "Maillon des chaînes du Spectre enchaîné.");
    public static final DeferredItem<RpgMaterialItem> JOYAU_CRYPTES = material("joyau_cryptes", Rarity.EPIQUE, "Le joyau qui ornait le sceptre du Roi des cryptes.");
    public static final DeferredItem<RpgMaterialItem> QUEUE_RENARD = material("queue_renard", Rarity.PEU_COMMUN, "Queue soyeuse d'un Renard de givre.");
    public static final DeferredItem<RpgMaterialItem> ELYTRE_POLAIRE = material("elytre_polaire", Rarity.PEU_COMMUN, "Aile dure d'un Scarabée polaire.");
    public static final DeferredItem<RpgMaterialItem> PLUME_HARPIE = material("plume_harpie", Rarity.PEU_COMMUN, "Plume glacée d'une Harpie des neiges.");
    public static final DeferredItem<RpgMaterialItem> NOYAU_GLACE = material("noyau_glace", Rarity.RARE, "Le cœur gelé d'un Golem d'iceberg.");
    public static final DeferredItem<RpgMaterialItem> ECAILLE_BOREALE = material("ecaille_boreale", Rarity.EPIQUE, "Écaille irisée du Wyrm boréal.");
    public static final DeferredItem<RpgMaterialItem> DARD_SCORPION = material("dard_scorpion", Rarity.PEU_COMMUN, "Dard empoisonné d'un Scorpion de cuivre.");
    public static final DeferredItem<RpgMaterialItem> SCARABEE_OR = material("scarabee_or", Rarity.RARE, "Amulette sacrée trouvée sur les Momies des dunes.");
    public static final DeferredItem<RpgMaterialItem> CRIN_CENDRE = material("crin_cendre", Rarity.COMMUN, "Crin gris des Hyènes cendrées.");
    public static final DeferredItem<RpgMaterialItem> FUMEE_DJINN = material("fumee_djinn", Rarity.RARE, "Fumée ardente capturée dans une fiole.");
    public static final DeferredItem<RpgMaterialItem> CARAPACE_VOLCANIQUE = material("carapace_volcanique", Rarity.RARE, "Écaille de lave refroidie d'une Tortue volcanique.");
    public static final DeferredItem<RpgMaterialItem> POUDRE_ASTRALE = material("poudre_astrale", Rarity.PEU_COMMUN, "Écailles chatoyantes des Mites astrales.");
    public static final DeferredItem<RpgMaterialItem> GRIFFE_VIDE = material("griffe_vide", Rarity.RARE, "Griffe d'ombre d'un Rôdeur du vide.");
    public static final DeferredItem<RpgMaterialItem> PUPILLE_CHAOS = material("pupille_chaos", Rarity.EPIQUE, "L'œil arraché à un Œil du chaos.");
    public static final DeferredItem<RpgMaterialItem> PLAQUE_FRACTUREE = material("plaque_fracturee", Rarity.EPIQUE, "Fragment d'armure d'un Chevalier fracturé.");
    public static final DeferredItem<RpgMaterialItem> COEUR_ETOILE = material("coeur_etoile", Rarity.LEGENDAIRE, "Le cœur incandescent d'un Dévoreur d'étoiles.");
    public static final DeferredItem<RpgMaterialItem> GLANDE_VENIN = material("glande_venin", Rarity.PEU_COMMUN, "Glande gorgée de venin des Araignées venimeuses.");
    public static final DeferredItem<RpgMaterialItem> PIECE_OR = ITEMS.registerItem("piece_or",
            p -> new RpgMaterialItem(p, Rarity.COMMUN, "Monnaie", "La monnaie du royaume. Utilisée à la Forge Arcanique."), p -> p.stacksTo(99));

    /** Outil d'administration : ouvre l'atelier de quetes (operateurs). */
    public static final DeferredItem<com.mmorpg.item.QuestWandItem> SCEPTRE_QUETES = ITEMS.registerItem("sceptre_quetes",
            com.mmorpg.item.QuestWandItem::new);

    /** Outil d'administration : delimite les zones (operateurs). */
    public static final DeferredItem<com.mmorpg.item.ZoneWandItem> BAGUETTE_ZONE = ITEMS.registerItem("baguette_zone",
            com.mmorpg.item.ZoneWandItem::new);

    /** Outil d'administration : pose les portails d'aventure (operateurs). */
    public static final DeferredItem<com.mmorpg.item.PortalToolItem> OUTIL_PORTAIL = ITEMS.registerItem("outil_portail",
            com.mmorpg.item.PortalToolItem::new);

    // ------------------------------------------------------------------ invocations
    public static final DeferredItem<SummonKeyItem> SCEAU_ROI_GOBELIN = summon("sceau_roi_gobelin", Rarity.RARE, "roi_gobelin", "Roi Gobelin", 20);
    public static final DeferredItem<SummonKeyItem> GRIMOIRE_INTERDIT = summon("grimoire_interdit", Rarity.EPIQUE, "liche_ancienne", "Liche Ancienne", 45);
    public static final DeferredItem<SummonKeyItem> BRAISE_ETERNELLE = summon("braise_eternelle", Rarity.EPIQUE, "seigneur_ignis", "Seigneur Démon Ignis", 65);
    public static final DeferredItem<SummonKeyItem> CRISTAL_GLACIAL = summon("cristal_glacial", Rarity.LEGENDAIRE, "titan_glace", "Titan de Glace", 80);
    public static final DeferredItem<SummonKeyItem> OEIL_NEANT = summon("oeil_neant", Rarity.MYTHIQUE, "avatar_neant", "Avatar du Néant", 100);

    // ------------------------------------------------------------------ consommables
    public static final DeferredItem<RpgConsumableItem> POTION_SOIN_MINEURE = potion("potion_soin_mineure", Rarity.COMMUN, RpgConsumableItem.Kind.HEAL, 150, "Rend 150 PV.");
    public static final DeferredItem<RpgConsumableItem> POTION_SOIN = potion("potion_soin", Rarity.PEU_COMMUN, RpgConsumableItem.Kind.HEAL, 600, "Rend 600 PV.");
    public static final DeferredItem<RpgConsumableItem> POTION_SOIN_MAJEURE = potion("potion_soin_majeure", Rarity.RARE, RpgConsumableItem.Kind.HEAL, 1500, "Rend 1500 PV.");
    public static final DeferredItem<RpgConsumableItem> POTION_MANA_MINEURE = potion("potion_mana_mineure", Rarity.COMMUN, RpgConsumableItem.Kind.MANA, 100, "Rend 100 points de mana.");
    public static final DeferredItem<RpgConsumableItem> POTION_MANA = potion("potion_mana", Rarity.PEU_COMMUN, RpgConsumableItem.Kind.MANA, 350, "Rend 350 points de mana.");
    public static final DeferredItem<RpgConsumableItem> POTION_MANA_MAJEURE = potion("potion_mana_majeure", Rarity.RARE, RpgConsumableItem.Kind.MANA, 900, "Rend 900 points de mana.");
    public static final DeferredItem<RpgConsumableItem> ELIXIR_EXPERIENCE = consumable("elixir_experience", Rarity.EPIQUE, RpgConsumableItem.Kind.ELIXIR, 0.25, "Octroie 25 % de l'expérience du niveau en cours.");
    public static final DeferredItem<RpgConsumableItem> PARCHEMIN_TELEPORTATION = consumable("parchemin_teleportation", Rarity.PEU_COMMUN, RpgConsumableItem.Kind.TELEPORT_SCROLL, 0, "Ouvre le réseau de téléportation depuis n'importe où.\nConsommé lors du voyage.");
    public static final DeferredItem<RpgConsumableItem> PARCHEMIN_OUBLI = consumable("parchemin_oubli", Rarity.RARE, RpgConsumableItem.Kind.FORGET_SCROLL, 0, "Réinitialise vos points d'attribut.");
    public static final DeferredItem<RpgConsumableItem> ORBE_RENAISSANCE = consumable("orbe_renaissance", Rarity.LEGENDAIRE, RpgConsumableItem.Kind.REBIRTH_ORB, 0, "Permet de choisir une nouvelle classe.\nVotre niveau et votre expérience sont remis à zéro (niveau 1).");
    public static final DeferredItem<RpgConsumableItem> COFFRE_COSMETIQUE = consumable("coffre_cosmetique", Rarity.EPIQUE, RpgConsumableItem.Kind.COSMETIC_CHEST, 0, "Débloque un cosmétique animé aléatoire.");

    // ---- plats de metier (recettes de la Forge debloquees par les paliers des metiers)
    public static final DeferredItem<RpgConsumableItem> TONIQUE_DU_MINEUR = consumable("tonique_du_mineur", Rarity.PEU_COMMUN, RpgConsumableItem.Kind.DISH, 0, "Rend 800 PV. Célérité II et vision nocturne pendant 3 minutes.\nRecette du métier de mineur (niveau 10).");
    public static final DeferredItem<RpgConsumableItem> BOUILLON_DE_ROCHE = consumable("bouillon_de_roche", Rarity.RARE, RpgConsumableItem.Kind.DISH, 0, "Rend 2000 PV. Célérité III et résistance pendant 5 minutes.\nRecette du métier de mineur (niveau 30).");
    public static final DeferredItem<RpgConsumableItem> ELIXIR_DU_SEIGNEUR = consumable("elixir_du_seigneur", Rarity.EPIQUE, RpgConsumableItem.Kind.DISH, 0, "Rend 4500 PV. Célérité IV, résistance II, régénération et vision nocturne pendant 10 minutes.\nRecette du métier de mineur (niveau 50).");
    public static final DeferredItem<RpgConsumableItem> SOUPE_DE_RACINE = consumable("soupe_de_racine", Rarity.PEU_COMMUN, RpgConsumableItem.Kind.DISH, 0, "Rend 800 PV. Vitesse et régénération pendant 3 minutes.\nRecette du métier de fermier (niveau 10).");
    public static final DeferredItem<RpgConsumableItem> TOURTE_AUX_BAIES = consumable("tourte_aux_baies", Rarity.RARE, RpgConsumableItem.Kind.DISH, 0, "Rend 2000 PV. Vitesse II, régénération II et absorption pendant 5 minutes.\nRecette du métier de fermier (niveau 30).");
    public static final DeferredItem<RpgConsumableItem> BANQUET_DES_MOISSONS = consumable("banquet_des_moissons", Rarity.EPIQUE, RpgConsumableItem.Kind.DISH, 0, "Rend 4500 PV. Vitesse II, force, absorption II et régénération pendant 10 minutes.\nRecette du métier de fermier (niveau 50).");
    public static final DeferredItem<RpgConsumableItem> FILET_GRILLE = consumable("filet_grille", Rarity.PEU_COMMUN, RpgConsumableItem.Kind.DISH, 0, "Rend 800 PV. Respiration aquatique et grâce du dauphin.\nRecette du métier de pêcheur (niveau 10).");
    public static final DeferredItem<RpgConsumableItem> RAGOUT_DES_PROFONDEURS = consumable("ragout_des_profondeurs", Rarity.RARE, RpgConsumableItem.Kind.DISH, 0, "Rend 2000 PV. Respiration aquatique, grâce du dauphin et chance pendant 5 minutes.\nRecette du métier de pêcheur (niveau 30).");
    public static final DeferredItem<RpgConsumableItem> FESTIN_DU_LEVIATHAN = consumable("festin_du_leviathan", Rarity.EPIQUE, RpgConsumableItem.Kind.DISH, 0, "Rend 4500 PV. Puissance de conduit, chance II et régénération pendant 10 minutes.\nRecette du métier de pêcheur (niveau 50).");

    public static final DeferredItem<RpgConsumableItem> NOURRITURE_FAMILIER = consumable("nourriture_familier", Rarity.PEU_COMMUN,
            RpgConsumableItem.Kind.PET_FOOD, 25, "Restaure 25 points de bonheur au familier invoqué.\nLes bonus varient de 50 % à 100 % selon son bonheur.");

    public static final DeferredItem<RpgConsumableItem> ARGILE_ALCHIMIE = consumable("argile_alchimie", Rarity.RARE, RpgConsumableItem.Kind.ALCHEMY_CLAY, 0, "Ouvre la grille d'alchimie : une argile = une tentative.\nPlus tu montes d'essais, meilleure est la récompense. Vendue en boutique.");
    public static final DeferredItem<RpgConsumableItem> CHARME_EXPERIENCE = consumable("charme_experience", Rarity.RARE,
            RpgConsumableItem.Kind.XP_CHARM, 0, "+25 % d'expérience pendant 30 minutes de jeu. Non cumulable.");
    public static final DeferredItem<RpgConsumableItem> CHARME_CHANCE = consumable("charme_chance", Rarity.RARE,
            RpgConsumableItem.Kind.LUCK_CHARM, 0, "+25 % de chances de butin pendant 30 minutes de jeu. Non cumulable.");

    public static final DeferredItem<RpgMaterialItem> CLE_AVENTURE = material("cle_aventure", Rarity.RARE, "Ouvre une caisse d’aventure. Une clé par caisse.");
    public static final DeferredItem<RpgConsumableItem> CAISSE_AVENTURE = consumable("caisse_aventure", Rarity.RARE, RpgConsumableItem.Kind.ADVENTURE_CRATE, 0, "Nécessite une clé d’aventure. Contient un butin aléatoire (potions, pierres, or, charmes...).");
    public static final java.util.List<DeferredItem<BlockItem>> LUCKY_BLOCKS=new java.util.ArrayList<>();
    static {for(var tier:com.mmorpg.block.LuckyTier.values())LUCKY_BLOCKS.add(ITEMS.registerSimpleBlockItem(tier.id,ModBlocks.LUCKY_BLOCKS.get(tier.ordinal())));}
    public static final DeferredItem<RpgConsumableItem> RUNE_CHANGEMENT_CLASSE=consumable("rune_changement_classe",Rarity.EPIQUE,RpgConsumableItem.Kind.CLASS_RUNE,0,"Permet de changer de classe en conservant niveau et expérience. À utiliser au spawn, hors combat.");
    public static final DeferredItem<BlockItem> LUCKY_BLOCK = ITEMS.registerSimpleBlockItem("lucky_block", ModBlocks.LUCKY_BLOCK);
    public static final DeferredItem<RpgMaterialItem> CLE_VOTE = material("cle_vote", Rarity.PEU_COMMUN, "Ouvre une caisse de vote. Obtenue en votant pour le serveur.");
    public static final DeferredItem<RpgMaterialItem> CLE_QUETE = material("cle_quete", Rarity.RARE, "Ouvre une caisse de quête. Récompense de quêtes.");
    public static final DeferredItem<RpgMaterialItem> CLE_COMMUNE = material("cle_commune", Rarity.COMMUN, "Ouvre une caisse commune.");
    public static final DeferredItem<RpgMaterialItem> CLE_RARE = material("cle_rare", Rarity.RARE, "Ouvre une caisse rare.");
    public static final DeferredItem<RpgMaterialItem> CLE_EPIQUE = material("cle_epique", Rarity.EPIQUE, "Ouvre une caisse épique.");
    public static final DeferredItem<RpgMaterialItem> CLE_LEGENDAIRE = material("cle_legendaire", Rarity.LEGENDAIRE, "Ouvre une caisse légendaire.");
    public static final DeferredItem<RpgMaterialItem> CLE_MYTHIQUE = material("cle_mythique", Rarity.MYTHIQUE, "Ouvre une caisse mythique.");
    /** Sceaux de monture (uniquement dans les caisses et Lucky Blocks). */
    public static final java.util.Map<com.mmorpg.mount.MountType, DeferredItem<com.mmorpg.item.MountSealItem>> MOUNT_SEALS =
            new java.util.EnumMap<>(com.mmorpg.mount.MountType.class);

    static {
        for (var m : com.mmorpg.mount.MountType.values()) {
            DeferredItem<com.mmorpg.item.MountSealItem> seal = ITEMS.registerItem("sceau_" + m.id, p -> new com.mmorpg.item.MountSealItem(p, m, m.rarity));
            MOUNT_SEALS.put(m, seal);
            BY_ID.put("sceau_" + m.id, seal);
        }
    }
    public static final DeferredItem<com.mmorpg.item.MysteryItem> OEUF_MYSTERE = mystery("oeuf_mystere", com.mmorpg.item.MysteryItem.Kind.PET);
    public static final DeferredItem<com.mmorpg.item.MysteryItem> SCEAU_MYSTERE = mystery("sceau_mystere", com.mmorpg.item.MysteryItem.Kind.MOUNT);
    /** Modeles des apparences d'arme (cosmetiques) : objets d'affichage seulement, jamais donnes ni listes (hors BY_ID et onglets). */
    public static final java.util.Map<com.mmorpg.cosmetic.Cosmetic, DeferredItem<Item>> WEAPON_SKINS = new java.util.EnumMap<>(com.mmorpg.cosmetic.Cosmetic.class);

    static {
        for (var c : com.mmorpg.cosmetic.Cosmetic.values())
            if (c.category == com.mmorpg.cosmetic.Cosmetic.Category.ARMES)
                WEAPON_SKINS.put(c, ITEMS.registerSimpleItem(com.mmorpg.cosmetic.WeaponSkins.itemId(c), p -> p.stacksTo(1)));
    }

    private static DeferredItem<com.mmorpg.item.MysteryItem> mystery(String id, com.mmorpg.item.MysteryItem.Kind kind) {
        DeferredItem<com.mmorpg.item.MysteryItem> item = ITEMS.registerItem(id, p -> new com.mmorpg.item.MysteryItem(p, kind));
        BY_ID.put(id, item);
        return item;
    }
    /** Blocs des caisses (onglet creatif, reserves aux admins). */
    public static final java.util.List<DeferredItem<BlockItem>> CRATE_BLOCKS = new java.util.ArrayList<>();

    static {
        for (var tier : com.mmorpg.block.crate.CrateTier.values())
            CRATE_BLOCKS.add(ITEMS.registerSimpleBlockItem(tier.blockId(), ModBlocks.CRATES.get(tier)));
    }

    /** Panneaux de classement (onglet créatif, réservés aux admins). */
    public static final java.util.List<DeferredItem<BlockItem>> RANKING_BOARDS = new java.util.ArrayList<>();

    static {
        for (var kind : com.mmorpg.ranking.RankingKind.values())
            RANKING_BOARDS.add(ITEMS.registerSimpleBlockItem(kind.blockId(), ModBlocks.RANKING_BOARDS.get(kind)));
    }

    // ------------------------------------------------------------------ blocs
    public static final DeferredItem<BlockItem> FORGE_ARCANIQUE = ITEMS.registerSimpleBlockItem("forge_arcanique", ModBlocks.FORGE_ARCANIQUE);
    public static final DeferredItem<BlockItem> PRESSE_COMPRESSION = ITEMS.registerSimpleBlockItem("presse_compression", ModBlocks.PRESSE_COMPRESSION);
    public static final DeferredItem<BlockItem> BANQUE = ITEMS.registerSimpleBlockItem("banque_aeloria", ModBlocks.BANQUE);
    public static final DeferredItem<BlockItem> HDV = ITEMS.registerSimpleBlockItem("hdv_aeloria", ModBlocks.HDV);
    public static final DeferredItem<BlockItem> BOITE_AUX_LETTRES = ITEMS.registerSimpleBlockItem("boite_aux_lettres", ModBlocks.BOITE_AUX_LETTRES);
    public static final DeferredItem<BlockItem> QUETES_HEBDO = ITEMS.registerSimpleBlockItem("quetes_hebdo", ModBlocks.QUETES_HEBDO);
    public static final DeferredItem<com.mmorpg.item.AdminBlockItem> TELEPORTEUR = ITEMS.registerItem("teleporteur",
            p -> new com.mmorpg.item.AdminBlockItem(ModBlocks.TELEPORTEUR.get(), p), () -> new Item.Properties().useBlockDescriptionPrefix());
    public static final DeferredItem<com.mmorpg.item.LightBlockItem> BLOC_LUMIERE = ITEMS.registerItem("bloc_lumiere",
            p -> new com.mmorpg.item.LightBlockItem(ModBlocks.BLOC_LUMIERE.get(), p), () -> new Item.Properties().useBlockDescriptionPrefix());
    public static final DeferredItem<BlockItem> AUTEL_INVOCATION = ITEMS.registerSimpleBlockItem("autel_invocation", ModBlocks.AUTEL_INVOCATION);

    static {
        // armes
        for (ItemDefs.WeaponDef w : ItemDefs.WEAPONS) {
            RpgItemDef def = new RpgItemDef(w.id(), w.cls(), w.level(), w.rarity(), w.stats(), null, RpgItemDef.Slot.WEAPON, w.lore());
            DeferredItem<? extends Item> item = switch (w.kind()) {
                case BOW -> ITEMS.registerItem(w.id(), p -> new RpgBowItem(p, def));
                case STAFF -> ITEMS.registerItem(w.id(), p -> new RpgStaffItem(p, def, w.element()));
                default -> ITEMS.registerItem(w.id(), p -> new RpgWeaponItem(p, def, w.kind()));
            };
            WEAPONS.add(item);
            BY_ID.put(w.id(), item);
        }
        // armures
        EquipmentSlot[] slots = {EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET};
        for (ItemDefs.ArmorSet set : ItemDefs.SETS.values()) {
            for (int i = 0; i < 4; i++) {
                String id = set.id() + "_" + ItemDefs.PIECES[i];
                RpgItemDef def = new RpgItemDef(id, set.cls(), set.level(), set.rarity(), ItemDefs.pieceStats(set, i), set.id(), ItemDefs.pieceSlot(i), null);
                EquipmentSlot slot = slots[i];
                String label = pieceLabel(set.style(), i);
                DeferredItem<RpgArmorItem> item = ITEMS.registerItem(id, p -> new RpgArmorItem(p, def, slot, set.style(), label));
                ARMORS.add(item);
                BY_ID.put(id, item);
            }
        }
        // familiers
        for (PetType pet : PetType.values()) {
            DeferredItem<PetEggItem> egg = ITEMS.registerItem("oeuf_" + pet.id, p -> new PetEggItem(p, pet));
            PET_EGGS.put(pet, egg);
            BY_ID.put("oeuf_" + pet.id, egg);
            PET_SPRITES.put(pet, ITEMS.registerSimpleItem("familier_" + pet.id));
        }
        for (ItemDefs.Element e : ItemDefs.Element.values()) {
            PROJECTILE_SPRITES.put(e, ITEMS.registerSimpleItem("projectile_" + e.name().toLowerCase(java.util.Locale.ROOT)));
        }
        // oeufs d'apparition
        for (Map.Entry<String, DeferredHolder<EntityType<?>, ? extends EntityType<?>>> e : ModEntities.SPAWNABLE.entrySet()) {
            Supplier<? extends EntityType<?>> type = e.getValue();
            DeferredItem<SpawnEggItem> egg = ITEMS.registerItem(e.getKey() + "_spawn_egg", p -> new SpawnEggItem(p.spawnEgg(type.get())));
            SPAWN_EGGS.add(egg);
        }
    }

    private ModItems() {
    }

    private static String pieceLabel(String style, int i) {
        String[][] names = {
                {"Casque", "Plastron", "Jambières", "Bottes"},
                {"Capuche", "Robe", "Pantalon", "Sandales"},
                {"Coiffe", "Veste", "Pantalon", "Bottes"}};
        int s = switch (style) {
            case "robe" -> 1;
            case "leather" -> 2;
            default -> 0;
        };
        return names[s][i];
    }

    private static DeferredItem<RpgMaterialItem> material(String id, Rarity rarity, String lore) {
        DeferredItem<RpgMaterialItem> item = ITEMS.registerItem(id, p -> new RpgMaterialItem(p, rarity, "Matériau", lore));
        MATERIALS.add(item);
        BY_ID.put(id, item);
        return item;
    }

    private static DeferredItem<SummonKeyItem> summon(String id, Rarity rarity, String boss, String bossName, int level) {
        DeferredItem<SummonKeyItem> item = ITEMS.registerItem(id, p -> new SummonKeyItem(p, rarity, boss, bossName, level));
        SUMMONS.add(item);
        BY_ID.put(id, item);
        return item;
    }

    private static DeferredItem<RpgConsumableItem> potion(String id, Rarity rarity, RpgConsumableItem.Kind kind, double amount, String lore) {
        DeferredItem<RpgConsumableItem> item = ITEMS.registerItem(id, p -> new RpgConsumableItem(
                p.stacksTo(16).component(DataComponents.USE_COOLDOWN, new UseCooldown(8f, Optional.of(RpgConsumableItem.POTION_GROUP))),
                rarity, kind, amount, lore + "\nRecharge partagée : 8 s"));
        CONSUMABLES.add(item);
        BY_ID.put(id, item);
        return item;
    }

    private static DeferredItem<RpgConsumableItem> consumable(String id, Rarity rarity, RpgConsumableItem.Kind kind, double amount, String lore) {
        DeferredItem<RpgConsumableItem> item = ITEMS.registerItem(id, p -> new RpgConsumableItem(p.stacksTo(16), rarity, kind, amount, lore));
        CONSUMABLES.add(item);
        BY_ID.put(id, item);
        return item;
    }

    public static Item get(String id) {
        DeferredItem<? extends Item> d = BY_ID.get(id);
        return d == null ? null : d.get();
    }
}
