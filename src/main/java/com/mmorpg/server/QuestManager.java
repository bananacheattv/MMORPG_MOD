package com.mmorpg.server;

import com.mmorpg.config.ConfigManager;
import com.mmorpg.cosmetic.Cosmetic;
import com.mmorpg.crafting.ForgeRecipes;
import com.mmorpg.entity.NpcEntity;
import com.mmorpg.network.Net;
import com.mmorpg.network.Payloads;
import com.mmorpg.network.S2COpenScreen;
import com.mmorpg.pet.PetType;
import com.mmorpg.quest.LoreQuests;
import com.mmorpg.quest.QuestDef;
import com.mmorpg.rpg.LevelSystem;
import com.mmorpg.rpg.PlayerData;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

import java.time.LocalDate;
import java.util.Map;

/** Quetes : disponibilite, acceptation, progression, remise et recompenses. Toujours valide cote serveur. */
public final class QuestManager {
    public static final int MAX_ACTIVE = 10;

    private QuestManager() {
    }

    public static long today() {
        return java.time.LocalDateTime.now().minusHours(4).toLocalDate().toEpochDay();      // remise a zero des quetes a 4 h
    }

    /** Semaine courante (lundi 4 h) : repere des quetes hebdomadaires. */
    public static long weekIndex() {
        return (today() + 3) / 7;
    }

    /** Dates, creneau horaire (heure serveur) et fenetre d'evenement d'une quete du lore. */
    public static boolean windowOpen(QuestDef q) {
        var l = q.lore;
        if (l == null) return true;
        var now = java.time.LocalDateTime.now();
        var day = now.toLocalDate();
        if (!l.from.isEmpty() && day.isBefore(LocalDate.parse(l.from))) return false;
        if (!l.to.isEmpty() && day.isAfter(LocalDate.parse(l.to))) return false;
        if (l.slot != null && l.slot.length == 4) {
            int from = l.slot[2], to = l.slot[3];
            boolean wraps = to <= from;
            for (int back = 0; back <= (wraps ? 1 : 0); back++) {
                LocalDate start = day.minusDays(back);
                if (l.slot[0] != 0 && (start.getMonthValue() != l.slot[0] || start.getDayOfMonth() != l.slot[1])) continue;
                var begin = start.atStartOfDay().plusMinutes(from);
                var end = start.atStartOfDay().plusMinutes(wraps ? to + 1440 : to);
                if (!now.isBefore(begin) && now.isBefore(end)) return true;
            }
            return false;
        }
        if ("sunday".equals(l.when)) return day.getDayOfWeek() == java.time.DayOfWeek.SUNDAY;
        return true;
    }

    /** Condition en jeu (nuit, aube, orage) d'une quete du lore. */
    public static boolean worldOk(ServerPlayer p, QuestDef q) {
        if (q.lore == null || q.lore.when.isEmpty()) return true;
        var level = p.level();
        return switch (q.lore.when) {
            case "night", "dawn" -> !level.isBrightOutside();          // nuit ou aube : ciel sombre (le jeu n'expose plus l'heure exacte)
            case "storm" -> level.isThundering();
            default -> true;
        };
    }

    public static QuestDef def(String id) {
        if (id.startsWith(WeeklyQuests.PREFIX)) return WeeklyQuests.def(id);
        if (id.startsWith(DailyQuests.PREFIX)) return DailyQuests.def(id);
        return ConfigManager.quests().get(id);
    }

    public static boolean isAvailable(PlayerData d, String id, QuestDef q, String group) {
        if (q == null || d.activeQuests.containsKey(id) || d.level < q.minLevel) return false;
        if (!q.giver.isEmpty() && !q.giver.equalsIgnoreCase(group)) return false;
        if (!q.classes.isEmpty() && !q.classes.contains(d.playerClass.id())) return false;
        for (String r : q.requires) {
            if (!d.completedQuests.contains(r)) return false;
        }
        if (!windowOpen(q)) return false;
        if ("weekly".equals(q.repeat)) {
            Long done = d.dailyQuests.get(id);
            return done == null || done != weekIndex();
        }
        if (q.daily) {
            Long done = d.dailyQuests.get(id);
            return done == null || done != today();
        }
        return !d.completedQuests.contains(id);
    }

    public static boolean matchesNpc(QuestDef q, NpcEntity npc) {
        if (npc instanceof com.mmorpg.entity.MascotEntity) return q.giver.equalsIgnoreCase(npc.group());
        if (q.lore != null && !"principale".equals(q.lore.kind) && q.giver.isEmpty() && (q.npc == null || q.npc.isEmpty()))
            return com.mmorpg.quest.LoreQuests.keysOf(npc.displayName(), npc.group()).contains(q.lore.donorKey)
                    || LoreQuests.norm(npc.group()).equals("lore_" + q.lore.donorKey);
        if(npc.level().dimension().equals(com.mmorpg.hub.SpawnBuilder.DIM)&&(q.npc==null||q.npc.isEmpty())&&q.giver.isEmpty())return false;
        return (q.npc == null || q.npc.isEmpty() || q.npc.equals(npc.getUUID().toString()))
                && (q.giver.isEmpty() || q.giver.equalsIgnoreCase(npc.group()));
    }

    private static int count(Inventory inv, Item item) {
        int n = 0;
        for (ItemStack s : inv) {
            if (s.is(item)) n += s.getCount();
        }
        return n;
    }

    public static int progress(ServerPlayer p, PlayerData d, String id, int index) {
        QuestDef q = def(id);
        int[] prog = d.activeQuests.get(id);
        if (q == null || prog == null || index >= q.objectives.size()) return 0;
        QuestDef.Objective o = q.objectives.get(index);
        return switch (o.type) {
            case "collect" -> {
                Item item = ForgeRecipes.resolveItem(o.target);
                yield item == null || item == Items.AIR ? 0 : Math.min(o.count, count(p.getInventory(), item));
            }
            case "level" -> Math.min(o.count, d.level);
            default -> index < prog.length ? Math.min(o.count, prog[index]) : 0;
        };
    }

    public static boolean completable(ServerPlayer p, PlayerData d, String id) {
        QuestDef q = def(id);
        if (q == null || !d.activeQuests.containsKey(id)) return false;
        for (int i = 0; i < q.objectives.size(); i++) {
            if (progress(p, d, id, i) < q.objectives.get(i).count) return false;
        }
        Map<Item, Long> needed = new java.util.HashMap<>();
        for (QuestDef.Objective o : q.objectives) {
            if ("collect".equals(o.type)) needed.merge(ForgeRecipes.resolveItem(o.target), (long) o.count, Long::sum);
        }
        for (var e : needed.entrySet()) {
            if (e.getKey() == null || e.getKey() == Items.AIR || count(p.getInventory(), e.getKey()) < e.getValue()) return false;
        }
        return true;
    }

    public static long rewardXp(QuestDef q, int playerLevel) {
        return q.rewards.xp + Math.round(LevelSystem.xpToNext(playerLevel) * q.rewards.xpPercentOfLevel / 100.0);
    }

    // ================================================================== donnees envoyees au client

    public static CompoundTag questTag(ServerPlayer p, PlayerData d, String id, QuestDef q) {
        CompoundTag t = new CompoundTag();
        t.putString("id", id);
        t.putString("name", q.name);
        t.putString("desc", q.description);
        t.putString("giver", q.giver);
        if (q.npc != null && !q.npc.isEmpty()) {
            var npc = com.mmorpg.world.NpcDirectory.get(p.level().getServer()).entry(q.npc);
            if (npc != null) t.putString("giver", npc.getStringOr("name", "Maître des Quêtes") + " — " + npc.getStringOr("zone", "Sans zone"));
        }
        t.putString("qkind", com.mmorpg.quest.QuestKind.of(id, q).id);
        t.putBoolean("tracked", id.equals(d.trackedQuest));
        t.putInt("minLevel", q.minLevel);
        t.putBoolean("daily", q.daily);
        t.putBoolean("weekly", q.weekly);
        t.putBoolean("story", !q.story.isEmpty());
        t.putBoolean("classQuest", !q.classes.isEmpty());
        if (q.lore != null) {
            t.putString("loreKind", q.lore.kind);
            t.putString("loreCode", q.lore.code);
            t.putString("loreRegion", q.lore.region);
            String v = q.lore.variants.get(d.playerClass.id());
            if (v != null && !v.isEmpty()) t.putString("desc", q.description + "\n\nVotre voie : " + v);
        }
        boolean active = d.activeQuests.containsKey(id);
        t.putBoolean("active", active);
        ListTag objs = new ListTag();
        for (int i = 0; i < q.objectives.size(); i++) {
            QuestDef.Objective o = q.objectives.get(i);
            CompoundTag ot = new CompoundTag();
            ot.putString("type", o.type);
            ot.putString("target", o.target);
            ot.putString("label", o.type.equals("talk") ? talkLabel(p,o) : actionLabel(o, d));
            ot.putInt("count", o.count);
            ot.putInt("progress", active ? progress(p, d, id, i) : 0);
            objs.add(ot);
        }
        t.put("objectives", objs);
        t.putBoolean("completable", active && completable(p, d, id));
        CompoundTag rw = new CompoundTag();
        rw.putLong("xp", rewardXp(q, d.level));
        rw.putLong("gold", q.rewards.gold);
        ListTag items = new ListTag();
        for (QuestDef.ItemReward ir : TutorialKit.rewards(q, d.playerClass)) {
            CompoundTag it = new CompoundTag();
            it.putString("item", ir.item);
            it.putInt("count", ir.count);
            items.add(it);
        }
        rw.put("items", items);
        rw.putString("pet", q.rewards.pet == null ? "" : q.rewards.pet);
        rw.putString("cosmetic", q.rewards.cosmetic == null ? "" : q.rewards.cosmetic);
        rw.putString("mount", q.rewards.mount == null ? "" : q.rewards.mount);
        rw.putInt("evolution", q.rewards.evolution);
        t.put("rewards", rw);
        return t;
    }

    /** Quetes en cours, incluses dans la synchronisation du joueur (journal et suivi a l'ecran). */
    public static ListTag activeTag(ServerPlayer p, PlayerData d) {
        ListTag list = new ListTag();
        var ordered = new java.util.ArrayList<>(d.activeQuests.keySet());
        ordered.sort(java.util.Comparator.comparingInt(id -> id.equals(d.trackedQuest) ? 0 : completable(p, d, id) ? 1 : 2));
        for (String id : ordered) {
            QuestDef q = def(id);
            if (q != null) list.add(questTag(p, d, id, q));
        }
        return list;
    }

    /** Onglets supplementaires du journal : quotidiennes du jour, histoire principale (rejouable), lieux secrets decouverts. */
    public static CompoundTag extraTag(ServerPlayer p, PlayerData d) {
        CompoundTag t = new CompoundTag();
        t.put("offers", DailyQuests.offersTag(p, d));
        t.put("story", StoryQuests.tag(p, d));
        t.put("explore", ExplorationQuests.tag(p, d));
        t.putInt("exploreTotal", ExplorationQuests.total());
        return t;
    }

    /** Quetes refusees encore disponibles (onglet Important du journal). */
    public static ListTag declinedTag(ServerPlayer p, PlayerData d) {
        ListTag list = new ListTag();
        d.declinedQuests.removeIf(id -> {
            QuestDef q = def(id);
            return q == null || d.completedQuests.contains(id) || d.activeQuests.containsKey(id);
        });
        for (String id : d.declinedQuests) {
            QuestDef q = def(id);
            if (q != null && d.level >= q.minLevel) list.add(questTag(p, d, id, q));
        }
        return list;
    }

    /** Empreinte de la progression des objectifs "collecter" (detecte les changements d'inventaire). */
    public static int collectSignature(ServerPlayer p, PlayerData d) {
        int h = 0;
        for (Map.Entry<String, int[]> e : d.activeQuests.entrySet()) {
            QuestDef q = def(e.getKey());
            if (q == null) continue;
            for (int i = 0; i < q.objectives.size(); i++) {
                if ("collect".equals(q.objectives.get(i).type) || "level".equals(q.objectives.get(i).type)) {
                    h = h * 31 + progress(p, d, e.getKey(), i) + i;
                }
            }
        }
        return h;
    }

    public static void openGiver(ServerPlayer p, NpcEntity npc) {
        PlayerData d = RpgPlayers.get(p);
        if (!d.playerClass.isPlayable()) {
            RpgPlayers.openClassSelection(p);
            return;
        }
        ListTag available = new ListTag();
        ListTag active = new ListTag();
        for (Map.Entry<String, QuestDef> e : ConfigManager.quests().entrySet()) {
            QuestDef q = e.getValue();
            if (d.activeQuests.containsKey(e.getKey())) {
                if (matchesNpc(q, npc)) active.add(questTag(p, d, e.getKey(), q));
            } else if (matchesNpc(q, npc) && isAvailable(d, e.getKey(), q, npc.group()) && worldOk(p, q)) {
                available.add(questTag(p, d, e.getKey(), q));
            }
        }
        CompoundTag t = new CompoundTag();
        t.putInt("npc", npc.getId());
        t.putString("name", npc.displayName());t.putString("dialogue",npc.dialogue());
        t.put("available", available);
        t.put("active", active);
        t.putInt("completed", d.completedQuests.size());
        Net.toPlayer(p, new S2COpenScreen(S2COpenScreen.QUEST_GIVER, t));
        p.level().playSound(null, npc.blockPosition(), SoundEvents.VILLAGER_AMBIENT, SoundSource.NEUTRAL, 0.8f, 1.0f);
    }

    private static NpcEntity nearGiver(ServerPlayer p, int npcId) {
        if (!p.isAlive() || p.isSpectator()) return null;
        Entity e = p.level().getEntity(npcId);
        if (e instanceof NpcEntity npc && !(npc instanceof com.mmorpg.entity.hub.HubGuideEntity) && npc.role() == NpcEntity.Role.QUETES && npc.distanceToSqr(p) < 64) return npc;
        return null;
    }

    // ================================================================== actions

    public static void accept(ServerPlayer p, String id, int npcId) {
        doAccept(p, id, npcId, true);
    }

    private static boolean doAccept(ServerPlayer p, String id, int npcId, boolean menu) {
        if(!FeatureFlags.allow(p,"quetes"))return false;
        NpcEntity npc = nearGiver(p, npcId);
        PlayerData d = RpgPlayers.get(p);
        QuestDef q = def(id);
        // les quetes hebdomadaires ne se prennent qu'a la pancarte (tirage de la semaine, une par palier)
        if (npc == null || q == null || q.weekly || !matchesNpc(q, npc) || !isAvailable(d, id, q, npc.group()) || !worldOk(p, q)) return false;
        if (d.activeQuests.size() >= MAX_ACTIVE) {
            p.sendOverlayMessage(Component.literal("Journal de quêtes plein (" + MAX_ACTIVE + " quêtes maximum).").withColor(0xFF5050));
            return false;
        }
        // outil necessaire : remis a l'acceptation, jamais en double ; inventaire plein = refus (rien n'est jete au sol)
        java.util.List<net.minecraft.world.item.ItemStack> toGive = new java.util.ArrayList<>();
        for (QuestDef.ItemReward ir : q.startItems) {
            Item it = ForgeRecipes.resolveItem(ir.item);
            if (it == null || it == Items.AIR) continue;
            boolean has = false;
            var inv = p.getInventory();
            for (int i = 0; i < inv.getContainerSize() && !has; i++) has = inv.getItem(i).is(it);
            if (!has) toGive.add(new net.minecraft.world.item.ItemStack(it, ir.count));
        }
        int free = 0;
        for (int i = 0; i < 36; i++) if (p.getInventory().getItem(i).isEmpty()) free++;
        if (free < toGive.size()) {                                       // une case par outil remis
            p.sendOverlayMessage(Component.literal("Inventaire plein : libère une place pour recevoir l'outil de la quête.").withColor(0xFF5050));
            return false;
        }
        for (var st : toGive) RpgPlayers.give(p, st.getItem(), st.getCount());
        d.declinedQuests.remove(id);
        d.activeQuests.put(id, new int[q.objectives.size()]);
        d.trackedQuest=id;d.questGuidanceMuted=false;
        var giver=new CompoundTag();giver.putString("backend",com.mmorpg.network.NetworkConfig.current.role.name());giver.putString("id",npc.getUUID().toString());giver.putString("name",npc.displayName());giver.putString("dimension",npc.level().dimension().identifier().toString());giver.putLong("pos",npc.blockPosition().asLong());d.questGivers.put(id,giver);
        Net.toPlayer(p, new Payloads.Notify(Payloads.Notify.QUEST, com.mmorpg.quest.QuestKind.of(id, q).notice("ACCEPTÉE"), q.name, com.mmorpg.quest.QuestKind.of(id, q).rgb()));
        p.level().playSound(null, p.blockPosition(), com.mmorpg.registry.ModSounds.QUEST_ACCEPT.get(), SoundSource.PLAYERS, 1f, 1f);
        d.dirty = true;
        if (!menu) MascotGuide.say(p, npc.displayName(), q.speech.isEmpty() ? q.description : q.speech);
        else if (!q.speech.isEmpty()) MascotGuide.say(p, npc.displayName(), q.speech);
        if (menu) openGiver(p, npc);
        return true;
    }

    public static void track(ServerPlayer p, String id) {
        PlayerData d = RpgPlayers.get(p);
        if (!id.isEmpty() && !d.activeQuests.containsKey(id)) return;
        d.trackedQuest = id;
        d.questGuidanceMuted=id.isEmpty();
        GuidanceManager.refresh(p);
        d.dirty = true;
    }

    public static void abandon(ServerPlayer p, String id) {
        PlayerData d = RpgPlayers.get(p);
        QuestDef q = def(id);
        if (d.activeQuests.remove(id) != null) {
            d.questGivers.remove(id);
            if (id.equals(d.trackedQuest)) d.trackedQuest = "";
            p.sendSystemMessage(Component.literal("Quête abandonnée : " + (q != null ? q.name : id)).withColor(0xFF9070));
            d.dirty = true;
        }
    }

    public static void complete(ServerPlayer p, String id, int npcId) {
        NpcEntity npc = nearGiver(p, npcId);
        PlayerData d = RpgPlayers.get(p);
        QuestDef q = def(id);
        if (npc == null || q == null || q.weekly || !matchesNpc(q, npc) || !completable(p, d, id)) return;
        finish(p, d, id, q, npc.displayName());
        openGiver(p, npc);
    }

    /** Clic sur un PNJ de quetes : pas de menu, une bulle de dialogue (remise, quete en cours ou nouvelle quete) et la fleche de guidage. */
    public static void talk(ServerPlayer p, NpcEntity npc) {
        PlayerData d = RpgPlayers.get(p);
        if (!d.playerClass.isPlayable()) {
            RpgPlayers.openClassSelection(p);
            return;
        }
        if (!FeatureFlags.allow(p, "quetes")) return;
        String name = npc.displayName();
        boolean turnedIn = false;
        for (Map.Entry<String, QuestDef> e : ConfigManager.quests().entrySet()) {
            QuestDef q = e.getValue();
            if (d.activeQuests.containsKey(e.getKey()) && !q.weekly && matchesNpc(q, npc) && completable(p, d, e.getKey())) {
                finish(p, d, e.getKey(), q, name);
                turnedIn = true;
            }
        }
        if (turnedIn) {
            // la replique de fin reste affichee un instant, puis le PNJ enchaine sur la quete suivante
            var level = p.level();
            com.mmorpg.server.Scheduler.later(level, 90, () -> {
                if (npc.isAlive() && p.isAlive() && p.level() == level && p.distanceToSqr(npc) < 144) talk(p, npc);
            });
            return;
        }
        String active = null, available = null;
        for (Map.Entry<String, QuestDef> e : ConfigManager.quests().entrySet()) {
            QuestDef q = e.getValue();
            if (!matchesNpc(q, npc) || q.weekly) continue;
            if (d.activeQuests.containsKey(e.getKey())) {
                if (active == null) active = e.getKey();
            } else if (available == null && isAvailable(d, e.getKey(), q, npc.group()) && worldOk(p, q)) available = e.getKey();
        }
        if (active != null) {
            QuestDef q = def(active);
            d.trackedQuest = active;
            d.questGuidanceMuted = false;
            d.dirty = true;
            GuidanceManager.refresh(p);
            MascotGuide.say(p, name, q.speech.isEmpty() ? q.description : q.speech);
        } else if (available != null) {
            if (doAccept(p, available, npc.getId(), false)) GuidanceManager.refresh(p);
        } else {
            MascotGuide.say(p, name, com.mmorpg.quest.WorldNpcs.GROUP.equals(npc.group()) ? com.mmorpg.quest.QuestLines.idle(name) : npc.dialogue().isEmpty()
                    ? npc instanceof com.mmorpg.entity.MascotEntity
                        ? "Tu connais déjà les premières étapes ! Consulte le Wiki pour découvrir les activités, puis suis tes quêtes. Donjons, guildes et arènes t'attendent sur le chemin du niveau 100."
                        : "Je n'ai rien de plus à te confier pour l'instant. Reviens me voir plus tard !"
                    : npc.dialogue());
        }
    }

    /** Remise d'une quete terminee : objets a rapporter retires, quete cloturee, recompenses versees. */
    /** Remise directe (ateliers de verification uniquement). */
    public static void finishForChecks(ServerPlayer p, PlayerData d, String id, QuestDef q) {
        finish(p, d, id, q);
    }

    static void finish(ServerPlayer p, PlayerData d, String id, QuestDef q) {
        finish(p, d, id, q, null);
    }

    static void finish(ServerPlayer p, PlayerData d, String id, QuestDef q, String speaker) {
        // objets a rapporter
        for (QuestDef.Objective o : q.objectives) {
            if (!"collect".equals(o.type)) continue;
            Item item = ForgeRecipes.resolveItem(o.target);
            int left = o.count;
            Inventory inv = p.getInventory();
            for (int i = 0; i < inv.getContainerSize() && left > 0; i++) {
                ItemStack s = inv.getItem(i);
                if (s.is(item)) {
                    int take = Math.min(left, s.getCount());
                    s.shrink(take);
                    left -= take;
                }
            }
        }
        d.activeQuests.remove(id);
        d.questGivers.remove(id);
        if (id.equals(d.trackedQuest)) d.trackedQuest = "";
        if (q.weekly) d.dailyQuests.put(WeeklyQuests.doneKey(id), WeeklyQuests.week());
        else if (id.startsWith(DailyQuests.PREFIX)) d.dailyQuests.put(DailyQuests.doneKey(id), today());
        else if ("weekly".equals(q.repeat)) d.dailyQuests.put(id, weekIndex());
        else if (q.daily) d.dailyQuests.put(id, today());
        else d.completedQuests.add(id);
        com.mmorpg.db.Audit.log(p, com.mmorpg.db.Audit.QUEST_DONE, 0, id);
        // recompenses
        long xp = rewardXp(q, d.level);
        if (q.rewards.gold > 0) RpgPlayers.addGold(p, q.rewards.gold, true);
        for (QuestDef.ItemReward ir : TutorialKit.rewards(q, d.playerClass)) {
            Item item = ForgeRecipes.resolveItem(ir.item);
            if (item != null && item != Items.AIR && !CrateOnly.is(item)) RpgPlayers.give(p, item, ir.count);
        }
        if (q.rewards.pet != null && !q.rewards.pet.isEmpty()) for (var t : com.mmorpg.pet.PetType.values()) if (t.id.equals(q.rewards.pet) && !d.petXp.containsKey(t.id)) RpgPlayers.unlockPet(p, t);
        if (q.rewards.mount != null && !q.rewards.mount.isEmpty()) { var mt = com.mmorpg.mount.MountType.byId(q.rewards.mount); if (mt != null) MountManager.grant(p, mt); }
        if (q.rewards.cosmetic != null && !q.rewards.cosmetic.isEmpty()) {
            Cosmetic co = Cosmetic.byId(q.rewards.cosmetic);
            if (co != null && d.cosmetics.add(co.id)) { Net.toPlayer(p, new Payloads.Notify(Payloads.Notify.DISCOVERY, "COSMÉTIQUE OBTENU", co.label, co.color)); RpgPlayers.sync(p); }
        }
        if (q.rewards.evolution > 0) RpgPlayers.unlockEvolution(p, q.rewards.evolution);
        Net.toPlayer(p, new Payloads.Notify(Payloads.Notify.QUEST, com.mmorpg.quest.QuestKind.of(id, q).notice("TERMINÉE"), q.name, com.mmorpg.quest.QuestKind.of(id, q).rgb()));
        p.level().playSound(null, p.blockPosition(), com.mmorpg.registry.ModSounds.SUCCESS.get(), SoundSource.PLAYERS, 1f, 1f);
        if (xp > 0) RpgPlayers.giveXp(p, xp, false);
        com.mmorpg.achievement.Achievements.add(p, com.mmorpg.achievement.Achievement.QUESTS, 1);
        StoryQuests.onFinish(p, q);
        if (speaker != null) MascotGuide.say(p, speaker, q.speechDone.isEmpty() ? "Bien joué, voici ta récompense !" : q.speechDone);
        else if (!q.speechDone.isEmpty()) MascotGuide.say(p, q.speechDone);
        d.dirty = true;
    }

    /** Libelle affiche d'un objectif « action » (partie apres la barre verticale de la cible), jetons de classe resolus. */
    static String actionLabel(QuestDef.Objective o, PlayerData d) {
        int bar = o.target.indexOf('|');
        return bar < 0 ? "" : o.target.substring(bar + 1);
    }

    /**
     * Progression des objectifs « action » (decouverte d'une fonctionnalite). Cles : {@code open:<ecran>} (ouverture d'une interface),
     * {@code craft:<objet>} (fabrication a la forge), {@code stat:<compteur>} (compteur de succes : kills, fish_caught...), {@code job:<metier>}
     * (experience de metier). Les jetons @arme / @casque... designent la piece de la classe du joueur.
     */
    public static void onAction(ServerPlayer p, String key, int amount) { advanceObjective(p,key,amount,"action"); }

    private static String talkLabel(ServerPlayer p, QuestDef.Objective o) {
        var entry=com.mmorpg.world.NpcDirectory.get(p.level().getServer()).entry(o.target);
        return "Parler à " + (entry==null?"un PNJ indisponible":entry.getStringOr("name","ce PNJ"));
    }
    /** Uniquement appelé depuis l'interaction réelle avec un PNJ ; aucun paquet client ne valide un dialogue. */
    public static void onNpcTalk(ServerPlayer p, NpcEntity npc) {
        if(!p.isAlive() || p.isSpectator() || !npc.isAlive() || p.level()!=npc.level() || p.distanceToSqr(npc)>49
                || !FeatureFlags.enabled(p.level().getServer(),"quetes")) return;
        advanceObjective(p,npc.getUUID().toString(),1,"talk");
        for (String key : talkKeys(p.level().getServer(), npc)) advanceObjective(p, "lore:" + key, 1, "action");
    }
    /**
     * Donneurs du lore « rencontres » en parlant a ce PNJ : ceux dont le nom correspond. La Mascotte (Flammeche) fait le relais des donneurs
     * qui n'ont encore aucun PNJ place dans le monde, pour que la trame principale ne reste jamais bloquee.
     */
    static java.util.Set<String> talkKeys(net.minecraft.server.MinecraftServer server, NpcEntity npc) {
        var keys = new java.util.LinkedHashSet<>(LoreQuests.keysOf(npc.displayName(), npc.group()));
        if (npc instanceof com.mmorpg.entity.MascotEntity) {
            var present = new java.util.HashSet<String>();
            var snap = com.mmorpg.world.NpcDirectory.get(server).snapshot();
            for (int i = 0; i < snap.size(); i++) {
                var e = snap.getCompoundOrEmpty(i);
                present.addAll(LoreQuests.keysOf(e.getStringOr("name", ""), e.getStringOr("group", "")));
            }
            for (String k : LoreQuests.allKeys()) if (!present.contains(k)) keys.add(k);
        }
        return keys;
    }

    private static void advanceObjective(ServerPlayer p, String key, int amount, String kind) {
        PlayerData d = RpgPlayers.get(p);
        if (d.activeQuests.isEmpty() || amount <= 0) return;
        for (Map.Entry<String, int[]> e : d.activeQuests.entrySet()) {
            QuestDef q = def(e.getKey());
            if (q == null) continue;
            int[] prog = e.getValue();
            if (prog.length < q.objectives.size()) {
                prog = java.util.Arrays.copyOf(prog, q.objectives.size());
                e.setValue(prog);
            }
            boolean wasComplete = completable(p, d, e.getKey());
            for (int i = 0; i < q.objectives.size(); i++) {
                QuestDef.Objective o = q.objectives.get(i);
                if (!kind.equals(o.type) || prog[i] >= o.count) continue;
                String target = o.target.contains("|") ? o.target.substring(0, o.target.indexOf('|')) : o.target;
                if (!TutorialKit.resolve(target, d.playerClass).equalsIgnoreCase(key)) continue;
                prog[i] = Math.min(o.count, prog[i] + amount);
                p.sendOverlayMessage(Component.literal("✦ " + q.name + " — ").withColor(0xFFD040)
                        .append(Component.literal(kind.equals("talk") ? talkLabel(p,o) : actionLabel(o, d)).withColor(0xFFFFFF))
                        .append(Component.literal(" : " + prog[i] + "/" + o.count).withColor(0xFFFFFF)));
                d.dirty = true;
            }
            if (!wasComplete && completable(p, d, e.getKey())) {
                Net.toPlayer(p, new Payloads.Notify(Payloads.Notify.QUEST, com.mmorpg.quest.QuestKind.of(e.getKey(), q).label.toUpperCase(java.util.Locale.ROOT) + " : OBJECTIFS ACCOMPLIS",
                        q.name + (q.auto ? " — étape validée" : " — retournez voir " + (q.giver.equals(MascotGuide.GROUP) ? "Flammèche" : q.lore != null ? q.lore.donor : "un Maître des Quêtes")), 0x60FF80));
                p.level().playSound(null, p.blockPosition(), com.mmorpg.registry.ModSounds.CHIME.get(), SoundSource.PLAYERS, 0.9f, 1.1f);
                if (q.giver.equals(MascotGuide.GROUP)) MascotGuide.say(p, "Bravo ! Reviens me voir pour ta récompense.");
            }
        }
    }

    /** Progression des objectifs "vaincre" apres une victoire. */
    public static void onKill(ServerPlayer p, String mobKey, String typeId, boolean boss) {
        PlayerData d = RpgPlayers.get(p);
        WeeklyQuests.purge(d);
        DailyQuests.purge(d);
        if (d.activeQuests.isEmpty()) return;
        for (Map.Entry<String, int[]> e : d.activeQuests.entrySet()) {
            QuestDef q = def(e.getKey());
            if (q == null) continue;
            int[] prog = e.getValue();
            if (prog.length < q.objectives.size()) {
                prog = java.util.Arrays.copyOf(prog, q.objectives.size());
                e.setValue(prog);
            }
            boolean wasComplete = completable(p, d, e.getKey());
            for (int i = 0; i < q.objectives.size(); i++) {
                QuestDef.Objective o = q.objectives.get(i);
                if (!"kill".equals(o.type) || prog[i] >= o.count) continue;
                boolean match = o.target.equals("*")
                        || (o.target.equals("boss") && boss)
                        || o.target.equalsIgnoreCase(mobKey)
                        || o.target.equalsIgnoreCase(typeId);
                if (!match) continue;
                prog[i]++;
                Component what = o.target.equals("*") ? Component.literal("Monstres vaincus")
                        : o.target.equals("boss") ? Component.literal("Boss vaincus")
                        : o.target.contains(":") ? Component.translatable("entity." + o.target.replace(':', '.'))
                        : Component.translatable("entity.mmorpg." + o.target);
                p.sendOverlayMessage(Component.literal("✦ " + q.name + " — ").withColor(0xFFD040)
                        .append(what.copy().withColor(0xFFFFFF))
                        .append(Component.literal(" : " + prog[i] + "/" + o.count).withColor(0xFFFFFF)));
                d.dirty = true;
            }
            if (!wasComplete && completable(p, d, e.getKey())) {
                Net.toPlayer(p, new Payloads.Notify(Payloads.Notify.QUEST, com.mmorpg.quest.QuestKind.of(e.getKey(), q).label.toUpperCase(java.util.Locale.ROOT) + " : OBJECTIFS ACCOMPLIS",
                        q.name + (q.auto ? " — étape validée" : " — retournez voir " + (q.lore != null ? q.lore.donor : "un Maître des Quêtes")), 0x60FF80));
                p.level().playSound(null, p.blockPosition(), com.mmorpg.registry.ModSounds.CHIME.get(), SoundSource.PLAYERS, 0.9f, 1.1f);
            }
        }
    }
}
