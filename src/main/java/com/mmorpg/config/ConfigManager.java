package com.mmorpg.config;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.google.gson.reflect.TypeToken;
import com.mmorpg.MMORPG;
import net.neoforged.fml.loading.FMLPaths;

import java.io.Reader;
import java.io.Writer;
import java.lang.reflect.Type;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Chargement / sauvegarde des fichiers de configuration JSON :
 * <ul>
 *     <li>config/mmorpg/general.json : reglages generaux</li>
 *     <li>config/mmorpg/mobs.json : statistiques, apparitions, butin et capacites de chaque monstre et boss</li>
 * </ul>
 * Les entrees manquantes sont completees automatiquement avec les valeurs par defaut.
 */
public final class ConfigManager {
    private static final Gson GSON = new GsonBuilder().setPrettyPrinting().disableHtmlEscaping().create();
    private static GeneralConfig general = new GeneralConfig();
    private static Map<String, MobConfig> mobs = DefaultMobs.create();
    private static Map<String, com.mmorpg.quest.QuestDef> quests = com.mmorpg.quest.DefaultQuests.create();
    private static ShopConfig shop = ShopConfig.defaults();
    private static LootTables loot = LootTables.defaults();
    private static DummyConfig dummy = DummyConfig.defaults();
    private static SpawnConfig spawn = SpawnConfig.defaults();

    private ConfigManager() {
    }

    /** Ajoute au butin d'un monstre deja configure les nouveaux objets du butin par defaut (sans toucher aux reglages existants). */
    private static void mergeDrops(MobConfig cfg, MobConfig defaults) {
        for (MobConfig.Drop d : cfg.drops) {
            if (d.item.equals("mmorpg:hache_berserker")) d.item = "mmorpg:epee_berserker";     // la hache est devenue une epee
        }
        for (MobConfig.Drop d : defaults.drops) {
            if (cfg.drops.stream().noneMatch(x -> x.item.equals(d.item))) cfg.drops.add(new MobConfig.Drop(d.item, d.chance, d.min, d.max));
        }
        cfg.dropsVersion = DefaultMobs.DROPS_VERSION;
    }

    public static GeneralConfig general() {
        return general;
    }

    public static Map<String, MobConfig> mobs() {
        return mobs;
    }

    public static Map<String, com.mmorpg.quest.QuestDef> quests() {
        return quests;
    }

    /** Write the entire replacement first; preserve the current file and map if writing fails. */
    public static synchronized void saveQuest(String id, com.mmorpg.quest.QuestDef quest) throws java.io.IOException {
        var updated = new LinkedHashMap<>(quests);
        updated.put(id, quest);
        Files.createDirectories(dir());
        Path temp = Files.createTempFile(dir(), "quests-", ".tmp");
        try {
            Files.writeString(temp, GSON.toJson(updated), StandardCharsets.UTF_8);
            try { Files.move(temp, dir().resolve("quests.json"), java.nio.file.StandardCopyOption.REPLACE_EXISTING, java.nio.file.StandardCopyOption.ATOMIC_MOVE); }
            catch (java.nio.file.AtomicMoveNotSupportedException e) { Files.move(temp, dir().resolve("quests.json"), java.nio.file.StandardCopyOption.REPLACE_EXISTING); }
            quests = updated;
        } finally { Files.deleteIfExists(temp); }
    }

    public static DummyConfig dummy() {
        return dummy;
    }

    public static LootTables loot() {
        return loot;
    }

    /** Enregistre une table de butin modifiee en jeu (ecriture atomique de butins.json). */
    public static synchronized void saveLootTable(String id, java.util.List<LootTables.Entry> entries) throws java.io.IOException {
        LootTables updated = new LootTables();
        updated.tables.putAll(loot.tables);
        updated.lotMontures = loot.lotMontures;                                  // migrations deja faites : ne pas re-completer une table editee
        updated.lotDonjons = loot.lotDonjons;
        updated.tables.put(id, new java.util.ArrayList<>(entries));
        updated.sanitize();
        Files.createDirectories(dir());
        Path temp = Files.createTempFile(dir(), "butins-", ".tmp");
        try {
            Files.writeString(temp, updated.toPrettyJson(), StandardCharsets.UTF_8);
            try { Files.move(temp, dir().resolve("butins.json"), java.nio.file.StandardCopyOption.REPLACE_EXISTING, java.nio.file.StandardCopyOption.ATOMIC_MOVE); }
            catch (java.nio.file.AtomicMoveNotSupportedException e) { Files.move(temp, dir().resolve("butins.json"), java.nio.file.StandardCopyOption.REPLACE_EXISTING); }
            loot = updated;
        } finally { Files.deleteIfExists(temp); }
    }

    public static ShopConfig shop() {
        return shop;
    }

    /** Amenagement du grand Spawn (PNJ et stations). */
    public static SpawnConfig spawn() {
        return spawn;
    }

    public static String shopJson() {
        return GSON.toJson(shop);
    }

    public static ShopConfig parseShop(String json) {
        try {
            ShopConfig c = GSON.fromJson(json, ShopConfig.class);
            return c == null ? ShopConfig.defaults() : c;
        } catch (Exception e) {
            return ShopConfig.defaults();
        }
    }

    public static MobConfig mob(String key) {
        MobConfig cfg = mobs.get(key);
        if (cfg == null) {
            cfg = DefaultMobs.create().get(key);
        }
        return cfg;
    }

    public static Path dir() {
        return FMLPaths.CONFIGDIR.get().resolve(MMORPG.MODID);
    }

    /** Met a jour les anciens fichiers de configuration. */
    private static void migrate(GeneralConfig c) {
        if (c.configVersion < 2) {
            // v2 : les competences touchent les joueurs (l'ancienne valeur "false" etait celle par defaut)
            c.skillsHitPlayers = true;
        }
        c.configVersion = GeneralConfig.CURRENT_VERSION;
    }

    /** Les fichiers JSON d'un serveur existant portent l'ancien nom du jeu : Eldoria devient Aeloria (une seule fois par fichier). */
    private static void renameBrand() {
        try (var files = Files.list(dir())) {
            for (Path p : files.filter(f -> f.toString().endsWith(".json")).toList()) {
                String s = Files.readString(p, java.nio.charset.StandardCharsets.UTF_8);
                if (s.contains("Eldoria") || s.contains("ELDORIA")) {
                    Files.writeString(p, s.replace("Eldoria", "Aeloria").replace("ELDORIA", "AELORIA"), java.nio.charset.StandardCharsets.UTF_8);
                    MMORPG.LOGGER.info("[MMORPG] {} : le nom Eldoria est devenu Aeloria", p.getFileName());
                }
            }
        } catch (Exception e) {
            MMORPG.LOGGER.warn("[MMORPG] Renommage Eldoria -> Aeloria impossible dans la configuration", e);
        }
    }

    public static synchronized void load() {
        try {
            Files.createDirectories(dir());
            renameBrand();
            Path g = dir().resolve("general.json");
            if (Files.exists(g)) {
                try (Reader r = Files.newBufferedReader(g, StandardCharsets.UTF_8)) {
                    GeneralConfig loaded = GSON.fromJson(r, GeneralConfig.class);
                    if (loaded != null) general = loaded;
                }
            } else {
                general = new GeneralConfig();
            }
            migrate(general);
            write(g, general);

            Path m = dir().resolve("mobs.json");
            Map<String, MobConfig> defaults = DefaultMobs.create();
            Map<String, MobConfig> result = new LinkedHashMap<>();
            if (Files.exists(m)) {
                Type type = new TypeToken<LinkedHashMap<String, MobConfig>>() {
                }.getType();
                try (Reader r = Files.newBufferedReader(m, StandardCharsets.UTF_8)) {
                    Map<String, MobConfig> loaded = GSON.fromJson(r, type);
                    if (loaded != null) result.putAll(loaded);
                }
            }
            result.keySet().removeAll(DefaultMobs.REMOVED);                                          // monstres et boss supprimes du mod
            for (Map.Entry<String, MobConfig> e : defaults.entrySet()) {
                MobConfig existing = result.putIfAbsent(e.getKey(), e.getValue());
                if (existing != null) e.getValue().abilities.forEach(existing.abilities::putIfAbsent);          // nouveaux reglages de sorts
                if (existing != null && existing.dropsVersion < DefaultMobs.DROPS_VERSION) mergeDrops(existing, e.getValue());
                if (existing != null && existing.spawnVersion < DefaultMobs.SPAWN_VERSION) {                // nouvelles regles d'apparition par biome
                    if (e.getValue().spawn.distanceLevel) existing.spawn = e.getValue().spawn;
                    existing.spawnVersion = DefaultMobs.SPAWN_VERSION;
                }
                if (existing != null && existing.speedVersion < DefaultMobs.SPEED_VERSION) {                // vitesses ramenees sous le sprint du joueur
                    existing.speed = Math.min(existing.speed, e.getValue().speed);
                    existing.speedVersion = DefaultMobs.SPEED_VERSION;
                }
            }
            for (MobConfig cfg : result.values()) {
                sanitize(cfg);
            }
            mobs = result;
            write(m, mobs);

            Path q = dir().resolve("quests.json");
            Map<String, com.mmorpg.quest.QuestDef> qres = new LinkedHashMap<>();
            if (Files.exists(q)) {
                Type qtype = new TypeToken<LinkedHashMap<String, com.mmorpg.quest.QuestDef>>() {
                }.getType();
                try (Reader r = Files.newBufferedReader(q, StandardCharsets.UTF_8)) {
                    Map<String, com.mmorpg.quest.QuestDef> loaded = GSON.fromJson(r, qtype);
                    if (loaded != null) qres.putAll(loaded);
                }
            } else {
                qres.putAll(com.mmorpg.quest.DefaultQuests.create());
            }
            // Quetes par defaut : ajout des manquantes ; remplacement unique de celles issues d'une revision plus ancienne (ordre, donneurs, prerequis).
            com.mmorpg.quest.DefaultQuests.create().forEach((id, def) -> {
                var current = qres.get(id);
                if (current == null || !current.custom && current.revision < com.mmorpg.quest.DefaultQuests.REVISION) qres.put(id, def);
            });
            // Anciennes quetes par defaut (revision < 15) : supprimees, meme si une configuration partagee les rapporte.
            qres.values().removeIf(d -> !d.custom && d.revision < com.mmorpg.quest.DefaultQuests.REVISION);
            // Purge unique : toutes les anciennes quetes, editees comprises (copie gardee dans quests.json.avant-purge).
            Path purged = dir().resolve("quetes_purgees_15");
            if (!Files.exists(purged)) {
                if (Files.exists(q)) Files.copy(q, dir().resolve("quests.json.avant-purge"), java.nio.file.StandardCopyOption.REPLACE_EXISTING);
                qres.clear();
                Files.writeString(purged, "", StandardCharsets.UTF_8);
            }
            for (com.mmorpg.quest.QuestDef d : qres.values()) {
                if (d.objectives == null) d.objectives = new java.util.ArrayList<>();
                if (d.requires == null) d.requires = new java.util.ArrayList<>();
                if (d.rewards == null) d.rewards = new com.mmorpg.quest.QuestDef.Rewards();
                if (d.rewards.items == null) d.rewards.items = new java.util.ArrayList<>();
                if (d.giver == null) d.giver = "";
                if (d.npc == null) d.npc = "";
            }
            for (var definition : qres.values()) if (definition.rewards != null && definition.rewards.items != null)
                for (var reward : definition.rewards.items) if (reward.item != null && reward.item.matches("(?:mmorpg:)?parchemin_forge_[1-5]"))
                    reward.item = com.mmorpg.crafting.ForgeProgression.scroll(Integer.parseInt(reward.item.substring(reward.item.length()-1)));
            quests = qres;
            write(q, quests);

            Path sh = dir().resolve("shop.json");
            ShopConfig shopCfg = null;
            if (Files.exists(sh)) {
                try (Reader r = Files.newBufferedReader(sh, StandardCharsets.UTF_8)) {
                    shopCfg = GSON.fromJson(r, ShopConfig.class);
                }
            }
            shop = shopCfg == null ? ShopConfig.defaults() : shopCfg;
            shop.addNewContent();
            write(sh, shop);

            Path lt = dir().resolve("butins.json");
            LootTables lootCfg = null;
            if (Files.exists(lt)) {
                try (Reader r = Files.newBufferedReader(lt, StandardCharsets.UTF_8)) {
                    lootCfg = GSON.fromJson(r, LootTables.class);
                }
            }
            loot = (lootCfg == null ? LootTables.defaults() : lootCfg).sanitize();
            Files.writeString(lt, loot.toPrettyJson(), StandardCharsets.UTF_8);
            Path dm = dir().resolve("mannequin.json");
            DummyConfig dummyCfg = null;
            if (Files.exists(dm)) {
                try (Reader r = Files.newBufferedReader(dm, StandardCharsets.UTF_8)) {
                    dummyCfg = GSON.fromJson(r, DummyConfig.class);
                }
            }
            dummy = (dummyCfg == null ? DummyConfig.defaults() : dummyCfg).sanitize();
            write(dm, dummy);
            Path sp = dir().resolve("spawn.json");
            SpawnConfig spawnCfg = null;
            if (Files.exists(sp)) {
                try (Reader r = Files.newBufferedReader(sp, StandardCharsets.UTF_8)) {
                    spawnCfg = GSON.fromJson(r, SpawnConfig.class);
                }
            }
            spawn = (spawnCfg == null ? SpawnConfig.defaults() : spawnCfg).sanitize();
            write(sp, spawn);
            MMORPG.LOGGER.info("[MMORPG] Configuration chargée : {} monstres/boss, {} quêtes, {} articles en boutique", mobs.size(), quests.size(), shop.buy.size());
        } catch (Exception e) {
            MMORPG.LOGGER.error("[MMORPG] Impossible de lire la configuration, valeurs par défaut utilisées", e);
            general = new GeneralConfig();
            mobs = DefaultMobs.create();
            quests = com.mmorpg.quest.DefaultQuests.create();
            shop = ShopConfig.defaults();
            loot = LootTables.defaults();
            dummy = DummyConfig.defaults();
        }
    }

    private static void sanitize(MobConfig cfg) {
        if (cfg.spawn == null) cfg.spawn = new MobConfig.Spawn();
        if (cfg.drops == null) cfg.drops = new java.util.ArrayList<>();
        if (cfg.abilities == null) cfg.abilities = new LinkedHashMap<>();
        if (cfg.spawn.biomes == null) cfg.spawn.biomes = new java.util.ArrayList<>();
        if (cfg.spawn.dimensions == null) cfg.spawn.dimensions = new java.util.ArrayList<>(List.of("minecraft:overworld"));
        if (cfg.displayName == null) cfg.displayName = "";
        cfg.minLevel = Math.max(1, Math.min(100, cfg.minLevel));
        cfg.maxLevel = Math.max(cfg.minLevel, Math.min(100, cfg.maxLevel));
        cfg.scale = Math.max(0.2, Math.min(6, cfg.scale));
    }

    private static void write(Path p, Object o) throws Exception {
        try (Writer w = Files.newBufferedWriter(p, StandardCharsets.UTF_8)) {
            GSON.toJson(o, w);
        }
    }
}
