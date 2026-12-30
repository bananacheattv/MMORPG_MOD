package com.mmorpg.dungeon;

import com.mmorpg.entity.NpcEntity;
import com.mmorpg.network.Net;
import com.mmorpg.network.Payloads;
import com.mmorpg.network.S2COpenScreen;
import com.mmorpg.server.RpgPlayers;
import com.mmorpg.world.DungeonBuilder.DungeonType;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;

/**
 * Maitre des donjons : le PNJ place par {@code /setdonjon}. Il propose tous les donjons (ou un seul, selon son groupe « donjon:<id> »),
 * avec trois difficultes ; le joueur choisit, un ecran de chargement s'affiche et il entre dans son propre exemplaire.
 */
public final class DungeonMaster {
    public static final String GROUP_ALL = "donjon:*";

    private DungeonMaster() {
    }

    /** Niveau requis pour une difficulte (+5 par palier). */
    public static int requiredLevel(DungeonType t, int difficulty) {
        return t.level + 5 * difficulty;
    }

    private static boolean offers(NpcEntity npc, DungeonType t) {
        if(npc==null)return true;
        String g = npc.group();
        return g.isEmpty() || g.equals(GROUP_ALL) || g.equals("donjon:" + t.id);
    }

    public static void open(ServerPlayer p, NpcEntity npc) {
        if (!com.mmorpg.server.PortalAccess.require(p,"donjon")) return;
        var server = p.level().getServer();
        int level = RpgPlayers.get(p).level;
        String owner = InstanceManager.ownerKey(p);
        var choices=DungeonVariants.choices(server,owner);
        ListTag list = new ListTag();
        for (DungeonType t : DungeonType.values()) {
            if (!offers(npc, t)) continue;
            CompoundTag e = new CompoundTag();
            e.putString("id", t.id);
            e.putString("label", t.label);
            e.putInt("level", t.level);
            e.putString("lore", t.lore);
            e.putInt("color", t.color);
            for (int d = 0; d < 3; d++) {
                e.putInt("need" + d, requiredLevel(t, d));
                e.putString("variant"+d,DungeonVariants.description(choices.get(InstanceManager.pool(t,d))));
                e.putBoolean("resume" + d, InstanceManager.hasInstance(server, InstanceManager.pool(t, d), owner));
            }
            list.add(e);
        }
        CompoundTag data = new CompoundTag();
        data.putInt("npc", npc==null?-1:npc.getId());
        data.putString("name", npc==null?"Portail des donjons":npc.displayName());
        data.putInt("playerLevel", level);
        data.put("dungeons", list);
        Net.toPlayer(p, new S2COpenScreen(S2COpenScreen.DUNGEON_MASTER, data));
    }

    /** Fiche d'un seul donjon, ouverte en traversant son arche : boss, creatures, butin, groupe et trois difficultes. */
    public static void openPortal(ServerPlayer p, DungeonType t) {
        if (t == null || !com.mmorpg.server.PortalAccess.require(p, "donjon")) return;
        var server = p.level().getServer();
        String owner = InstanceManager.ownerKey(p);
        var choices = DungeonVariants.choices(server, owner);
        CompoundTag e = new CompoundTag();
        e.putString("id", t.id);
        e.putString("label", t.label);
        e.putInt("level", t.level);
        e.putString("lore", t.lore);
        e.putInt("color", t.color);
        e.putString("boss", t.boss);
        var bossCfg = com.mmorpg.config.ConfigManager.mob(t.boss);
        e.putString("bossName", bossCfg != null && !bossCfg.displayName.isEmpty() ? bossCfg.displayName : t.boss);
        ListTag mobs = new ListTag();
        for (String m : t.mobs) {
            if (m.equals(t.boss)) continue;
            var c = com.mmorpg.config.ConfigManager.mob(m);
            CompoundTag mt = new CompoundTag();
            mt.putString("key", m);
            mt.putString("name", c != null && !c.displayName.isEmpty() ? c.displayName : m);
            mobs.add(mt);
            if (mobs.size() >= 5) break;
        }
        e.put("mobs", mobs);
        ListTag loot = new ListTag();
        for (String l : t.loot) loot.add(net.minecraft.nbt.StringTag.valueOf(l));
        e.put("loot", loot);
        for (int d = 0; d < 3; d++) {
            e.putInt("need" + d, requiredLevel(t, d));
            e.putString("variant" + d, DungeonVariants.description(choices.get(InstanceManager.pool(t, d))));
            e.putBoolean("resume" + d, InstanceManager.hasInstance(server, InstanceManager.pool(t, d), owner));
        }
        ListTag group = new ListTag();
        var party = com.mmorpg.server.PartyManager.partyOf(p);
        for (java.util.UUID id : party != null ? party.members : java.util.Set.of(p.getUUID())) {
            ServerPlayer m = server.getPlayerList().getPlayer(id);
            CompoundTag gt = new CompoundTag();
            gt.putString("name", m != null ? m.getName().getString() : "Hors ligne");
            gt.putInt("level", m != null ? RpgPlayers.get(m).level : 0);
            gt.putString("cls", m != null ? RpgPlayers.get(m).playerClass.name() : "");
            gt.putBoolean("leader", party != null && id.equals(party.leader));
            gt.putBoolean("online", m != null);
            group.add(gt);
        }
        e.put("group", group);
        e.putInt("playerLevel", RpgPlayers.get(p).level);
        Net.toPlayer(p, new S2COpenScreen(S2COpenScreen.DUNGEON_PORTAL, e));
    }

    /** Choix du joueur : verifications cote serveur (distance, niveau, donjon propose) puis entree. */
    public static void enter(ServerPlayer p, Payloads.DungeonEnter packet) {
        Entity e = p.level().getEntity(packet.npc());
        NpcEntity npc=e instanceof NpcEntity n?n:null;
        boolean porte = packet.npc() == -1 && com.mmorpg.server.AdventurePortals.nearPorte(p, DungeonType.byId(packet.dungeon()));
        if(packet.npc()==-1){if(!porte&&!com.mmorpg.server.AdventurePortals.nearDungeonMenu(p))return;}
        else if(npc==null||npc.role()!=NpcEntity.Role.DONJON||npc.distanceToSqr(p)>100||!p.hasLineOfSight(npc))return;
        DungeonType t = DungeonType.byId(packet.dungeon());
        int d = packet.difficulty();
        if (t == null || d < 0 || d > 2 || !offers(npc, t)) return;
        if (RpgPlayers.get(p).level < requiredLevel(t, d) && !p.hasInfiniteMaterials()) {
            p.sendOverlayMessage(Component.literal("Niveau " + requiredLevel(t, d) + " requis pour ce donjon.").withColor(0xFF5050));
            return;
        }
        InstanceManager.enterPool(p, InstanceManager.pool(t, d));
    }
}
