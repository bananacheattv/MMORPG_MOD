package com.mmorpg.client.wiki;

import java.util.Map;

/** Scénarios originaux Aeloria : trois gestes, des objets réels et une explication courte. */
public final class WikiStories {
    public record Story(String theme, String[] steps, String[] items) {}
    private static Story s(String theme, String a, String b, String c, String i, String j, String k) {
        return new Story(theme, new String[]{a,b,c}, new String[]{i,j,k});
    }
    public static final Map<String, Story> ALL = Map.ofEntries(
        Map.entry("premiers-pas", s("mascot", "Approche Flammèche : il te présente Aeloria et tes premières missions.", "Clique sur elle pour accepter la mission. Le suivi de quête indique ton objectif.", "Accomplis l'objectif, puis reviens lui parler pour recevoir la récompense et continuer.", "mmorpg:ecorce_ancienne", "mmorpg:pioche_debutant", "minecraft:gold_nugget")),
        Map.entry("forge", s("forge", "Réunis les matériaux de la recette et apprends le parchemin propre à l'équipement.", "À la Forge Arcanique, sélectionne un équipement de ta classe et de ton niveau.", "Fabrique lorsque les conditions sont réunies, puis équipe ton nouvel objet.", "mmorpg:ferraille_gobeline", "mmorpg:pioche_debutant", "mmorpg:epee_recrue")),
        Map.entry("classes", s("guide", "Rencontre les maîtres de classe dans le hub et découvre leurs styles de combat.", "Essaie leurs compétences avant de choisir le rôle qui te plaît.", "Ta classe détermine les armes et les compétences utilisables. Consulte leur description.", "mmorpg:epee_recrue", "mmorpg:baton_apprenti", "mmorpg:arc_chasseur")),
        Map.entry("competences", s("guide", "Ouvre tes compétences et choisis un sort disponible pour ta classe.", "Place-le dans ta barre et vérifie son coût en mana.", "Utilise le sort, puis attends la fin de sa recharge avant de le relancer.", "mmorpg:baton_apprenti", "mmorpg:potion_mana_mineure", "mmorpg:baton_archimage")),
        Map.entry("combat", s("arena", "Garde ton arme de classe en main et observe les attaques ennemies.", "Combine déplacements, attaques et compétences. Le Paladin dispose de sa garde au marteau.", "Récupère les récompenses de tes victoires et prépare le prochain combat.", "mmorpg:epee_recrue", "mmorpg:masse_garde", "mmorpg:potion_soin_mineure")),
        Map.entry("inventaire", s("market", "Ouvre le personnage pour consulter ton équipement et ton inventaire.", "Équipe tes sacs dans les emplacements prévus pour augmenter ta capacité.", "Range tes objets ; vide les cases d'un sac avant de le retirer.", "mmorpg:epee_recrue", "minecraft:chest", "mmorpg:potion_soin_mineure")),
        Map.entry("quetes-hebdomadaires", s("guide", "Consulte le panneau des quêtes hebdomadaires au spawn.", "Choisis une mission disponible et suis ses objectifs.", "Termine-la puis récupère sa récompense avant le renouvellement des missions.", "minecraft:book", "mmorpg:pioche_debutant", "minecraft:gold_ingot")),
        Map.entry("donjons", s("portal", "Prépare ton équipement et ton groupe. Le meneur décide du départ.", "Traverse le portail du donjon pour rejoindre son instance avec ton groupe.", "Bats les ennemis et le boss, puis sors pour consulter le bilan de l'expédition.", "mmorpg:epee_recrue", "mmorpg:potion_soin_mineure", "mmorpg:excalibur_celeste")),
        Map.entry("arenes", s("arena", "Inscris-toi dans une arène de ta tranche de niveau. Tu restes libre pendant l'attente.", "Accepte l'invitation quand le match est prêt : feu en 5 contre 5, dunes en 3 contre 3.", "Frappe le cristal pour le capturer et protège-le. Les éliminations rapportent aussi des points.", "mmorpg:epee_recrue", "minecraft:amethyst_shard", "mmorpg:excalibur_celeste")),
        Map.entry("recompenses-pvp", s("market", "Participe aux matchs d'arène pour progresser dans la compétition.", "Consulte les récompenses de l'Intendant des arènes.", "Vérifie les conditions, puis échange tes points contre l'équipement souhaité.", "mmorpg:epee_recrue", "minecraft:gold_nugget", "mmorpg:excalibur_celeste")),
        Map.entry("metiers", s("mine", "Prépare l'outil adapté au métier que tu souhaites exercer.", "Rejoins une zone de récolte et utilise ton outil sur les ressources.", "Rapporte les matériaux à la forge. Continue à pratiquer pour progresser.", "mmorpg:pioche_debutant", "mmorpg:ferraille_gobeline", "mmorpg:epee_recrue")),
        Map.entry("peche", s("water", "Équipe une canne et trouve un point d'eau où la pêche est autorisée.", "Lance ta ligne, observe la touche et ramène ta prise au bon moment.", "Consulte les poissons obtenus et leurs usages dans le catalogue.", "minecraft:fishing_rod", "minecraft:cod", "minecraft:salmon")),
        Map.entry("economie", s("market", "Récolte des ressources et gagne de l'or pendant tes aventures.", "Compare les offres des marchands et de l'hôtel des ventes.", "Vends les objets sélectionnés dans ton inventaire ou conserve-les dans ta banque.", "mmorpg:ferraille_gobeline", "minecraft:gold_ingot", "minecraft:chest")),
        Map.entry("echanges", s("market", "Propose un échange à un autre joueur et attends son accord.", "Place tes objets et vérifie ce que l'autre joueur propose.", "Validez tous les deux le contenu : l'échange est effectué ensemble.", "mmorpg:epee_recrue", "mmorpg:potion_soin_mineure", "minecraft:emerald")),
        Map.entry("guildes-groupes", s("guild", "Crée ou rejoins une guilde en acceptant son invitation. Un groupe est une équipe distincte.", "Contribuez à la banque et à l'expérience de guilde, puis affrontez les gardiens d'Yggdrasil.", "Débloquez les paliers de guilde et activez les buffs pour tous les membres.", "minecraft:gold_ingot", "minecraft:oak_sapling", "mmorpg:marteau_egide")),
        Map.entry("coffres-boutique", s("market", "Consulte les coffres disponibles et leurs conditions d'ouverture.", "Utilise la clé correspondant au coffre et laisse l'ouverture se terminer.", "La récompense rejoint ton inventaire. Vérifie-la avant la prochaine ouverture.", "minecraft:chest", "minecraft:tripwire_hook", "mmorpg:epee_recrue")),
        Map.entry("montures-cosmetiques", s("mount", "Débloque une monture avec son sceau, puis ouvre ta collection.", "Invoque une monture possédée dans une zone autorisée.", "Voyage avec elle ; les montures ne sont pas autorisées à l'intérieur des donjons.", "minecraft:saddle", "minecraft:amethyst_shard", "minecraft:saddle")),
        Map.entry("succes-titres", s("guide", "Découvre les succès en explorant les différentes activités du serveur.", "Remplis les conditions affichées pour débloquer de nouveaux titres.", "Sélectionne un titre débloqué pour personnaliser ton personnage.", "minecraft:book", "minecraft:amethyst_shard", "minecraft:gold_ingot")),
        Map.entry("catalogue-competences", s("guide", "Choisis ta classe pour consulter ses compétences.", "Lis les effets, les coûts et les temps de recharge.", "Construis une barre de sorts adaptée à ton rôle dans le groupe.", "mmorpg:baton_apprenti", "mmorpg:potion_mana_mineure", "mmorpg:baton_archimage")),
        Map.entry("catalogue-armes", s("forge", "Les armes de départ ont une silhouette simple et fonctionnelle.", "Le niveau et la rareté apportent des matériaux et des détails plus élaborés.", "Les armes de haut niveau deviennent des pièces d'exception. Vérifie toujours leur classe.", "mmorpg:epee_recrue", "mmorpg:baton_archimage", "mmorpg:excalibur_celeste")),
        Map.entry("commandes-aide", s("guide", "Le menu rassemble les activités et les informations utiles.", "Ouvre U pour déplacer, agrandir ou masquer les éléments de ton interface.", "Consulte la fiche écrite pour retrouver les commandes et raccourcis disponibles.", "minecraft:book", "minecraft:compass", "minecraft:map"))
    );
    /** Titres courts des trois étapes de chaque page (affichés en grand, au-dessus de l'explication). */
    public static final Map<String, String[]> TITLES = Map.ofEntries(
        Map.entry("premiers-pas", new String[]{"Rencontre Flammèche","Accepte la mission","Rapporte et récupère"}),
        Map.entry("forge", new String[]{"Réunis les matériaux","Ouvre la Forge","Fabrique et équipe"}),
        Map.entry("classes", new String[]{"Trouve les maîtres","Teste leurs styles","Choisis ta classe"}),
        Map.entry("competences", new String[]{"Choisis un sort","Place-le dans la barre","Lance et attends"}),
        Map.entry("combat", new String[]{"Arme en main","Attaque et sorts","Récupère le butin"}),
        Map.entry("inventaire", new String[]{"Ouvre ton personnage","Équipe tes sacs","Range tes objets"}),
        Map.entry("quetes-hebdomadaires", new String[]{"Lis le panneau","Choisis une mission","Réclame la récompense"}),
        Map.entry("donjons", new String[]{"Prépare le groupe","Franchis le portail","Bats le boss"}),
        Map.entry("arenes", new String[]{"Inscris-toi","Accepte le match","Capture le cristal"}),
        Map.entry("recompenses-pvp", new String[]{"Combats en arène","Va voir l'Intendant","Échange tes points"}),
        Map.entry("metiers", new String[]{"Prends l'outil","Va récolter","Rapporte à la forge"}),
        Map.entry("peche", new String[]{"Équipe la canne","Lance et attends","Ramène ta prise"}),
        Map.entry("economie", new String[]{"Gagne de l'or","Compare les prix","Vends ou garde"}),
        Map.entry("echanges", new String[]{"Propose l'échange","Place tes objets","Validez ensemble"}),
        Map.entry("guildes-groupes", new String[]{"Rejoins une guilde","Contribuez ensemble","Débloquez les buffs"}),
        Map.entry("coffres-boutique", new String[]{"Choisis un coffre","Utilise la clé","Prends ta récompense"}),
        Map.entry("montures-cosmetiques", new String[]{"Débloque le sceau","Invoque ta monture","Voyage"}),
        Map.entry("succes-titres", new String[]{"Explore","Remplis les conditions","Choisis un titre"}),
        Map.entry("catalogue-competences", new String[]{"Choisis ta classe","Lis les sorts","Compose ta barre"}),
        Map.entry("catalogue-armes", new String[]{"Armes de départ","Montée en rareté","Pièces d'exception"}),
        Map.entry("commandes-aide", new String[]{"Ouvre le menu","Presse U","Consulte la fiche"})
    );
}
