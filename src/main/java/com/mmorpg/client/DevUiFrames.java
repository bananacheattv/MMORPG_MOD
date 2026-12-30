package com.mmorpg.client;

import com.mmorpg.MMORPG;
import com.mmorpg.client.screen.*;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.nbt.CompoundTag;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Supplier;

/** Vitrine "ui_frames" : ouvre chaque interface du mod et la capture, pour verifier qu'elles ont toutes le cadre de l'inventaire. */
final class DevUiFrames {
    private static int tick = -1;
    private static final List<String> NAMES = new ArrayList<>();
    private static final List<Supplier<Screen>> SCREENS = new ArrayList<>();

    private static void add(String name, Supplier<Screen> s) {
        NAMES.add(name);
        SCREENS.add(s);
    }

    private static Screen adminPlayers(int page, String... path) {
        var data = new com.mmorpg.rpg.PlayerData();
        data.playerClass = com.mmorpg.rpg.PlayerClass.MAGE;
        data.level = 42;
        data.gold = 18250;
        data.skillRanks.put("meteor", 3);
        data.skillRanks.put("blizzard", 2);
        data.jobXp.put("mineur", 4200L);
        var tag = new CompoundTag();
        tag.putString("kind", "profile");
        tag.putString("id", "00000000-0000-0000-0000-000000000001");
        tag.putString("name", "Aelwyn");
        tag.putBoolean("online", true);
        tag.put("data", data.save());
        tag.putLong("bankGold", 12500);
        var inv = new net.minecraft.nbt.ListTag();
        for (int i = 0; i < 6; i++) {
            var e = new CompoundTag();
            e.putInt("slot", i);
            e.putString("item", i % 2 == 0 ? "minecraft:diamond" : "mmorpg:verdite");
            e.putInt("count", 8 + i);
            inv.add(e);
        }
        tag.put("inventory", inv);
        var list = new CompoundTag();
        list.putString("kind", "list");
        var players = new net.minecraft.nbt.ListTag();
        String[][] ps = {{"Aelwyn", "MAGE", "42", "1"}, {"Borin", "GUERRIER", "17", "1"}, {"Cyra", "ARCHER", "63", "0"}};
        for (int i = 0; i < ps.length; i++) {
            var e = new CompoundTag();
            e.putString("id", "00000000-0000-0000-0000-00000000000" + (i + 1));
            e.putString("name", ps[i][0]);
            e.putString("class", ps[i][1]);
            e.putInt("level", Integer.parseInt(ps[i][2]));
            e.putBoolean("online", ps[i][3].equals("1"));
            players.add(e);
        }
        list.put("players", players);
        var screen = new AdminPlayersScreen(list);
        screen.receive(tag);
        return screen.preview(page, path);
    }

    static {
        if ("pnj_ui".equals(System.getProperty("mmorpg.showcase", ""))) pnjScreens();
        add("inventory", () -> new CharacterScreen(Minecraft.getInstance().player));
        add("pause", AeloriaPauseScreen::new);
        add("admin_players", () -> adminPlayers(0));
        add("admin_players_data", () -> adminPlayers(1, "skills"));
        add("admin_players_items", () -> adminPlayers(2));
        add("admin_players_actions", () -> adminPlayers(3));
        add("moderation", () -> {
            var t = new CompoundTag();
            t.putString("kind", "state");
            t.putInt("online", 3);
            t.putInt("openReports", 2);
            var rows = new net.minecraft.nbt.ListTag();
            String[][] ps = {{"Aelwyn", "Mage niv. 42", ""}, {"Borin", "Guerrier niv. 17", "silence"}, {"Cyra", "Archer niv. 63", "prison"}};
            for (var p : ps) {
                var r = new CompoundTag();
                r.putString("a", p[0]);
                r.putString("b", p[1]);
                r.putString("c", p[2]);
                r.putString("id", "00000000-0000-0000-0000-000000000001");
                r.putString("name", p[0]);
                rows.add(r);
            }
            t.put("rows", rows);
            t.putString("tab", "players");
            return new ModerationScreen(t);
        });
        add("admin_features", () -> {
            var flags = new CompoundTag();
            for (String k : com.mmorpg.server.FeatureFlags.KEYS) flags.putBoolean(k, !k.equals("drones") && !k.equals("luckyblocks") && !k.equals("cinematique"));
            var t = new CompoundTag();
            t.put("flags", flags);
            return new AdminFeaturesScreen(t).preview(0);
        });
        add("hunt_zone", () -> {
            var t = new CompoundTag();
            t.putBoolean("selection", true);
            t.putInt("w", 120);
            t.putInt("d", 80);
            var mobs = new net.minecraft.nbt.ListTag();
            for (String k : new String[]{"gobelin", "mousseux", "sanglier_ronce", "archer_sylvestre", "loup_sombre", "crapaud_venimeux", "limace_acide", "osselet", "araignee_os", "garde_funeraire"}) mobs.add(net.minecraft.nbt.StringTag.valueOf(k));
            t.put("mobs", mobs);
            var zs = new net.minecraft.nbt.ListTag();
            var z = new CompoundTag();
            z.putString("id", "prairies");
            z.putString("nom", "Prairies d'Aeloria");
            z.putInt("min", 1);
            z.putInt("max", 18);
            z.putBoolean("actif", true);
            z.putInt("mobs", 5);
            zs.add(z);
            t.put("zones", zs);
            return new HuntZoneScreen(t).preview();
        });
        add("jobs", JobsScreen::new);
        add("achievements", () -> {
            var d = ClientData.DATA;
            d.counters.put("level", 27L);
            int n = 0;
            for (var ach : com.mmorpg.achievement.Achievement.all().values()) if (n++ % 2 == 0 && ach.target() <= 25) d.achievements.put(ach.id(), System.currentTimeMillis());
            AchievementsScreen.previewTitles(false);
            return new AchievementsScreen();
        });
        add("achievements_titres", () -> { AchievementsScreen.previewTitles(true); return new AchievementsScreen(); });
        add("skills", () -> {
            var d = ClientData.DATA;
            d.playerClass = com.mmorpg.rpg.PlayerClass.MAGE;
            d.level = 34;
            ClientData.skillPoints = 2;
            int n = 0;
            for (var sk : com.mmorpg.skill.Skills.forClass(d.playerClass)) { if (d.level >= sk.unlockLevel) d.skillRanks.put(sk.id, 1 + (n++ % 3)); }
            var list = com.mmorpg.skill.Skills.forClass(d.playerClass);
            for (int i = 0; i < Math.min(4, list.size()); i++) if (!list.get(i).passive) d.skillBar[i] = list.get(i).id;
            return new SkillsScreen();
        });
        add("talents", () -> { TalentsScreen.previewSpec = false; return new TalentsScreen(); });
        add("talents_spec", () -> { TalentsScreen.previewSpec = true; return new TalentsScreen(); });
        add("journal", JournalScreen::new);
        add("job_detail", () -> new JobDetailScreen(com.mmorpg.job.Job.values()[0], 1));
        add("quests", () -> { ClientData.quests = sampleQuests(); return new QuestLogScreen(); });
        add("party", () -> { ClientData.party = new CompoundTag(); return new PartyScreen(); });
        add("party_groupe", () -> {
            var t = new CompoundTag();
            t.putBoolean("isLeader", true);
            var l = new net.minecraft.nbt.ListTag();
            Object[][] ms = {{"VisualChecks", 2, 42, true, true}, {"Lyra", 3, 38, true, false}, {"Borin", 1, 45, true, false}, {"Kael", 4, 40, false, false}};
            for (var m : ms) {
                var e = new CompoundTag();
                e.putString("name", (String) m[0]); e.putInt("class", (int) m[1]); e.putInt("level", (int) m[2]);
                e.putBoolean("online", (boolean) m[3]); e.putBoolean("leader", (boolean) m[4]);
                e.putFloat("hp", 0.4f + 0.15f * (int) m[1]); e.putFloat("mana", 0.9f - 0.1f * (int) m[1]);
                l.add(e);
            }
            t.put("members", l);
            ClientData.party = t;
            return new PartyScreen();
        });
        add("pets", PetsScreen::new);
        add("mounts", MountsScreen::new);
        add("cosmetics", CosmeticsScreen::new);
        add("bestiary", () -> {
            if (ClientData.mobInfo.isEmpty()) ClientData.mobInfo = com.mmorpg.server.BestiaryInfo.build();
            var keys = new java.util.ArrayList<>(ClientData.mobInfo.keySet());
            java.util.Collections.sort(keys);
            for (int i = 0; i < keys.size(); i++) if (i % 3 != 2) ClientData.DATA.kills.put(keys.get(i), 3 + i * 7);
            String best = null;
            for (String k : keys) if (ClientData.DATA.kills.containsKey(k) && !ClientData.mobInfo.getCompoundOrEmpty(k).getBooleanOr("boss", false)
                    && (best == null || ClientData.mobInfo.getCompoundOrEmpty(k).getListOrEmpty("drops").size() > ClientData.mobInfo.getCompoundOrEmpty(best).getListOrEmpty("drops").size())) best = k;
            if (best != null) BestiaryScreen.select(best);
            return new BestiaryScreen();
        });
        add("wiki", WikiScreen::new);
        add("wiki_fiche", () -> new WikiScreen("catalogue-armes"));
        add("class_select", ClassSelectScreen::new);
        add("weekly", () -> {
            var data = new CompoundTag();
            data.putLong("reset", 3 * 86400L + 4 * 3600L);
            data.putInt("doneCount", 1);
            var tiers = new net.minecraft.nbt.ListTag();
            String[] names = {"Facile", "Difficile", "Très difficile"};
            for (int i = 0; i < 3; i++) {
                var q = new CompoundTag();
                q.putInt("tier", i);
                q.putInt("state", i);
                q.putBoolean("completable", i == 1);
                q.putString("tierName", names[i]);
                q.putString("name", "Chasseur de la semaine");
                var objs = new net.minecraft.nbt.ListTag();
                var o = new CompoundTag();
                o.putString("type", i == 2 ? "collect" : "kill");
                o.putString("target", i == 2 ? "minecraft:diamond" : "*");
                o.putInt("count", 10 * (i + 1));
                o.putInt("progress", 4 * i);
                objs.add(o);
                q.put("objectives", objs);
                var rw = new CompoundTag();
                rw.putLong("gold", 500L * (i + 1));
                rw.putLong("xp", 1200L * (i + 1));
                q.put("rewards", rw);
                tiers.add(q);
            }
            data.put("tiers", tiers);
            return new WeeklyQuestScreen(data);
        });
        add("trade", () -> {
            var data = new CompoundTag();
            data.putString("partner", "Aelwyn");
            data.putString("status", "En attente de confirmation");
            data.putLong("myGold", 250);
            data.putLong("theirGold", 100);
            data.putLong("wallet", 1800);
            return new TradeScreen(data);
        });
        add("trade_offres", () -> {
            hdvStock();
            var ops = net.minecraft.resources.RegistryOps.create(net.minecraft.nbt.NbtOps.INSTANCE, Minecraft.getInstance().level.registryAccess());
            var inv = Minecraft.getInstance().player.getInventory();
            var data = new CompoundTag();
            data.putString("partner", "Lyra");
            data.putLong("myGold", 2500);
            data.putLong("theirGold", 12000);
            data.putLong("wallet", 54475);
            data.putBoolean("theirReady", true);
            for (String key : new String[]{"mine", "theirs"}) {
                var list = new net.minecraft.nbt.ListTag();
                for (int i = 0; i < (key.equals("mine") ? 3 : 5); i++) {
                    int slot = key.equals("mine") ? 10 + i * 2 : 12 + i;
                    var e = new CompoundTag();
                    e.putInt("slot", slot);
                    e.put("stack", net.minecraft.world.item.ItemStack.OPTIONAL_CODEC.encodeStart(ops, inv.getItem(slot)).getOrThrow());
                    list.add(e);
                }
                data.put(key, list);
            }
            return new TradeScreen(data);
        });
        add("bank", () -> {
            var data = new CompoundTag();
            data.putLong("bank", 12500);
            data.putLong("wallet", 830);
            data.putInt("level", 3);
            return new BankScreen(data);
        });
        add("forge", () -> new ForgeScreen(net.minecraft.core.BlockPos.ZERO));
        add("dungeons", () -> {
            var data = new CompoundTag();
            data.putInt("playerLevel", 30);
            var list = new net.minecraft.nbt.ListTag();
            String[][] ds = {{"crypte_gobeline", "Crypte gobeline", "10"}, {"catacombes", "Catacombes", "30"}, {"forteresse_infernale", "Forteresse infernale", "50"}};
            for (var d : ds) {
                var e = new CompoundTag();
                e.putString("id", d[0]);
                e.putString("label", d[1]);
                e.putInt("level", Integer.parseInt(d[2]));
                e.putString("lore", "Un donjon rien que pour vous et votre groupe.");
                for (int k = 0; k < 3; k++) e.putString("variant" + k, "Variante " + k);
                list.add(e);
            }
            data.put("dungeons", list);
            return new DungeonMasterScreen(data);
        });
        add("auction", () -> {
            var screen = new AuctionScreen(auctionData());
            screen.previewTab(0);
            return screen;
        });
        add("auction_sell", () -> {
            var screen = new AuctionScreen(auctionData());
            screen.previewTab(1);
            return screen;
        });
        add("auction_mine", () -> {
            var screen = new AuctionScreen(auctionData());
            screen.previewTab(2);
            return screen;
        });
        add("store", () -> new PremiumStoreScreen(DevShowcase.expansionStore()));
        add("lucky", () -> {
            var data = new CompoundTag();
            data.putInt("tier", 2);
            data.put("table", com.mmorpg.server.AdventureLoot.preview(com.mmorpg.block.LuckyTier.of(2).id));
            return new LuckyBlockScreen(data);
        });
        add("crate", () -> {
            var data = new CompoundTag();
            data.putInt("tier", 4);
            data.putInt("keys", 0);
            data.put("table", com.mmorpg.server.AdventureLoot.preview(com.mmorpg.block.crate.CrateTier.EPIQUE.table()));
            return new CrateScreen(data);
        });
        add("crate_result", () -> {
            var data = new CompoundTag();
            data.putInt("tier", 4);
            data.putInt("keys", 2);
            data.put("table", com.mmorpg.server.AdventureLoot.preview(com.mmorpg.block.crate.CrateTier.EPIQUE.table()));
            var screen = new CrateScreen(data);
            screen.previewResult();
            return screen;
        });
        add("arena", () -> {
            var data = new CompoundTag();
            data.putInt("bracket", 2);
            return new ArenaScreen(data);
        });
        add("arena_file", () -> {
            var data = new CompoundTag();
            data.putInt("bracket", 1);
            data.putBoolean("queued", true);
            data.putString("queueKind", "FEU");
            data.putInt("FEU", 7);
            data.putInt("DUNES", 2);
            data.putString("status", "Inscrit à l'Arène de feu : 7 / 10 joueurs, départ dès que c'est complet.");
            return new ArenaScreen(data);
        });
        add("guild", () -> {
            var guild = new com.mmorpg.guild.GuildStore.Guild();
            guild.name = "Les Veilleurs d’Aeloria";
            guild.level = 4;
            guild.gold = 25000;
            var self = new java.util.UUID(0, 1);
            guild.members.put(self, new com.mmorpg.guild.GuildStore.Member(self, "Aeloria", "CHEF"));
            var data = new CompoundTag();
            data.putString("self", self.toString());
            data.putString("guild", new com.google.gson.Gson().toJson(guild));
            return new GuildScreen(data);
        });
        for (int tab : new int[]{0, 1, 2, 3, 4, 5, 6, 7, 8, 9}) add("guild_tab" + tab, () -> {
            var guild = new com.mmorpg.guild.GuildStore.Guild();
            guild.name = "Les Veilleurs d’Aeloria"; guild.level = 4; guild.gold = 25000; guild.hallLevel = 2; guild.bosses = 7;
            guild.motd = "Raid Yggdrasil samedi 20h"; guild.pins.add("Aeloria : Pas de PvP en hall"); guild.pins.add("Aeloria : Dons de matériaux ouverts");
            guild.banner = "AZUR"; guild.banner2 = "OR"; guild.bannerPattern = "COURONNE"; guild.questsDone = 12;
            guild.trophies.addAll(java.util.List.of("BOSS0", "BOSS1", "BOSS2", "QUESTS_10", "MEMBERS_10"));
            var self = new java.util.UUID(0, 1);
            guild.members.put(self, new com.mmorpg.guild.GuildStore.Member(self, "Aeloria", "CHEF"));
            String[][] more = {{"Lyra", "OFFICIER"}, {"Borin", "MEMBRE"}, {"Kael", "MEMBRE"}, {"Mira", "OFFICIER"}, {"Thorn", "MEMBRE"}};
            for (int i = 0; i < more.length; i++) { var id = new java.util.UUID(0, 10 + i); guild.members.put(id, new com.mmorpg.guild.GuildStore.Member(id, more[i][0], more[i][1])); }
            guild.history.add("2026-11-03T18:20:00Z · Lyra est promue officière");
            guild.history.add("2026-11-02T21:05:00Z · Gardien 3 vaincu (Orméa, Voile des Cieux)");
            guild.activity.put(self, new com.mmorpg.guild.GuildStore.Activity());
            guild.activity.get(self).lastSeen = System.currentTimeMillis(); guild.activity.get(self).gold = 15000; guild.activity.get(self).kills = 340; guild.activity.get(self).quests = 5;
            com.mmorpg.guild.GuildExtras.roll(guild);
            guild.quests.get(0).progress = guild.quests.get(0).target / 2; guild.quests.get(1).done = true; guild.quests.get(1).progress = guild.quests.get(1).target;
            guild.history.add(0, "2026-11-04T10:00:00Z · Aeloria dépose 5000 or");
            var data = new CompoundTag();
            data.putString("self", self.toString()); data.putLong("wallet", 12000); data.putInt("vaultCount", 9); data.putInt("tab", tab);
            data.putString("guild", new com.google.gson.Gson().toJson(guild));
            return new GuildScreen(data);
        });
        add("friends", () -> {
            var data = new CompoundTag();
            data.putString("mine", "OCCUPE"); data.putString("status", "Demande envoyée à Lyra.");
            var list = new net.minecraft.nbt.ListTag();
            String[][] f = {{"Lyra", "EN_LIGNE"}, {"Borin", "ABSENT"}, {"Kael", "OCCUPE"}, {"Mira", "HORS_LIGNE"}};
            for (var e : f) { var t = new CompoundTag(); t.putString("id", java.util.UUID.randomUUID().toString()); t.putString("name", e[0]); t.putString("state", e[1]); t.putLong("seen", System.currentTimeMillis() - 86400000L); list.add(t); }
            data.put("friends", list);
            var reqs = new net.minecraft.nbt.ListTag(); var r = new CompoundTag(); r.putString("id", java.util.UUID.randomUUID().toString()); r.putString("name", "Thorn"); reqs.add(r); data.put("requests", reqs);
            return new FriendsScreen(data);
        });
    }

    /** Quetes de vitrine : une de chaque categorie, objectifs a moitie faits, une a rendre. */
    static net.minecraft.nbt.ListTag sampleQuests() {
        var list = new net.minecraft.nbt.ListTag();
        Object[][] qs = {
                {"principale", "La Flamme d'Aeloria", 12, true, false, "Flammèche vous a confié une mission : rallumer les trois brasiers du Val d'Ambre avant que la brume ne recouvre le village.", new Object[][]{{"action", "Rallumer un brasier", 3, 2}, {"kill", "*", 10, 10}, {"talk", "Parler à l'Ancien Maelis", 1, 0}}, 2400L, 750L, new String[]{"mmorpg:verdite", "minecraft:golden_apple"}},
                {"secondaire", "Des peaux pour l'hiver", 8, false, true, "Le tanneur Orvald manque de peaux pour habiller les gardes du rempart nord.", new Object[][]{{"collect", "minecraft:leather", 12, 12}}, 800L, 220L, new String[]{"minecraft:leather_chestplate"}},
                {"reputation", "Serment des Gardiens", 20, false, false, "Prouvez votre valeur à l'Ordre des Gardiens en nettoyant les ruines de Kael-Dor.", new Object[][]{{"kill", "*", 25, 9}, {"visit", "Ruines de Kael-Dor", 1, 1}}, 3600L, 1200L, new String[]{}},
                {"journaliere", "Contrat du jour : minerai", 5, false, false, "La guilde des mineurs paie bien pour du minerai frais.", new Object[][]{{"collect", "minecraft:iron_ore", 20, 6}}, 500L, 150L, new String[]{"minecraft:iron_pickaxe"}},
        };
        for (int i = 0; i < qs.length; i++) {
            Object[] q = qs[i];
            var t = new CompoundTag();
            t.putString("id", "vitrine:" + i);
            t.putString("qkind", (String) q[0]);
            t.putString("name", (String) q[1]);
            t.putInt("minLevel", (Integer) q[2]);
            t.putBoolean("tracked", (Boolean) q[3]);
            t.putBoolean("completable", (Boolean) q[4]);
            t.putBoolean("active", true);
            t.putString("desc", (String) q[5]);
            t.putString("giver", i == 1 ? "Orvald le tanneur" : "");
            var objs = new net.minecraft.nbt.ListTag();
            for (Object[] o : (Object[][]) q[6]) {
                var ot = new CompoundTag();
                ot.putString("type", (String) o[0]);
                if (o[0].equals("talk") || o[0].equals("action")) ot.putString("label", (String) o[1]); else ot.putString("target", (String) o[1]);
                ot.putInt("count", (Integer) o[2]);
                ot.putInt("progress", (Integer) o[3]);
                objs.add(ot);
            }
            t.put("objectives", objs);
            var rw = new CompoundTag();
            rw.putLong("xp", (Long) q[7]);
            rw.putLong("gold", (Long) q[8]);
            var items = new net.minecraft.nbt.ListTag();
            for (String it : (String[]) q[9]) { var e = new CompoundTag(); e.putString("item", it); e.putInt("count", it.contains("verdite") ? 3 : 1); items.add(e); }
            rw.put("items", items);
            t.put("rewards", rw);
            list.add(t);
        }
        return list;
    }

    private static CompoundTag auctionData() {
        var ops = net.minecraft.resources.RegistryOps.create(net.minecraft.nbt.NbtOps.INSTANCE, Minecraft.getInstance().level.registryAccess());
        net.minecraft.world.item.Item[] items = {net.minecraft.world.item.Items.NETHERITE_SWORD, net.minecraft.world.item.Items.BOW, net.minecraft.world.item.Items.DIAMOND_AXE,
                net.minecraft.world.item.Items.NETHERITE_CHESTPLATE, net.minecraft.world.item.Items.OAK_PLANKS, net.minecraft.world.item.Items.GOLDEN_APPLE,
                net.minecraft.world.item.Items.TRIDENT, net.minecraft.world.item.Items.CROSSBOW, net.minecraft.world.item.Items.ENDER_PEARL, net.minecraft.world.item.Items.SHIELD};
        var data = new CompoundTag();
        data.putLong("wallet", 54475);
        data.putInt("pages", 2);
        data.putInt("total", 12);
        for (String key : new String[]{"listings", "mine"}) {
            var list = new net.minecraft.nbt.ListTag();
            for (int i = 0; i < (key.equals("mine") ? 3 : items.length); i++) {
                var e = new CompoundTag();
                e.putLong("id", i + 1);
                e.putString("seller", "1Touchable");
                e.putLong("price", 315L * (i + 1) * (i + 1));
                e.putLong("left", (47L - i) * 3_600_000L);
                e.put("stack", net.minecraft.world.item.ItemStack.OPTIONAL_CODEC.encodeStart(ops, new net.minecraft.world.item.ItemStack(items[i], i == 4 ? 32 : 1)).getOrThrow());
                list.add(e);
            }
            data.put(key, list);
        }
        return data;
    }

    private DevUiFrames() {
    }

    /** Tailles de fenetre et echelles d'interface testees (0 = automatique). */
    private static int[][] CONFIGS = {{1280, 720, 2}, {1280, 720, 1}, {1280, 720, 3}, {1280, 720, 4}, {1280, 720, 0}, {854, 480, 2}, {854, 480, 0}, {1920, 1080, 0}, {1920, 1080, 3}};
    private static int cfg = -1, cfgTick, reference[];
    private static boolean pnjOnly, overflowMode;

    /** Mode debordements : toutes les interfaces hors PNJ, a 7 combinaisons resolution/echelle, toutes capturees. */
    static void overflowMode() {
        overflowMode = true;
        for (int i = NAMES.size() - 1; i >= 0; i--) if (NAMES.get(i).startsWith("pnj_")) { NAMES.remove(i); SCREENS.remove(i); }
        CONFIGS = new int[][]{{854, 480, 2}, {854, 480, 0}, {1280, 720, 2}, {1280, 720, 3}, {1280, 720, 4}, {1920, 1080, 2}, {1920, 1080, 4}};
    }

    /** Mode « ui=nom1+nom2 » : seulement les ecrans nommes (prefixes acceptes), en 1280x720 echelle 2 et 854x480 auto, tous captures. */
    static void onlyMode(String spec) {
        pnjOnly = true;
        AuctionScreen.previewNoHover = true;
        hdvScreens();
        pnjScreens();
        String[] want = spec.split("\\+");
        for (int i = NAMES.size() - 1; i >= 0; i--) {
            boolean keep = false;
            for (String w : want) keep |= NAMES.get(i).equals(w) || (w.endsWith("*") && NAMES.get(i).startsWith(w.substring(0, w.length() - 1)));
            if (!keep) { NAMES.remove(i); SCREENS.remove(i); }
        }
        CONFIGS = new int[][]{{1280, 720, 2}, {854, 480, 0}};
    }

    /** Mode hdv_ui : seulement l'hotel des ventes (onglets, fiche, tri, vente), a trois resolutions, toutes capturees. */
    static void hdvMode() {
        pnjOnly = true;
        AuctionScreen.previewNoHover = true;
        hdvScreens();
        for (int i = NAMES.size() - 1; i >= 0; i--) if (!NAMES.get(i).startsWith("hdv_")) { NAMES.remove(i); SCREENS.remove(i); }
        CONFIGS = new int[][]{{1280, 720, 2}, {1920, 1080, 0}, {854, 480, 0}};
    }

    /** Annonces de vitrine : vrais objets RPG du mod de toutes raretes, plus quelques objets vanilla. */
    private static CompoundTag hdvData(long filterCode, boolean withEarnings) {
        var ops = net.minecraft.resources.RegistryOps.create(net.minecraft.nbt.NbtOps.INSTANCE, Minecraft.getInstance().level.registryAccess());
        List<net.minecraft.world.item.ItemStack> picks = new ArrayList<>();
        var seen = new java.util.HashSet<String>();
        for (var item : net.minecraft.core.registries.BuiltInRegistries.ITEM) {
            if (item instanceof com.mmorpg.item.RpgEquipment eq) {
                String key = eq.rpgDef().slot() + ":" + eq.rpgDef().rarity();
                if (seen.add(key) && picks.size() < 9) picks.add(new net.minecraft.world.item.ItemStack(item));
            }
        }
        int mats = 0;
        for (var item : net.minecraft.core.registries.BuiltInRegistries.ITEM) {
            if (item instanceof com.mmorpg.item.RpgMaterialItem m && !(item instanceof com.mmorpg.item.RpgConsumableItem) && !(item instanceof com.mmorpg.item.ForgeScrollItem) && m.rarity().ordinal() >= 2 && mats < 2) { picks.add(new net.minecraft.world.item.ItemStack(item, 12 + mats * 20)); mats++; }
        }
        for (var item : net.minecraft.core.registries.BuiltInRegistries.ITEM) {
            if (item instanceof com.mmorpg.item.RpgConsumableItem) { picks.add(new net.minecraft.world.item.ItemStack(item, 8)); break; }
        }
        picks.add(new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.GOLDEN_APPLE, 4));
        String[] sellers = {"Lyra", "Borin", "Kael", "Mira", "Aldric", "Thorn", "1Touchable", "Sylas"};
        var data = new CompoundTag();
        data.putLong("wallet", 54475);
        data.putInt("pages", 3);
        data.putInt("page", 0);
        data.putInt("total", 27);
        data.putLong("filter", filterCode);
        data.putIntArray("counts", new int[]{27, 9, 8, 3, 5, 2});
        data.putInt("maxListings", 12);
        if (withEarnings) { data.putLong("earnings", 18240); data.putInt("returns", 1); }
        for (String key : new String[]{"listings", "mine"}) {
            var list = new net.minecraft.nbt.ListTag();
            int n = key.equals("mine") ? 4 : Math.min(10, picks.size());
            for (int i = 0; i < n; i++) {
                var st = picks.get(key.equals("mine") ? picks.size() - 1 - i * 2 : i);
                var e = new CompoundTag();
                e.putLong("id", i + 1 + (key.equals("mine") ? 100 : 0));
                e.putString("seller", sellers[i % sellers.length]);
                long rar = com.mmorpg.economy.AuctionFilter.rarity(st).ordinal() + 1;
                e.putLong("price", rar * rar * 1250L + 75L * i);
                e.putLong("left", (47L - i * 5) * 3_600_000L - i * 1_500_000L);
                e.put("stack", net.minecraft.world.item.ItemStack.OPTIONAL_CODEC.encodeStart(ops, st).getOrThrow());
                list.add(e);
            }
            data.put(key, list);
        }
        return data;
    }

    private static void hdvStock() {
        var inv = Minecraft.getInstance().player.getInventory();
        int k = 0, m = 0;
        for (var item : net.minecraft.core.registries.BuiltInRegistries.ITEM) {
            if (item instanceof com.mmorpg.item.RpgEquipment && k < 18 && (k == 0 || ((com.mmorpg.item.RpgEquipment) item).rpgDef().rarity().ordinal() != ((com.mmorpg.item.RpgEquipment) inv.getItem(8 + k).getItem()).rpgDef().rarity().ordinal()))
                inv.setItem(9 + k++, new net.minecraft.world.item.ItemStack(item));
        }
        for (var item : net.minecraft.core.registries.BuiltInRegistries.ITEM) {
            if (item instanceof com.mmorpg.item.RpgMaterialItem mat && !(item instanceof com.mmorpg.item.ForgeScrollItem) && m < 7 && mat.rarity().ordinal() >= m % 4)
                inv.setItem(9 + k + m++, new net.minecraft.world.item.ItemStack(item, 8 + m * 5));
        }
    }

    private static CompoundTag mailData() {
        var ops = net.minecraft.resources.RegistryOps.create(net.minecraft.nbt.NbtOps.INSTANCE, Minecraft.getInstance().level.registryAccess());
        var data = new CompoundTag();
        data.putLong("wallet", 54475);
        var list = new net.minecraft.nbt.ListTag();
        String[][] l = {{"Hôtel des ventes", "1", "Achat : Lame Runique x1 (vendeur Borin)", "0"}, {"Lyra", "0", "Merci pour le coup de main au donjon ! Voici ta part.", "2500"},
                {"Aeloria", "1", "Récompense de la quête hebdomadaire « Chasseur de la semaine ».", "1500"}, {"Kael", "0", "On se retrouve samedi pour le raid ?", "0"}};
        var items = new java.util.ArrayList<net.minecraft.world.item.ItemStack>();
        for (var item : net.minecraft.core.registries.BuiltInRegistries.ITEM) if (item instanceof com.mmorpg.item.RpgEquipment && items.size() < 3) items.add(new net.minecraft.world.item.ItemStack(item));
        for (int i = 0; i < l.length; i++) {
            var e = new CompoundTag();
            e.putLong("id", i + 1);
            e.putString("from", l[i][0]);
            e.putBoolean("system", l[i][1].equals("1"));
            e.putString("message", l[i][2]);
            e.putLong("gold", Long.parseLong(l[i][3]));
            e.putLong("sent", System.currentTimeMillis() - (i * 5 + 2) * 3_600_000L);
            var its = new net.minecraft.nbt.ListTag();
            if (i < 2) its.add(net.minecraft.world.item.ItemStack.OPTIONAL_CODEC.encodeStart(ops, items.get(i)).getOrThrow());
            if (i == 1) its.add(net.minecraft.world.item.ItemStack.OPTIONAL_CODEC.encodeStart(ops, new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.GOLDEN_APPLE, 3)).getOrThrow());
            e.put("items", its);
            list.add(e);
        }
        data.put("letters", list);
        return data;
    }

    private static void hdvScreens() {
        add("mail", () -> { var s = new MailScreen(mailData()); s.previewTab(0); return s; });
        add("mail_ecrire", () -> { hdvStock(); var s = new MailScreen(mailData()); s.previewTab(1); return s; });
        add("hdv_acheter", () -> { var s = new AuctionScreen(hdvData(0, true)); s.previewTab(0); s.previewSelect(3, -1, null); return s; });
        add("hdv_armes_tri", () -> { var s = new AuctionScreen(hdvData(new com.mmorpg.economy.AuctionFilter.Filter(1, 1, 3, false).encode(), false)); s.previewTab(0); s.previewSelect(1, -1, null); return s; });
        add("hdv_vendre", () -> { hdvStock(); var s = new AuctionScreen(hdvData(0, false)); s.previewTab(1); s.previewSelect(-1, 11, "4500"); return s; });
        add("hdv_mes_annonces", () -> { var s = new AuctionScreen(hdvData(0, true)); s.previewTab(2); return s; });
    }

    /** Mode pnj_ui : seulement les interfaces de PNJ, a trois resolutions, toutes capturees. */
    static void pnjMode() {
        pnjOnly = true;
        for (int i = NAMES.size() - 1; i >= 0; i--) if (!NAMES.get(i).startsWith("pnj_")) { NAMES.remove(i); SCREENS.remove(i); }
        CONFIGS = new int[][]{{854, 480, 0}, {1280, 720, 0}, {1920, 1080, 0}};
    }

    private static void pnjScreens() {
        add("pnj_quest_giver", () -> {
            var d = new CompoundTag();
            d.putString("name", "Borin · Maître artisan");
            d.putInt("completed", 5);
            d.putString("dialogue", "Une arme se mérite. Prouve ta valeur et la forge t'ouvrira ses portes, voyageur.");
            var av = new net.minecraft.nbt.ListTag();
            for (int i = 0; i < 3; i++) {
                var q = new CompoundTag();
                q.putString("id", "q" + i);
                q.putString("name", "Une arme se mérite " + (i + 1));
                q.putInt("minLevel", 5 + i);
                q.putString("description", "Rapporte du minerai de fer et de la verdite à la forge pour forger ta première arme.");
                av.add(q);
            }
            d.put("available", av);
            return new QuestGiverScreen(d);
        });
        add("pnj_shop", () -> {
            var d = new CompoundTag();
            d.putString("name", "Marchande");
            d.putString("shop", new com.google.gson.Gson().toJson(com.mmorpg.config.ShopConfig.defaults()));
            return new ShopScreen(d);
        });
        add("pnj_shop_vente", () -> {
            hdvStock();
            var d = new CompoundTag();
            d.putString("name", "Marchande");
            d.putString("shop", new com.google.gson.Gson().toJson(com.mmorpg.config.ShopConfig.defaults()));
            var sc = new ShopScreen(d);
            sc.showSellTab();
            return sc;
        });
        add("pnj_hub_guide", () -> {
            var d = new CompoundTag();
            d.putInt("guide", 0);
            d.putInt("completed", 2);
            return new HubGuideScreen(d);
        });
        add("pnj_class_master", () -> {
            var d = new CompoundTag();
            d.putInt("kind", 0);
            d.putBoolean("hasClass", true);
            return new ClassMasterScreen(d);
        });
        add("pnj_teleporter", () -> {
            var d = new CompoundTag();
            var l = new net.minecraft.nbt.ListTag();
            for (int i = 0; i < 6; i++) {
                var e = new CompoundTag();
                e.putString("name", "Destination " + (i + 1));
                e.putInt("category", i % 3);
                l.add(e);
            }
            d.put("list", l);
            return new TeleporterScreen(d);
        });
        for (int cat = 0; cat < 3; cat++) {
            final int c = cat;
            add(cat == 0 ? "pnj_pvp_store" : cat == 1 ? "pnj_pvp_store_equipement" : "pnj_pvp_store_titres", () -> {
                var d = new CompoundTag();
                d.putLong("points", 2350);
                var products = new net.minecraft.nbt.ListTag();
                for (var p : com.mmorpg.competition.PvpProgression.products()) {
                    if (p.cls() >= 0 && p.cls() != com.mmorpg.rpg.PlayerClass.TANK.ordinal()) continue;
                    var t = new CompoundTag();
                    t.putString("id", p.id()); t.putString("label", p.label()); t.putString("item", p.item()); t.putString("unlock", p.unlock());
                    t.putLong("price", p.price()); t.putInt("count", p.count()); t.putInt("level", p.level());
                    products.add(t);
                }
                d.put("products", products);
                var screen = new PvpStoreScreen(d);
                screen.selectCategory(c);
                return screen;
            });
        }
        add("pnj_quest_giver_liste", () -> {
            var d = new CompoundTag();
            d.putString("name", "Borin · Maître artisan");
            d.putInt("completed", 5);
            var all = sampleQuests();
            var active = new net.minecraft.nbt.ListTag();
            var av = new net.minecraft.nbt.ListTag();
            for (int i = 0; i < all.size(); i++) {
                var q = all.getCompoundOrEmpty(i).copy();
                if (i >= 2) { q.putBoolean("active", false); q.putBoolean("completable", false); av.add(q); } else active.add(q);
            }
            d.put("active", active);
            d.put("available", av);
            return new QuestGiverScreen(d);
        });
        add("pnj_bank", () -> {
            var d = new CompoundTag();
            d.putLong("bank", 12500);
            d.putLong("wallet", 830);
            d.putInt("level", 3);
            return new BankScreen(d);
        });
        add("pnj_forge", () -> new ForgeScreen(net.minecraft.core.BlockPos.ZERO));
        add("pnj_auction", () -> {
            var screen = new AuctionScreen(auctionData());
            screen.previewTab(0);
            return screen;
        });
    }
    private static final List<String> REPORT = new ArrayList<>();
    private static int gaps;

    private static int[] frameOf(Screen s) {
        if (s instanceof com.mmorpg.client.ui.MmoScreen m) return m.realFrame();
        if (s instanceof CharacterScreen c) return c.realFrame();
        return null;
    }

    static void tick(Minecraft mc) {
        if (mc.player == null || mc.level == null) return;
        tick++;
        if (tick < 120) return;
        int per = 8;
        if (cfg < 0 || cfgTick >= SCREENS.size() * per) {
            cfg++;
            cfgTick = 0;
            reference = null;
            if (cfg >= CONFIGS.length) {
                REPORT.add(gaps == 0 ? "OK : tous les ecrans ont le meme cadre et la meme barre" : "ECARTS : " + gaps);
                try {
                    java.nio.file.Files.write(mc.gameDirectory.toPath().resolve("ui_frames_report.txt"), REPORT);
                } catch (java.io.IOException e) {
                    MMORPG.LOGGER.error("[MMORPG][ui_frames] rapport : {}", e.toString());
                }
                MMORPG.LOGGER.info("[MMORPG][ui_frames] {}", REPORT.get(REPORT.size() - 1));
                DevShowcase.stop(mc);
                return;
            }
            var c = CONFIGS[cfg];
            mc.getWindow().setWindowed(c[0], c[1]);
            mc.options.guiScale().set(c[2]);
            mc.resizeGui();
            REPORT.add("== fenetre " + c[0] + "x" + c[1] + " echelle " + (c[2] == 0 ? "auto" : c[2]) + " (interface " + mc.getWindow().getGuiScaledWidth() + "x" + mc.getWindow().getGuiScaledHeight() + ")");
            return;
        }
        int i = cfgTick / per, step = cfgTick % per;
        cfgTick++;
        if (step == 0) {
            try {
                mc.gui.setScreen(SCREENS.get(i).get());
            } catch (Throwable t) {
                MMORPG.LOGGER.error("[MMORPG][ui_frames] {} : {}", NAMES.get(i), t.toString());
            }
        }
        if (step == 5) {
            Screen s = mc.gui.screen();
            int[] f = frameOf(s);
            if (f == null) {
                REPORT.add("  " + NAMES.get(i) + " : ecran non mesurable");
            } else {
                if (reference == null) reference = f;
                // meme position, meme taille, meme barre (les ecrans sans barre ne comparent que le cadre)
                boolean same = f[0] == reference[0] && f[1] == reference[1] && f[2] == reference[2] && f[3] == reference[3] && (f[4] == 0 || f[4] == reference[4]);
                if (!same) gaps++;
                REPORT.add("  " + NAMES.get(i) + " : cadre " + f[2] + "x" + f[3] + " en (" + f[0] + "," + f[1] + ") barre " + f[4] + (same ? "" : "   <-- ECART"));
            }
        }
        if (step == 7 && (cfg == 0 || pnjOnly || overflowMode)) DevShowcase.shot(mc, (overflowMode ? NAMES.get(i) + "_" + mc.getWindow().getWidth() + "x" + mc.getWindow().getHeight() + "_g" + mc.options.guiScale().get() : pnjOnly ? NAMES.get(i) + "_" + mc.getWindow().getWidth() + "x" + mc.getWindow().getHeight() : "frame_" + NAMES.get(i))); // capture asynchrone : un tick de recul pour voir le bon ecran
    }
}
