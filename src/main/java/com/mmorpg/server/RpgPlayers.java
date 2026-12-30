package com.mmorpg.server;

import com.mmorpg.MMORPG;
import com.mmorpg.config.ConfigManager;
import com.mmorpg.cosmetic.Cosmetic;
import com.mmorpg.network.Net;
import com.mmorpg.network.Payloads;
import com.mmorpg.network.S2COpenScreen;
import com.mmorpg.pet.PetType;
import com.mmorpg.registry.ModAttachments;
import com.mmorpg.registry.ModItems;
import com.mmorpg.rpg.Buff;
import com.mmorpg.rpg.BuffType;
import com.mmorpg.rpg.LevelSystem;
import com.mmorpg.rpg.PlayerClass;
import com.mmorpg.rpg.PlayerData;
import com.mmorpg.rpg.PublicPlayerData;
import com.mmorpg.rpg.Stat;
import com.mmorpg.rpg.StatBlock;
import com.mmorpg.rpg.StatCalculator;
import com.mmorpg.skill.Skill;
import com.mmorpg.skill.Skills;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.UUID;

/** Logique serveur des joueurs : statistiques, experience, niveaux, regeneration et synchronisation. */
public final class RpgPlayers {
    private static final net.minecraft.resources.Identifier SPEED_ID = MMORPG.id("rpg_speed");
    private static final net.minecraft.resources.Identifier ATK_SPEED_ID = MMORPG.id("rpg_attack_speed");
    private static final Map<UUID, Integer> EQUIP_HASH = new HashMap<>();
    private static final Map<UUID, float[]> LAST_VITALS = new HashMap<>();
    private static final Map<UUID, Integer> QUEST_SIG = new HashMap<>();

    private RpgPlayers() {
    }

    public static PlayerData get(Player player) {
        return player.getData(ModAttachments.PLAYER);
    }

    // ================================================================== statistiques

    public static void recompute(ServerPlayer player) {
        PlayerData d = get(player);
        StatBlock old = d.stats;
        double oldMax = old.get(Stat.MAX_HP);
        d.stats = StatCalculator.compute(player, d);
        double max = d.stats.get(Stat.MAX_HP);
        double maxMana = d.stats.get(Stat.MAX_MANA);
        if (d.hp < 0) {
            d.hp = (float) max;
        } else if (oldMax > 0 && Math.abs(oldMax - max) > 0.01) {
            // conserve le pourcentage de vie lors d'un changement d'equipement
            d.hp = (float) Math.min(max, d.hp * (max / oldMax));
        }
        d.hp = (float) Math.min(d.hp, max);
        if (d.mana < 0) d.mana = (float) maxMana;
        d.mana = (float) Math.min(d.mana, maxMana);

        applyModifier(player.getAttribute(Attributes.MOVEMENT_SPEED), SPEED_ID, d.stats.get(Stat.SPEED) / 100.0);
        applyModifier(player.getAttribute(Attributes.ATTACK_SPEED), ATK_SPEED_ID, d.stats.get(Stat.ATK_SPEED) / 100.0);
        EQUIP_HASH.put(player.getUUID(), StatCalculator.equipmentHash(player));
        d.dirty = true;
    }

    private static void applyModifier(AttributeInstance inst, net.minecraft.resources.Identifier id, double value) {
        if (inst == null) return;
        AttributeModifier existing = inst.getModifier(id);
        if (existing != null && Math.abs(existing.amount() - value) < 1e-4) return;
        inst.removeModifier(id);
        if (Math.abs(value) > 1e-4) {
            inst.addTransientModifier(new AttributeModifier(id, value, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL));
        }
    }

    public static void recomputeAndSync(ServerPlayer player) {
        recompute(player);
        sync(player);
    }

    // ================================================================== synchronisation

    public static void sync(ServerPlayer player) {
        player.refreshTabListName();
        PlayerData d = get(player);
        CompoundTag t = d.save();
        t.remove("guild_receipts");                                // recus de guilde : serveur seulement (le client ne s'en sert pas)
        var features=new CompoundTag();for(String key:FeatureFlags.KEYS)features.putBoolean(key,FeatureFlags.enabled(player.level().getServer(),key));t.put("features",features);t.putBoolean("op",com.mmorpg.admin.PlayerAdmin.allowed(player));
        t.putBoolean("creativeAllowed",CreativeAccess.allowed(player));t.putInt("guardBroken",com.mmorpg.combat.ShieldGuard.brokenTicks(player));
        t.putString("backend",com.mmorpg.network.NetworkConfig.current.role.name());
        t.store("statBlock", com.mojang.serialization.Codec.DOUBLE.listOf(), toList(d.stats.raw()));
        t.putLong("xpToNext", LevelSystem.xpToNext(d.level));
        t.putInt("skillPoints", d.availableSkillPoints());
        long now = player.level().getGameTime();
        CompoundTag cds = new CompoundTag();
        for (Map.Entry<String, Long> e : d.cooldowns.entrySet()) {
            long rem = e.getValue() - now;
            if (rem > 0) cds.putInt(e.getKey(), (int) rem);
        }
        t.put("cooldowns", cds);
        CompoundTag buffs = new CompoundTag();
        for (Buff b : d.buffs.values()) {
            CompoundTag bt = new CompoundTag();
            bt.putInt("rem", b.remaining(now));
            bt.putInt("total", b.totalTicks);
            buffs.put(b.type.name(), bt);
        }
        t.put("buffs", buffs);
        t.putString("activeMount", d.activeMount);
        t.put("quests", QuestManager.activeTag(player, d));
        t.put("declined", QuestManager.declinedTag(player, d));
        t.put("questExtra", QuestManager.extraTag(player, d));
        Net.toPlayer(player, new Payloads.SyncPlayer(t));
        d.dirty = false;
        sendVitals(player, true);
        updatePublic(player);
    }

    private static List<Double> toList(double[] raw) {
        List<Double> l = new ArrayList<>(raw.length);
        for (double v : raw) l.add(v);
        return l;
    }

    public static void sendVitals(ServerPlayer player, boolean force) {
        PlayerData d = get(player);
        float[] v = {d.hp, (float) d.stats.get(Stat.MAX_HP), d.mana, (float) d.stats.get(Stat.MAX_MANA)};
        float[] last = LAST_VITALS.get(player.getUUID());
        if (!force && last != null && Math.abs(last[0] - v[0]) < 0.05f && Math.abs(last[2] - v[2]) < 0.05f
                && last[1] == v[1] && last[3] == v[3]) {
            return;
        }
        LAST_VITALS.put(player.getUUID(), v);
        Net.toPlayer(player, new Payloads.Vitals(v[0], v[1], v[2], v[3]));
    }

    public static void updatePublic(ServerPlayer player) {
        PlayerData d = get(player);
        PublicPlayerData pub = new PublicPlayerData();pub.pvpTitle=d.pvpTitle;pub.skin=d.skin;pub.rankLabel=d.rankLabel;pub.rankColor=d.rankColor;
        pub.playerClass = d.playerClass.ordinal();
        pub.level = d.level;
        pub.evolution = d.evolutionTier();
        for (Cosmetic.Category c : Cosmetic.Category.values()) {
            String id = d.equippedCosmetics.get(c);
            if (id != null && !id.isEmpty()) pub.cosmetics.add(id);
        }
        double max = d.stats.get(Stat.MAX_HP);
        pub.hpFraction = max > 0 ? (float) (d.hp / max) : 1;
        PublicPlayerData old = player.getExistingDataOrNull(ModAttachments.PUBLIC);
        if (!pub.sameAs(old)) {
            player.setData(ModAttachments.PUBLIC, pub);
        }
    }

    // ================================================================== boucle

    public static void tick(ServerPlayer player) {
        PlayerData d = get(player);
        long now = player.level().getGameTime();
        if (d.stats.get(Stat.MAX_HP) <= 0 || d.hp < 0) {
            recompute(player);
        }
        if (now % 20 == 0 && (d.xpCharmSeconds > 0 || d.luckCharmSeconds > 0)) {
            d.xpCharmSeconds = Math.max(0, d.xpCharmSeconds - 1);
            d.luckCharmSeconds = Math.max(0, d.luckCharmSeconds - 1);
            d.dirty = true;
        }
        // effets expires
        boolean buffsChanged = false;
        Iterator<Buff> it = d.buffs.values().iterator();
        while (it.hasNext()) {
            Buff b = it.next();
            if (b.expiresAt <= now) {
                it.remove();
                buffsChanged = true;
            } else if (b.type.nucleus()) {
                if (now % 4 == 0 && player.isAlive() && !player.isSpectator()) if (NucleusAura.strongest(d, b)) NucleusAura.tick(player, b, now);
            } else if (b.type == BuffType.SACRED_AURA && now % 20 == 0) {
                heal(player, d.stats.get(Stat.MAX_HP) * b.magnitude, true);
            } else if (b.type == BuffType.ARCANE_EXHAUSTION && now % 20 == 0) {
                d.mana=(float)Math.max(0,d.mana-d.stats.get(Stat.MAX_MANA)*.025);
            }
        }
        if (buffsChanged) recompute(player);
        // changement d'equipement
        if (now % 5 == 0) {
            Integer h = EQUIP_HASH.get(player.getUUID());
            if (h == null || h != StatCalculator.equipmentHash(player)) {
                recompute(player);
            }
        }
        // regeneration
        if (player.isAlive()) {
            double maxHp = d.stats.get(Stat.MAX_HP);
            double maxMana = d.stats.get(Stat.MAX_MANA);
            // One discrete pulse every five seconds, independent of food and the old base regen stat.
            if (player.tickCount % 100 == 0) d.hp = (float) Math.min(maxHp, d.hp + maxHp * 0.01*com.mmorpg.combat.MobDebuffs.healingMultiplier(player));
            d.mana = (float) Math.min(maxMana, d.mana + d.stats.get(Stat.MANA_REGEN) * (com.mmorpg.dungeon.DungeonBalance.inDungeon(player.level()) ? com.mmorpg.dungeon.DungeonBalance.manaRegen(d.playerClass) : 1.0) / 20.0);
            syncVanillaHealth(player);
        }
        // pieces d'or ramassees -> porte-monnaie ; suivi des objectifs de collecte
        if (now % 10 == 0) {
            depositCoins(player);
        }
        if (now % 40 == 0 && !d.activeQuests.isEmpty()) {
            int sig = QuestManager.collectSignature(player, d);
            Integer old = QUEST_SIG.put(player.getUUID(), sig);
            if (old == null || old != sig) d.dirty = true;
        }
        if (d.dirty) {
            sync(player);
        } else if (now % 4 == 0) {
            sendVitals(player, false);
            if (now % 20 == 0) updatePublic(player);
        }
        if (now % 20 == 0) {
            PetManager.maintain(player);
        }
    }

    /** La sante vanilla suit le pourcentage de PV RPG (les coeurs vanilla sont masques). */
    public static void syncVanillaHealth(ServerPlayer player) {
        PlayerData d = get(player);
        double max = d.stats.get(Stat.MAX_HP);
        if (max <= 0) return;
        float desired = (float) Math.max(0.5, player.getMaxHealth() * d.hp / max);
        if (d.hp <= 0) return;
        if (Math.abs(player.getHealth() - desired) > 0.01f) {
            player.setHealth(desired);
        }
    }

    // ================================================================== vie / mana

    public static void heal(ServerPlayer player, double amount, boolean showText) {
        PlayerData d = get(player);
        double max = d.stats.get(Stat.MAX_HP);
        float before = d.hp;
        d.hp = (float) Math.min(max, d.hp + Math.max(0, amount)*com.mmorpg.combat.MobDebuffs.healingMultiplier(player));
        var arena=com.mmorpg.competition.ArenaManager.session(player.getUUID());if(arena!=null&&arena.active&&player.getLastHurtByPlayer() instanceof ServerPlayer attacker&&arena.match.enemy(player.getUUID(),attacker.getUUID()))arena.match.contribution(player.getUUID()).healing+=Math.max(0,d.hp-before);
        if (showText && d.hp - before >= 1) {
            CombatTexts.send(player, player.getX(), player.getY() + player.getBbHeight() + 0.3, player.getZ(), d.hp - before, Payloads.CombatText.HEAL);
        }
        syncVanillaHealth(player);
    }

    public static void healPercent(ServerPlayer player, double pct) {
        heal(player, get(player).stats.get(Stat.MAX_HP) * pct, true);
    }

    public static void restoreMana(ServerPlayer player, double amount) {
        PlayerData d = get(player);
        d.mana = (float) Math.min(d.stats.get(Stat.MAX_MANA), d.mana + amount);
        sendVitals(player, true);
    }

    public static void restoreManaPercent(ServerPlayer player, double pct) {
        PlayerData d = get(player);
        double amount = d.stats.get(Stat.MAX_MANA) * pct;
        restoreMana(player, amount);
        CombatTexts.send(player, player.getX(), player.getY() + player.getBbHeight() + 0.3, player.getZ(), (float) amount, Payloads.CombatText.MANA);
    }

    public static void fullRestore(ServerPlayer player) {
        PlayerData d = get(player);
        d.hp = (float) d.stats.get(Stat.MAX_HP);
        d.mana = (float) d.stats.get(Stat.MAX_MANA);
        syncVanillaHealth(player);
        sendVitals(player, true);
    }

    // ================================================================== experience

    /**
     * Experience de la recolte (minerais, cultures) : un dixieme seulement de la valeur de base, le reste tire au sort (3 donne 1 fois sur
     * 3,3 une unite) ; l'essentiel de l'experience vient du combat contre les monstres.
     */
    public static void giveGatherXp(ServerPlayer player, long base) {
        long xp = base / 10 + (player.getRandom().nextInt(10) < base % 10 ? 1 : 0);
        if (xp > 0) giveXp(player, xp, false);
    }

    /** Vrai si le joueur a atteint un palier (25/50/75/100) dont la quete d'evolution n'est pas terminee. */
    public static boolean evolutionLocked(PlayerData d) {
        return d.evolution < PlayerClass.tier(d.level) && evolutionQuestExists(d.evolution + 1);
    }

    private static boolean evolutionQuestExists(int tier) {
        return ConfigManager.quests().values().stream().anyMatch(q -> q.rewards.evolution == tier);
    }

    /** Sans quete d'evolution pour un palier, il est acquis avec le niveau. */
    private static void grantFreeEvolution(PlayerData d) {
        while (d.evolution < PlayerClass.tier(d.level) && !evolutionQuestExists(d.evolution + 1)) {
            d.evolution++;
            d.dirty = true;
        }
    }

    public static void giveXp(ServerPlayer player, long amount, boolean fromKill) {
        if (com.mmorpg.hub.ClassTrial.active(player)) return;          // essai de classe : aucune recompense
        if(amount>0&&get(player).playerClass.isPlayable())com.mmorpg.guild.GuildService.earned(player,amount);
        PlayerData d = get(player);
        if (!d.playerClass.isPlayable() || amount <= 0) return;
        if (d.level < LevelSystem.MAX_LEVEL && evolutionLocked(d)) return;                                 // palier 25/50/75 : XP gelee tant que la quete d'evolution n'est pas faite
        amount = Math.max(1, Math.round(amount * ConfigManager.general().xpMultiplier * (d.xpCharmSeconds > 0 ? 1.25 : 1.0)*(1+(com.mmorpg.guild.GuildBuffs.active(d,com.mmorpg.guild.GuildBuffs.Kind.SAVOIR)?d.guildLevel*.01:0))));
        long toSpec = d.level >= LevelSystem.MAX_LEVEL ? amount : amount * d.specPct / 100;   // niveau max : tout va en specialite
        if (toSpec > 0) {
            d.specXp += toSpec;
            amount -= toSpec;
            d.dirty = true;
            if (amount <= 0) return;
        }
        AdventureSummary.count(player,"xp",amount);
        d.xp += amount;
        CombatTexts.send(player, player.getX(), player.getY() + player.getBbHeight() + 0.6, player.getZ(), amount, Payloads.CombatText.XP);
        boolean leveled = false;
        int oldLevel = d.level;
        while (d.level < LevelSystem.MAX_LEVEL && !evolutionLocked(d) && d.xp >= LevelSystem.xpToNext(d.level)) {
            d.xp -= LevelSystem.xpToNext(d.level);
            d.level++;
            d.attributePoints += LevelSystem.ATTRIBUTE_POINTS_PER_LEVEL;
            leveled = true;
        }
        if (d.level >= LevelSystem.MAX_LEVEL || evolutionLocked(d)) d.xp = 0;
        if (leveled) {
            onLevelUp(player, oldLevel, d.level);
            com.mmorpg.achievement.Achievements.max(player, com.mmorpg.achievement.Achievement.LEVEL, d.level);
        }
        d.dirty = true;
    }

    private static void onLevelUp(ServerPlayer player, int oldLevel, int newLevel) {
        PlayerData d = get(player);
        List<Skill> unlocked = d.unlockSkills();
        recompute(player);
        fullRestore(player);
        ServerLevel level = player.level();
        level.sendParticles(ParticleTypes.TOTEM_OF_UNDYING, player.getX(), player.getY() + 1, player.getZ(), 50, 0.4, 0.8, 0.4, 0.4);
        level.playSound(null, player.blockPosition(), com.mmorpg.registry.ModSounds.LEVELUP.get(), SoundSource.PLAYERS, 1f, 1f);
        int oldTier = PlayerClass.tier(oldLevel);
        int newTier = PlayerClass.tier(newLevel);
        grantFreeEvolution(d);
        if (newTier > oldTier && d.evolution < newTier) {
            // l'evolution se debloque aupres du Maitre des classes
            Net.toPlayer(player, new Payloads.Notify(Payloads.Notify.EVOLUTION, "ÉVOLUTION DISPONIBLE",
                    "Rendez-vous auprès du Maître des classes", d.playerClass.color));
            player.sendSystemMessage(Component.literal("✦ Vous pouvez évoluer en " + d.playerClass.evolutions[newTier]
                    + " : accomplissez l'épreuve du Maître des classes.").withColor(0xE8C060));
        } else if (newTier > oldTier) {
            announceEvolution(player, d);
        } else {
            Net.toPlayer(player, new Payloads.Notify(Payloads.Notify.LEVEL_UP, "NIVEAU " + newLevel,
                    "+" + (newLevel - oldLevel) * LevelSystem.ATTRIBUTE_POINTS_PER_LEVEL + " points d'attribut", 0xFFD040));
        }
        for (Skill s : unlocked) {
            player.sendSystemMessage(Component.literal("✦ Nouvelle compétence débloquée : ").withColor(0xE8C060)
                    .append(Component.literal(s.name).withColor(d.playerClass.color & 0xFFFFFF)));
        }
        for (Cosmetic c : Cosmetic.values()) {
            if (c.unlockLevel > 0 && c.unlockLevel <= newLevel && d.cosmetics.add(c.id)) {
                player.sendSystemMessage(Component.literal("✦ Cosmétique débloqué : ").withColor(0xE8C060)
                        .append(Component.literal(c.label).withColor(c.color & 0xFFFFFF)));
            }
        }
    }

    /** Effets et annonce d'une nouvelle evolution (palier effectif du joueur). */
    public static void announceEvolution(ServerPlayer player, PlayerData d) {
        String title = d.title();
        ServerLevel level = player.level();
        Net.toPlayer(player, new Payloads.Notify(Payloads.Notify.EVOLUTION, "ÉVOLUTION !", "Vous devenez " + title, d.playerClass.color));
        level.playSound(null, player.blockPosition(), com.mmorpg.registry.ModSounds.FANFARE.get(), SoundSource.PLAYERS, 0.7f, 1.2f);
        level.sendParticles(ParticleTypes.END_ROD, player.getX(), player.getY() + 1, player.getZ(), 80, 0.6, 1.2, 0.6, 0.25);
        if (ConfigManager.general().announceEvolutions) {
            player.level().getServer().getPlayerList().broadcastSystemMessage(
                    Component.literal("✦ ").withColor(0xFFD040)
                            .append(player.getDisplayName())
                            .append(Component.literal(" a évolué en ").withColor(0xE0D8C0))
                            .append(Component.literal(title).withColor(d.playerClass.color & 0xFFFFFF))
                            .append(Component.literal(" (niveau " + d.level + ") !").withColor(0xE0D8C0)), false);
        }
    }

    /** Recompense d'une quete d'evolution : debloque le palier (applique tout de suite si le niveau le permet). */
    public static void unlockEvolution(ServerPlayer player, int tier) {
        PlayerData d = get(player);
        int before = d.evolutionTier();
        d.evolution = Math.max(d.evolution, Math.min(4, tier));
        recompute(player);
        if (d.evolutionTier() > before) announceEvolution(player, d);
        sync(player);
    }

    public static void setLevel(ServerPlayer player, int level) {
        PlayerData d = get(player);
        int old = d.level;
        d.level = Math.max(1, Math.min(LevelSystem.MAX_LEVEL, level));
        d.xp = 0;
        int spent = 0;
        for (int a : d.allocated) spent += a;
        d.attributePoints = Math.max(0, LevelSystem.attributePointsAt(d.level) - spent);
        if (spent > LevelSystem.attributePointsAt(d.level)) d.resetAttributes();
        if (d.level < old) {
            // retire les competences au-dessus du niveau
            d.skillRanks.entrySet().removeIf(e -> {
                Skill s = Skills.get(e.getKey());
                return s == null || s.unlockLevel > d.level;
            });
            for (int i = 0; i < d.skillBar.length; i++) {
                if (!d.skillRanks.containsKey(d.skillBar[i])) d.skillBar[i] = "";
            }
            while (d.spentSkillPoints() > LevelSystem.skillPointsAt(d.level, d.playerClass)) {
                d.skillRanks.replaceAll((k, v) -> Math.max(1, v - 1));
            }
        }
        if (d.level > old) onLevelUp(player, old, d.level);
        recomputeAndSync(player);
    }

    // ================================================================== actions joueur

    public static void selectClass(ServerPlayer player, PlayerClass cls) {
        PlayerData d = get(player);
        if (!cls.isPlayable() || d.playerClass.isPlayable()) return;
        d.playerClass = cls;
        d.skillRanks.clear();
        java.util.Arrays.fill(d.skillBar, "");
        d.unlockSkills();
        d.attributePoints = LevelSystem.attributePointsAt(d.level);
        java.util.Arrays.fill(d.allocated, 0);
        for (Cosmetic c : Cosmetic.values()) {
            if (c.unlockLevel > 0 && c.unlockLevel <= d.level) d.cosmetics.add(c.id);
        }
        boolean first = !d.classChosenOnce && com.mmorpg.quest.DefaultQuests.tutorialIds().isEmpty();
        d.classChosenOnce = true;
        d.hp = -1;
        d.mana = -1;
        if (first) giveStarterKit(player, d);
        recompute(player);
        fullRestore(player);
        sync(player);
        ServerLevel level = player.level();
        level.sendParticles(ParticleTypes.TOTEM_OF_UNDYING, player.getX(), player.getY() + 1, player.getZ(), 40, 0.4, 0.8, 0.4, 0.3);
        level.playSound(null, player.blockPosition(), com.mmorpg.registry.ModSounds.SUCCESS.get(), SoundSource.PLAYERS, 1f, 1f);
        Net.toPlayer(player, new Payloads.Notify(Payloads.Notify.EVOLUTION, cls.label.toUpperCase(java.util.Locale.ROOT),
                "Votre aventure commence !", cls.color));
    }

    /** Pioche et houe du debutant : de quoi extraire la Verdite des Mines d'Aeloria et cultiver les premieres graines. */
    public static void giveStarterTools(ServerPlayer player) {
        give(player, ModItems.get("pioche_debutant"), 1);
        give(player, ModItems.get("houe_debutant"), 1);
        player.sendSystemMessage(Component.literal("Vous avez reçu une ").withColor(0xE0D8C0)
                .append(Component.literal("pioche").withColor(0xFFD040))
                .append(Component.literal(" et une ").withColor(0xE0D8C0))
                .append(Component.literal("houe du débutant").withColor(0xFFD040))
                .append(Component.literal(" : les mines et les terres labourées vous attendent.").withColor(0xE0D8C0)));
    }

    /** Premiere classe choisie : arme, armure, outils de debutant et canne. */
    private static void giveStarterKit(ServerPlayer player, PlayerData d) {
        for (String slot : new String[] {"@arme", "@casque", "@plastron", "@jambieres", "@bottes"}) {
            give(player, com.mmorpg.crafting.ForgeRecipes.resolveItem(TutorialKit.resolve(slot, d.playerClass)), 1);
        }
        give(player, ModItems.get("canne_apprenti"), 1);
        giveStarterTools(player);
    }

    public static void give(ServerPlayer player, Item item, int count) {
        if (item == null) return;
        ItemStack stack = new ItemStack(item, count);
        int before = stack.getCount();
        boolean accepted = player.getInventory().add(stack);
        AdventureSummary.item(player,item,before-stack.getCount());
        if (!accepted) {
            player.drop(stack, false, net.minecraft.util.Prediction.SERVER_ONLY);
        }
    }

    public static void allocate(ServerPlayer player, int attr, int amount) {
        PlayerData d = get(player);
        if (attr < 0 || attr >= Stat.PRIMARIES.length || amount <= 0 || !d.playerClass.isPlayable()) return;
        amount = Math.min(amount, d.attributePoints);
        if (amount <= 0) return;
        d.attributePoints -= amount;
        d.allocated[attr] += amount;
        recomputeAndSync(player);
    }

    public static void upgradeSkill(ServerPlayer player, String id) {
        PlayerData d = get(player);
        Skill s = Skills.get(id);
        if (s == null || !d.isSkillUnlocked(s)) return;
        int rank = d.skillRank(id);
        if (rank >= Skill.MAX_RANK || d.availableSkillPoints() <= 0) return;
        d.skillRanks.put(id, rank + 1);
        player.level().playSound(null, player.blockPosition(), SoundEvents.ENCHANTMENT_TABLE_USE, SoundSource.PLAYERS, 0.7f, 1.3f);
        recomputeAndSync(player);
    }

    public static void assignSkill(ServerPlayer player, int slot, String id) {
        PlayerData d = get(player);
        if (slot < 0 || slot >= PlayerData.SKILL_SLOTS) return;
        if (id.isEmpty()) {
            d.skillBar[slot] = "";
        } else {
            Skill s = Skills.get(id);
            if (s == null || s.passive || !d.isSkillUnlocked(s)) return;
            for (int i = 0; i < d.skillBar.length; i++) {
                if (d.skillBar[i].equals(id)) d.skillBar[i] = d.skillBar[slot];
            }
            d.skillBar[slot] = id;
        }
        sync(player);
    }

    public static void equipCosmetic(ServerPlayer player, int category, String id) {
        PlayerData d = get(player);
        Cosmetic.Category[] cats = Cosmetic.Category.values();
        if (category < 0 || category >= cats.length) return;
        Cosmetic.Category cat = cats[category];
        if (id.isEmpty()) {
            d.equippedCosmetics.remove(cat);
        } else {
            Cosmetic c = Cosmetic.byId(id);
            if (c == null || c.category != cat || !d.cosmetics.contains(id)) return;
            d.equippedCosmetics.put(cat, id);
        }
        sync(player);
    }

    public static void unlockPet(ServerPlayer player, PetType pet) {
        PlayerData d = get(player);
        if (d.petXp.containsKey(pet.id)) {
            PetManager.addPetXp(player, pet.id, 400);
            player.sendSystemMessage(Component.literal("Votre " + pet.label + " gagne 400 points d'expérience.").withColor(0xE8C060));
        } else {
            d.petXp.put(pet.id, 0);
            Net.toPlayer(player, new Payloads.Notify(Payloads.Notify.DISCOVERY, "NOUVEAU FAMILIER", pet.label, pet.color));
            player.level().playSound(null, player.blockPosition(), SoundEvents.CHICKEN_EGG, SoundSource.PLAYERS, 1f, 0.8f);
            if (d.activePet.isEmpty()) {
                PetManager.setActive(player, pet.id);
            }
        }
        recomputeAndSync(player);
    }

    public static void unlockRandomCosmetic(ServerPlayer player) {
        PlayerData d = get(player);
        List<Cosmetic> locked = new ArrayList<>();
        for (Cosmetic c : Cosmetic.values()) {
            if (c.unlockLevel < 0 && !d.cosmetics.contains(c.id)) locked.add(c);
        }
        if (locked.isEmpty()) {
            give(player, ModItems.PIECE_OR.get(), 50);
            player.sendSystemMessage(Component.literal("Vous possédez déjà tous les cosmétiques ! Vous recevez 50 pièces d'or.").withColor(0xE8C060));
            return;
        }
        Cosmetic c = locked.get(player.getRandom().nextInt(locked.size()));
        d.cosmetics.add(c.id);
        Net.toPlayer(player, new Payloads.Notify(Payloads.Notify.DISCOVERY, "COSMÉTIQUE OBTENU", c.label, c.color));
        sync(player);
    }

    public static void openClassSelection(ServerPlayer player) {
        Net.toPlayer(player, S2COpenScreen.classSelect());
    }

    // ================================================================== cycle de vie

    public static void onLogin(ServerPlayer player) {
        com.mmorpg.hub.HubManager.ensureHub(player.level().getServer());
        PlayerData d = get(player);
        d.unlockSkills();
        grantFreeEvolution(d);
        for (Cosmetic c : Cosmetic.values()) {
            if (c.unlockLevel > 0 && c.unlockLevel <= d.level) d.cosmetics.add(c.id);
        }
        d.equippedCosmetics.entrySet().removeIf(e -> {
            Cosmetic c = Cosmetic.byId(e.getValue());
            return c == null || c.category != e.getKey() || !d.cosmetics.contains(c.id);
        });
        recompute(player);
        if (d.hp <= 0) d.hp = (float) d.stats.get(Stat.MAX_HP);
        if (!d.tutorialInit) {      // les joueurs deja en jeu avant le tutoriel le considerent termine ; les nouveaux commencent sans rien
            d.tutorialInit = true;
            if (d.starterTools || d.classChosenOnce) MascotGuide.skipTutorial(d);
            d.starterTools = true;
        }
        com.mmorpg.job.JobSystem.syncRewards(player, d);
        sync(player);
        BestiaryInfo.sendTo(player);
        PartyManager.sync(player);
        if (com.mmorpg.network.NetworkPlayers.isArriving(player) || !com.mmorpg.network.NetworkConfig.town()) return;
        if (!d.playerClass.isPlayable() && !com.mmorpg.hub.ClassTrial.active(player)) {
            // hub construit : cinematique a la premiere arrivee, puis choix aupres des Maitres de classe ; sinon ecran de choix classique
            if (com.mmorpg.hub.HubData.get(player.level().getServer()).exists()) {
                var hubData = com.mmorpg.hub.ClassTrial.data(player);
                if (!hubData.cinematicSeen) {
                    if (ConfigManager.general().hubCinematic) {
                        com.mmorpg.hub.CinematicManager.start(player, true);
                    } else {
                        hubData.cinematicSeen = true;
                        com.mmorpg.hub.HubManager.goToHub(player);
                        player.sendOverlayMessage(net.minecraft.network.chat.Component.literal("Parlez aux Maîtres de classe : essayez, puis choisissez votre voie.").withColor(0xFFE6A0));
                    }
                } else if (!player.level().dimension().equals(com.mmorpg.hub.HubManager.HUB_DIM)) {
                    com.mmorpg.hub.HubManager.goToHub(player);          // pas encore de classe : on se reconnecte toujours dans le hub
                }
            } else if (ConfigManager.general().openClassSelectionOnJoin) {
                openClassSelection(player);
            }
        } else if (d.playerClass.isPlayable() && player.level().dimension().equals(com.mmorpg.hub.HubManager.HUB_DIM)) {
            com.mmorpg.hub.HubManager.goToSpawn(player);                // un joueur qui a sa classe retrouve le spawn commun, pas le hub
        }
    }

    /** Zone (mines ou plaines) ou le joueur est mort : il y reapparait au lieu du spawn principal. */

    public static void onRespawn(ServerPlayer player) {
        PlayerData d = get(player);
        d.buffs.values().removeIf(b -> !b.type.nucleus());
        d.cooldowns.clear();
        recompute(player);
        fullRestore(player);
        sync(player);
    }

    public static void onDeath(ServerPlayer player, String cause) {
        PlayerData d = get(player);
        d.hp = 0;
        if (com.mmorpg.dungeon.InstanceManager.noteDeath(player)) com.mmorpg.server.PortalOrigin.clearDeath(player); else com.mmorpg.server.PortalOrigin.markDeath(player);
        double loss = ConfigManager.general().deathXpLossPercent;
        long lost = 0;
        if (loss > 0 && d.playerClass.isPlayable() && d.level < LevelSystem.MAX_LEVEL) {
            lost = Math.round(LevelSystem.xpToNext(d.level) * loss / 100.0);
            lost = Math.min(lost, d.xp);
            if (lost > 0) {
                d.xp -= lost;
                d.dirty = true;
                player.sendSystemMessage(Component.literal("Vous avez perdu " + lost + " points d'expérience.").withColor(0xFF6060));
            }
        }
        // l'ecran de mort affiche l'experience perdue ; l'equipement, lui, est conserve (voir ServerEvents.onServerStarted)
        String lostLoot = SessionLoot.onDeath(player);          // mines et donjons : le butin de la session est perdu
        com.mmorpg.network.Net.toPlayer(player, new Payloads.DeathInfo(Math.max(0, lost), d.level, d.xp, LevelSystem.xpToNext(d.level), cause, lostLoot));
        PetManager.despawn(player);
        Qol.died(player);
    }

    public static void onLogout(ServerPlayer player) {
        SessionLoot.logout(player);
        PetManager.despawn(player);
        PartyManager.onLogout(player);
        ClickInteractions.forget(player);
        QUEST_SIG.remove(player.getUUID());
        EQUIP_HASH.remove(player.getUUID());
        LAST_VITALS.remove(player.getUUID());
    }

    // ================================================================== or

    /** Or gagne (butin, quetes, ventes) : compte pour les succes de richesse et le bilan d'aventure. */
    public static void addGold(ServerPlayer player, long amount, boolean showText) {
        if (amount <= 0) return;
        AdventureSummary.count(player,"gold",amount);
        com.mmorpg.achievement.Achievements.add(player, com.mmorpg.achievement.Achievement.GOLD_EARNED, amount);
        transferGold(player, amount, showText);
    }

    /**
     * Or qui change seulement de poche (retrait de banque, echange, paiement entre joueurs) : credite sans compter comme gagne,
     * sinon deposer puis retirer le meme or a la banque suffirait a obtenir « Magnat ».
     */
    public static void transferGold(ServerPlayer player, long amount, boolean showText) {
        if (amount <= 0) return;
        PlayerData d = get(player);
        d.gold += amount;
        d.dirty = true;
        if (showText) {
            CombatTexts.send(player, player.getX(), player.getY() + player.getBbHeight() + 0.45, player.getZ(), amount, Payloads.CombatText.GOLD);
        }
    }

    public static boolean takeGold(ServerPlayer player, long amount) {
        PlayerData d = get(player);
        if (amount <= 0) return true;
        if (d.gold < amount) return false;
        d.gold -= amount;
        d.dirty = true;
        return true;
    }

    /** Verse les pieces d'or de l'inventaire dans le porte-monnaie. */
    public static void depositCoins(ServerPlayer player) {
        var inv = player.getInventory();
        long total = 0;
        for (int i = 0; i < inv.getContainerSize(); i++) {
            ItemStack s = inv.getItem(i);
            if (s.is(ModItems.PIECE_OR.get())) {
                total += s.getCount();
                inv.setItem(i, ItemStack.EMPTY);
            }
        }
        if (total > 0) addGold(player, total, true);
    }

    // ================================================================== effets

    public static void addBuff(ServerPlayer player, BuffType type, int ticks, double magnitude, double magnitude2) {
        PlayerData d = get(player);
        long now = player.level().getGameTime();
        d.buffs.put(type, new Buff(type, magnitude, magnitude2, now + ticks, ticks));
        recompute(player);
        d.dirty = true;
    }

    public static Buff buff(Player player, BuffType type) {
        return get(player).buffs.get(type);
    }
}
