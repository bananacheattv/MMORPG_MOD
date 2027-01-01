package com.mmorpg.world;

import com.mmorpg.registry.ModBlocks;
import com.mmorpg.registry.ModEntities;
import com.mmorpg.registry.ModItems;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.ChestBlockEntity;
import net.minecraft.world.level.block.entity.SpawnerBlockEntity;
import net.minecraft.world.level.block.state.BlockState;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

/** Generation de donjons thematiques et de places de ville, relies au reseau de teleportation. */
public final class DungeonBuilder {
    private DungeonBuilder() {
    }

    /** Peuple d'un donjon : ses monstres et son boss. */
    public enum Famille {
        GOBELINS("gobelin_chef_de_guerre", "gobelin_cogneur", "gobelin_surineur", "gobelin_archer", "gobelin_chaman", "gobelin_artificier"),
        ACIDE("matriastre", "pallastre", "ailestre", "bourdastre", "scolastre", "veneflore"),
        DESERT("pharaos", "chacalos", "sablarcos", "scorpios", "embaumos", "vautros"),
        FEU("volcarion", "djinnar", "magmasaure", "corbrase", "serpyre", "molossard"),
        GLACE("borealis", "cervigel", "yetigel", "oursigel", "hermigel", "harfangel"),
        NEANT("nihilarque", "dracith", "necrith", "golith", "javelith", "fendith");

        final String boss;
        final List<String> mobs;

        Famille(String boss, String... mobs) {
            this.boss = boss;
            this.mobs = List.of(mobs);
        }
    }

    /**
     * Les vingt donjons, par niveau. Le plan de chacun (architecture, epreuves, coffres) est dans data/mmorpg/donjons/&lt;id&gt;.dj, dessine par
     * tools/aeloria_worlds/moxel/donjons. Nouveau donjon : l'ajouter a la fin (la place des exemplaires depend de l'ordre).
     */
    public enum DungeonType {
        MINE_AMETHYSTE("mine_amethyste", "Mine d'Améthyste", 5, Famille.GOBELINS, "gobelin_cogneur", 0xB57BFF, "Les gobelins ont creusé trop loin, là où la pierre chante",
                List.of("ferraille_gobeline", "fourrure_sombre", "ecorce_ancienne")),
        CRYPTE_GOBELINE("crypte_gobeline", "Crypte Gobeline", 10, Famille.GOBELINS, "gobelin_chaman", 0x7FBF5A, "Un tertre royal pillé, étayé et transformé en repaire",
                List.of("oreille_gobelin", "soie_araignee", "croc_loup")),
        GALION_BRUMES("galion_brumes", "Galion des Brumes", 15, Famille.GOBELINS, "gobelin_artificier", 0x5FA8C8, "Un navire échoué dans une grotte marine, encore plein de poudre",
                List.of("acier_orc", "insigne_bandit", "carapace_cuivre")),
        GROTTE_MYCELIENNE("grotte_mycelienne", "Grotte Mycélienne", 20, Famille.ACIDE, "bourdastre", 0x5FE0C0, "Une forêt de champignons lumineux que rien n'a jamais fauchée",
                List.of("mucus_acide", "venin_marais", "chapeau_luisant")),
        JARDINS_SUSPENDUS("jardins_suspendus", "Jardins Suspendus", 25, Famille.ACIDE, "veneflore", 0x8FD86A, "Des serres royales rendues aux ronces et aux essaims",
                List.of("seve_lumineuse", "defense_ronce", "ecorce_ancienne")),
        TOMBEAU_SABLES("tombeau_sables", "Tombeau des Sables", 30, Famille.DESERT, "embaumos", 0xE8C060, "Un roi y pose ses questions depuis trois mille ans",
                List.of("bandelette_ancienne", "dard_scorpion", "os_maudit")),
        CATACOMBES("catacombes", "Catacombes de la Liche", 35, Famille.NEANT, "necrith", 0xA070E0, "Une cathédrale sous la terre, où les morts tiennent l'orgue",
                List.of("fragment_ossuaire", "relique_funeraire", "ichor_cryptes", "voile_spectral")),
        FORGE_NAINE("forge_naine", "Forge des Profondeurs", 40, Famille.FEU, "magmasaure", 0xFF9A40, "Les marteaux battent toujours, mais plus aucun nain ne les tient",
                List.of("acier_orc", "defense_orc", "noyau_flamme")),
        MANOIR_HANTE("manoir_hante", "Manoir des Soupirs", 45, Famille.NEANT, "javelith", 0x9A6BB0, "Les invités du dernier bal n'ont jamais quitté la salle",
                List.of("poussiere_ame", "voile_spectral", "phylactere_liche")),
        TEMPLE_JADE("temple_jade", "Temple de Jade", 50, Famille.DESERT, "vautros", 0x55C98A, "Mille marches, neuf portes et une seule réponse juste",
                List.of("queue_renard", "defense_orc", "cristal_arcanique")),
        LABORATOIRE_ACIDE("laboratoire_acide", "Laboratoire Corrompu", 55, Famille.ACIDE, "scolastre", 0xA8E030, "L'expérience a réussi ; les alchimistes, eux, ont fondu",
                List.of("glande_venin", "perle_acide", "cristal_arcanique")),
        FORTERESSE_INFERNALE("forteresse_infernale", "Forteresse Infernale", 60, Famille.FEU, "djinnar", 0xFF6A30, "Une citadelle de braise suspendue au-dessus de la fournaise",
                List.of("noyau_flamme", "braise_djinn", "cendre_ardente")),
        TEMPLE_ENGLOUTI("temple_englouti", "Temple Englouti", 65, Famille.GLACE, "hermigel", 0x40C0D0, "La mer garde le temple, et le temple garde la mer",
                List.of("ecaille_hydre", "croc_wyrm", "eclat_givre")),
        BIBLIOTHEQUE_ARCANIQUE("bibliotheque_arcanique", "Bibliothèque Arcanique", 70, Famille.NEANT, "necrith", 0x7080FF, "Les livres s'y lisent entre eux et n'aiment pas les visiteurs",
                List.of("poussiere_etoile", "eclat_astral", "essence_neant")),
        COLISEE_MARBRE("colisee_marbre", "Colisée des Champions", 75, Famille.DESERT, "chacalos", 0xFFD890, "Le public est parti depuis des siècles, les jeux continuent",
                List.of("defense_orc", "sang_orc", "coeur_racine")),
        SANCTUAIRE_GLACE("sanctuaire_glace", "Sanctuaire Glacé", 80, Famille.GLACE, "yetigel", 0x8FD8FF, "Un palais de givre où le rayon de lune sert de clé",
                List.of("eclat_givre", "carapace_givree", "fourrure_polaire")),
        TOUR_HORLOGE("tour_horloge", "Tour de l'Horloge", 85, Famille.FEU, "molossard", 0xE0A050, "Chaque rouage est un piège, chaque heure une porte",
                List.of("noyau_flamme", "coeur_infernal", "poudre_astrale")),
        TEMPLE_TEMPETES("temple_tempetes", "Temple des Tempêtes", 90, Famille.GLACE, "harfangel", 0xB0C8FF, "Des îles de marbre tenues ensemble par la foudre",
                List.of("ecaille_boreale", "eclat_fracture", "plume_harpie")),
        CITE_SILENCE("cite_silence", "Cité du Silence", 95, Famille.NEANT, "fendith", 0x30A0A0, "Personne ne parle dans la cité engloutie sous la roche",
                List.of("essence_neant", "coeur_glace_eternelle", "plaque_fracturee")),
        CITADELLE_NEANT("citadelle_neant", "Citadelle du Néant", 100, Famille.NEANT, "golith", 0xC080FF, "Au bord du monde, une couronne flotte au-dessus du vide",
                List.of("essence_neant", "pupille_chaos", "plaque_neant", "coeur_glace_eternelle"));

        public final String id;
        public final String label;
        public final int level;
        /** Cles des monstres, du champion et du boss. */
        public final List<String> mobs;
        public final String elite;
        public final String boss;
        public final int color;
        public final String lore;
        /** Piste d'ambiance propre au donjon (assets/mmorpg/sounds/music/donjon_<id>.ogg, voir tools/build_music.py). */
        public final String music;
        public final List<String> loot;

        /** Boss propres a un donjon (un par donjon, faits un par un). */
        private static final class BossPropre {   // classe a part : un enum ne peut pas lire ses statiques dans son constructeur
            static final java.util.Map<String, String> MAP = java.util.Map.ofEntries(      // ofEntries : plus de 10 donjons
                    java.util.Map.entry("mine_amethyste", "geodrax"), java.util.Map.entry("galion_brumes", "morvran"),
                    java.util.Map.entry("grotte_mycelienne", "mycorhize"), java.util.Map.entry("jardins_suspendus", "ronceraine"),
                    java.util.Map.entry("catacombes", "vesperal"), java.util.Map.entry("forge_naine", "fornax"),
                    java.util.Map.entry("manoir_hante", "ysolde"), java.util.Map.entry("temple_jade", "jadeon"),
                    java.util.Map.entry("laboratoire_acide", "alchimere"), java.util.Map.entry("temple_englouti", "thalassar"),
                    java.util.Map.entry("bibliotheque_arcanique", "palimpseste"),
                    java.util.Map.entry("colisee_marbre", "invictus"),
                    java.util.Map.entry("tour_horloge", "cadran"),
                    java.util.Map.entry("temple_tempetes", "cyclone"),
                    java.util.Map.entry("cite_silence", "silence"));
        }

        /** Mobs exclusifs de chaque donjon (cinq par donjon, faits un par un, jamais en open world) : ils remplacent ceux de la famille. */
        private static final class MobsPropres {
            static final java.util.Map<String, List<String>> MAP = java.util.Map.ofEntries(
                    java.util.Map.entry("manoir_hante", List.of("valseur", "lustrelle", "majordome", "cadrevif", "heaumevide")),
                    java.util.Map.entry("mine_amethyste", List.of("picassier", "cristalope", "drusier", "lanterneux", "chauvelame")),
                    java.util.Map.entry("crypte_gobeline", List.of("mousserain", "ratelier", "chandeleur", "malletier", "fossoyeur")),
                    java.util.Map.entry("galion_brumes", List.of("noyeur", "crabesque", "mortier", "goelande", "brumelin")),
                    java.util.Map.entry("grotte_mycelienne", List.of("sporgeon", "truffard", "sporelin", "filandre", "morillon")),
                    java.util.Map.entry("jardins_suspendus", List.of("topiaire", "ronceline", "libellame", "mantaflore", "fontainier")),
                    java.util.Map.entry("tombeau_sables", List.of("scarabor", "sphinxet", "ushabti", "uraeus", "horakhet")),
                    java.util.Map.entry("catacombes", List.of("chantre", "gargouillard", "flagellant", "ossecolosse", "encensier")),
                    java.util.Map.entry("forge_naine", List.of("enclumier", "soufflet", "rivetier", "fondeur", "runegarde")),
                    java.util.Map.entry("temple_jade", List.of("lionjade", "vulpenne", "carpelong", "jademoine", "lampion")),
                    java.util.Map.entry("laboratoire_acide", List.of("homoncule", "cuvard", "alambique", "chimerat", "gelatide")),
                    java.util.Map.entry("forteresse_infernale", List.of("diablotin", "geolier", "balistar", "cendrier", "taurebrase")),
                    java.util.Map.entry("temple_englouti", List.of("murenoir", "tritonide", "medusel", "nautilame", "abyssin")),
                    java.util.Map.entry("bibliotheque_arcanique", List.of("grimoirin", "encrelin", "relieur", "plumacier", "astrolabe")),
                    java.util.Map.entry("colisee_marbre", List.of("retiaire", "myrmillon", "fauvarene", "sagittaure", "aquilin")),
                    java.util.Map.entry("sanctuaire_glace", List.of("givrelame", "aurorine", "vitrailline", "cryolithe", "glasonneur")),
                    java.util.Map.entry("tour_horloge", List.of("rouagier", "pendulier", "coucoulame", "remontoir", "chronophage")),
                    java.util.Map.entry("temple_tempetes", List.of("foudrelin", "cumulon", "tonnerrolithe", "griffoudre", "tempestaire")),
                    java.util.Map.entry("cite_silence", List.of("ecouteur", "chuchoteur", "ameporteur", "tisselaine", "taciturne")),
                    java.util.Map.entry("citadelle_neant", List.of("purpurgarde", "chorusier", "abymite", "oracline", "vidaraigne")));

            /** Champion de chaque donjon qui a ses mobs : son plus gros. */
            static final java.util.Map<String, String> ELITE = java.util.Map.ofEntries(
                    java.util.Map.entry("mine_amethyste", "picassier"), java.util.Map.entry("crypte_gobeline", "fossoyeur"), java.util.Map.entry("galion_brumes", "crabesque"),
                    java.util.Map.entry("grotte_mycelienne", "truffard"), java.util.Map.entry("jardins_suspendus", "fontainier"), java.util.Map.entry("tombeau_sables", "horakhet"),
                    java.util.Map.entry("catacombes", "ossecolosse"), java.util.Map.entry("forge_naine", "enclumier"), java.util.Map.entry("manoir_hante", "heaumevide"),
                    java.util.Map.entry("temple_jade", "lionjade"), java.util.Map.entry("laboratoire_acide", "cuvard"),
                    java.util.Map.entry("forteresse_infernale", "taurebrase"),
                    java.util.Map.entry("temple_englouti", "abyssin"),
                    java.util.Map.entry("bibliotheque_arcanique", "relieur"),
                    java.util.Map.entry("colisee_marbre", "myrmillon"),
                    java.util.Map.entry("sanctuaire_glace", "glasonneur"),
                    java.util.Map.entry("tour_horloge", "pendulier"), java.util.Map.entry("temple_tempetes", "tonnerrolithe"),
                    java.util.Map.entry("cite_silence", "ecouteur"), java.util.Map.entry("citadelle_neant", "purpurgarde"));
        }

        DungeonType(String id, String label, int level, Famille famille, String elite, int color, String lore, List<String> loot) {
            this.id = id;
            this.label = label;
            this.level = level;
            this.mobs = MobsPropres.MAP.getOrDefault(id, famille.mobs);      // la famille ne sert qu'aux donjons sans mobs a eux
            this.boss = BossPropre.MAP.getOrDefault(id, famille.boss);   // boss propre au donjon, sinon celui de la famille
            this.elite = MobsPropres.ELITE.getOrDefault(id, elite);
            this.color = color;
            this.lore = lore;
            this.music = id;
            this.loot = loot;
        }

        public static DungeonType byId(String id) {
            for (DungeonType t : values()) if (t.id.equalsIgnoreCase(id)) return t;
            return null;
        }
    }

    private static void set(ServerLevel level, BlockPos p, BlockState s) {
        level.setBlock(p, s, Block.UPDATE_CLIENTS);
    }

    public static void spawner(ServerLevel level, BlockPos p, EntityType<?> type, RandomSource r) {
        set(level, p, Blocks.SPAWNER.defaultBlockState());
        BlockEntity be = level.getBlockEntity(p);
        if (be instanceof SpawnerBlockEntity spawner) {
            spawner.setEntityId(type, r);
            spawner.setChanged();
        }
    }

    public static void chest(ServerLevel level, BlockPos p, List<ItemStack> items, RandomSource r) {
        set(level, p, com.mmorpg.registry.ModBlocks.DUNGEON_CHEST.get().defaultBlockState());
        if (level.getBlockEntity(p) instanceof ChestBlockEntity chest) {
            for (ItemStack s : items) {
                int slot = r.nextInt(27);
                for (int i = 0; i < 27 && !chest.getItem(slot).isEmpty(); i++) slot = (slot + 1) % 27;
                chest.setItem(slot, s);
            }
            chest.setChanged();
        }
    }

    public static List<ItemStack> roomLoot(DungeonType t, RandomSource r, boolean boss) {
        List<ItemStack> l = new ArrayList<>();
        l.add(new ItemStack(ModItems.PIECE_OR.get(), 5 + r.nextInt(10) + t.level / 3));
        for (String id : t.loot) {
            if (r.nextBoolean()) l.add(new ItemStack(ModItems.get(id), 1 + r.nextInt(3)));
        }
        l.add(new ItemStack(t.level >= 50 ? ModItems.POTION_SOIN_MAJEURE.get() : t.level >= 20 ? ModItems.POTION_SOIN.get() : ModItems.POTION_SOIN_MINEURE.get(), 1 + r.nextInt(3)));
        l.add(new ItemStack(t.level >= 50 ? ModItems.POTION_MANA_MAJEURE.get() : t.level >= 20 ? ModItems.POTION_MANA.get() : ModItems.POTION_MANA_MINEURE.get(), 1 + r.nextInt(2)));
        if (r.nextInt(3) == 0) l.add(new ItemStack(ModItems.PIERRE_AMELIORATION.get(), 1));
        if (boss) {
            l.add(new ItemStack(ModItems.PARCHEMIN_TELEPORTATION.get(), 2));
        }
        return l;
    }

    /**
     * Construit un donjon stylise a partir de {@code origin} (vers le sud, +Z) et enregistre son teleporteur d'entree.
     * Le plan vient de {@link com.mmorpg.dungeon.Blueprint}.
     * @return la position du teleporteur
     */
    public static BlockPos buildDungeon(ServerLevel level, BlockPos origin, DungeonType t) {
        return com.mmorpg.dungeon.StyledDungeon.build(level, origin, t);
    }

    public static BlockPos buildDungeon(ServerLevel level, BlockPos origin, DungeonType t, int difficulty) {
        return com.mmorpg.dungeon.StyledDungeon.build(level, origin, t, difficulty);
    }

    /** Petite place de ville avec teleporteur central enregistre comme Ville. */
    public static BlockPos buildCity(ServerLevel level, BlockPos origin, String name) {
        BlockPos o = origin.below();
        for (int x = -8; x <= 8; x++) {
            for (int z = -8; z <= 8; z++) {
                boolean border = Math.abs(x) == 8 || Math.abs(z) == 8;
                boolean ring = Math.abs(x) <= 2 && Math.abs(z) <= 2;
                set(level, o.offset(x, 0, z), (border ? Blocks.POLISHED_ANDESITE : ring ? Blocks.CHISELED_STONE_BRICKS : ((x + z) % 2 == 0 ? Blocks.STONE_BRICKS : Blocks.POLISHED_ANDESITE)).defaultBlockState());
                for (int y = 1; y <= 5; y++) set(level, o.offset(x, y, z), Blocks.AIR.defaultBlockState());
            }
        }
        for (int[] c : new int[][]{{-6, -6}, {6, -6}, {-6, 6}, {6, 6}}) {
            set(level, o.offset(c[0], 1, c[1]), Blocks.STONE_BRICK_WALL.defaultBlockState());
            set(level, o.offset(c[0], 2, c[1]), Blocks.STONE_BRICK_WALL.defaultBlockState());
            set(level, o.offset(c[0], 3, c[1]), Blocks.LANTERN.defaultBlockState());
        }
        BlockPos tp = o.above();
        set(level, tp, ModBlocks.TELEPORTEUR.get().defaultBlockState());
        WaypointData data = WaypointData.get(level.getServer());
        data.removeAt(level.dimension(), tp);
        data.create(level.dimension(), tp, name, WaypointData.CITY, 1, new UUID(0, 0));
        spawnNpc(level, o.offset(-4, 1, 0), com.mmorpg.entity.NpcEntity.Role.QUETES, "Aldric le Sage", 0, 270);
        spawnNpc(level, o.offset(4, 1, 0), com.mmorpg.entity.NpcEntity.Role.MARCHAND, "Brunhilde la Marchande", 1, 90);
        return tp;
    }

    /** Fait apparaitre un PNJ (Maitre des Quetes ou Marchand). */
    public static com.mmorpg.entity.NpcEntity spawnNpc(ServerLevel level, BlockPos pos, com.mmorpg.entity.NpcEntity.Role role, String name, int skin, float yaw) {
        com.mmorpg.entity.NpcEntity npc = ModEntities.NPC.get().create(level, net.minecraft.world.entity.EntitySpawnReason.COMMAND);
        if (npc == null) return null;
        npc.snapTo(pos.getX() + 0.5, pos.getY(), pos.getZ() + 0.5, yaw, 0);
        npc.setYHeadRot(yaw);
        npc.setup(role, name, skin, "");
        level.addFreshEntity(npc);
        return npc;
    }

}
