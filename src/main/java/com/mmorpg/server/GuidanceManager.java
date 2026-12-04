package com.mmorpg.server;

import com.mmorpg.hub.*;
import com.mmorpg.quest.QuestDef;
import com.mmorpg.config.ConfigManager;
import com.mmorpg.network.*;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.phys.Vec3;
import java.util.*;

/** Per-player navigation. Never teleports, reveals inventories, loads destination chunks or accepts quest actions. */
@net.neoforged.fml.common.EventBusSubscriber(modid=com.mmorpg.MMORPG.MODID)
public final class GuidanceManager {
    public record Target(String kind,String title,String label,String dimension,Vec3 pos,String backend) {
        public Target(String kind,String title,String label,String dimension,Vec3 pos){this(kind,title,label,dimension,pos,NetworkConfig.current.role.name());}
        public CompoundTag tag(){var t=new CompoundTag();t.putBoolean("active",true);t.putString("kind",kind);t.putString("title",title);t.putString("label",label);t.putString("dimension",dimension);t.putString("backend",backend);if(pos!=null){t.putBoolean("located",true);t.putDouble("x",pos.x);t.putDouble("y",pos.y);t.putDouble("z",pos.z);}return t;}
    }
    private record Sent(CompoundTag data,long tick){}
    private static final Map<UUID,Sent> SENT=new HashMap<>();
    @net.neoforged.bus.api.SubscribeEvent public static void tick(net.neoforged.neoforge.event.tick.ServerTickEvent.Post event){
        var server=event.getServer();if(server.getTickCount()%20!=0)return;
        for(var p:server.getPlayerList().getPlayers())send(p,false);
    }
    /** Les balayages d'entites du guidage (jusqu'a 160 blocs autour du joueur) sont couteux : le resultat est garde 3 secondes (ou jusqu'a la mort de l'entite trouvee). */
    private record Hit(long at,String key,net.minecraft.world.level.Level level,net.minecraft.world.entity.Entity found){}
    private static final Map<String,Hit> HITS=new HashMap<>();
    @SuppressWarnings("unchecked")
    private static <E extends net.minecraft.world.entity.Entity> Optional<E> scan(ServerPlayer p,String key,java.util.function.Supplier<Optional<E>> find){
        String id=p.getUUID()+key.substring(0,Math.min(key.length(),5));long now=p.level().getGameTime();var old=HITS.get(id);
        if(old!=null&&old.key().equals(key)&&old.level()==p.level()&&now-old.at()<60&&(old.found()==null||old.found().isAlive()&&!old.found().isRemoved()))return Optional.ofNullable((E)old.found());
        var result=find.get();HITS.put(id,new Hit(now,key,p.level(),result.orElse(null)));return result;
    }
    @net.neoforged.bus.api.SubscribeEvent public static void forgetHits(net.neoforged.neoforge.event.entity.player.PlayerEvent.PlayerLoggedOutEvent e){String id=e.getEntity().getUUID().toString();HITS.keySet().removeIf(k->k.startsWith(id));}
    public static void refresh(ServerPlayer p){send(p,true);}
    private static void send(ServerPlayer p,boolean force){
        long now=p.level().getServer().getTickCount();var target=resolve(p);var data=target==null?new CompoundTag():target.tag();var old=SENT.get(p.getUUID());
        if(force||old==null||!old.data.equals(data)||now-old.tick>=80){Net.toPlayer(p,new Payloads.Guidance(data));SENT.put(p.getUUID(),new Sent(data,now));}
    }
    @net.neoforged.bus.api.SubscribeEvent public static void logout(net.neoforged.neoforge.event.entity.player.PlayerEvent.PlayerLoggedOutEvent e){SENT.remove(e.getEntity().getUUID());}
    @net.neoforged.bus.api.SubscribeEvent public static void stop(net.neoforged.neoforge.event.server.ServerStoppedEvent e){SENT.clear();}
    private static String dim(ServerPlayer p){return p.level().dimension().identifier().toString();}
    public static Target resolve(ServerPlayer p){
        if(!p.isAlive()||p.isSpectator()||CinematicManager.isLocked(p)||ClassTrial.active(p)||NetworkPlayers.inTransit(p))return null;
        var hub=HubData.get(p.level().getServer());
        if(hub.exists()&&p.level().dimension().equals(hub.dimension())){
            int next=nextGuide(ClassTrial.data(p).tutorialMask);
            if(next>=0){var at=hub.originAt(p.getX()).offset(HubGuides.SPOTS[next][0],HubGuides.SPOTS[next][1],HubGuides.SPOTS[next][2]);var npc=p.level().getEntity(HubGuides.id(hub.indexAt(p.getX()),next));return new Target("tutorial","Tutoriel · "+(next+1)+" / 5",HubGuides.NAMES[next],dim(p),npc==null?Vec3.atCenterOf(at):npc.position());}
        }
        var d=RpgPlayers.get(p);if(d.questGuidanceMuted&&d.trackedQuest.isEmpty())return null;String id=d.trackedQuest;
        if(!d.activeQuests.containsKey(id))id=d.activeQuests.keySet().stream().filter(x->QuestManager.def(x)!=null).sorted(Comparator.<String>comparingInt(x->QuestManager.completable(p,d,x)?0:1).thenComparing(x->x)).findFirst().orElse("");
        var q=QuestManager.def(id);if(q==null||!d.activeQuests.containsKey(id))return null;
        if(QuestManager.completable(p,d,id))return giver(p,q,id);
        for(int i=0;i<q.objectives.size();i++)if(QuestManager.progress(p,d,id,i)<q.objectives.get(i).count)return objective(p,q,q.objectives.get(i));
        return giver(p,q,id);
    }
    public static int nextGuide(int mask){for(int i=0;i<5;i++)if((mask&(1<<i))==0)return i;return -1;}
    private static Target giver(ServerPlayer p,QuestDef q,String quest){
        if(q.giver.equals(MascotGuide.GROUP))return new Target("quest",q.name,"Retourne voir Flammèche",dim(p),null,NetworkConfig.current.role.name());
        var binding=RpgPlayers.get(p).questGivers.get(quest);
        if(binding!=null&&(q.npc==null||q.npc.isEmpty()||q.npc.equals(binding.getStringOr("id","")))){var current=com.mmorpg.world.NpcDirectory.get(p.level().getServer()).entry(binding.getStringOr("id",""));var actor=current==null?binding:current;return route(p,new Target("quest",q.name,"Rendre : "+actor.getStringOr("name","Maître des Quêtes"),actor.getStringOr("dimension",""),Vec3.atCenterOf(BlockPos.of(actor.getLongOr("pos",0))),actor.getStringOr("backend",NetworkConfig.current.role.name())));}

        var candidates=new ArrayList<CompoundTag>();for(var e:com.mmorpg.world.NpcDirectory.get(p.level().getServer()).snapshot()){
            if(!(e instanceof CompoundTag t)||t.getIntOr("role",-1)!=com.mmorpg.entity.NpcEntity.Role.QUETES.ordinal())continue;
            if(q.npc!=null&&!q.npc.isEmpty()&&!q.npc.equals(t.getStringOr("id","")))continue;if(!q.giver.isEmpty()&&!q.giver.equalsIgnoreCase(t.getStringOr("group","")))continue;
            if(t.getBooleanOr("tutorialGuide",false))continue;
            candidates.add(t);
        }
        candidates.sort(Comparator.comparingDouble(t->t.getStringOr("dimension","").equals(dim(p))?p.position().distanceToSqr(Vec3.atCenterOf(BlockPos.of(t.getLongOr("pos",0)))):Double.MAX_VALUE));
        if(!candidates.isEmpty()){var npc=candidates.getFirst();return route(p,new Target("quest",q.name,"Rendre : "+npc.getStringOr("name","Maître des Quêtes"),npc.getStringOr("dimension",""),Vec3.atCenterOf(BlockPos.of(npc.getLongOr("pos",0)))));}
        var back=returnPortal(p,q.name);return back!=null?back:new Target("quest",q.name,"Rendre la quête à son donneur",dim(p),null);
    }
    private static Target objective(ServerPlayer p,QuestDef q,QuestDef.Objective o){
        if(o.type.equals("talk")) {
            var n=com.mmorpg.world.NpcDirectory.get(p.level().getServer()).entry(o.target);
            if(n==null)return new Target("quest",q.name,"PNJ à rencontrer indisponible",dim(p),null);
            return route(p,new Target("quest",q.name,"Parler à "+n.getStringOr("name","ce PNJ"),n.getStringOr("dimension",""),Vec3.atCenterOf(BlockPos.of(n.getLongOr("pos",0))),n.getStringOr("backend",NetworkConfig.current.role.name())));
        }
        if(o.navigation!=null){var n=o.navigation;return route(p,new Target("quest",q.name,"Rejoindre l’objectif",n.dimension,new Vec3(n.x,n.y,n.z),n.backend.isEmpty()?NetworkConfig.current.role.name():n.backend));}
        if(o.type.equals("action")){var a=actionTarget(p,q,o);if(a!=null)return a;}
        if(o.type.equals("collect")){
            var item=com.mmorpg.crafting.ForgeRecipes.resolveItem(o.target);
            var dropped=scan(p,"item:"+o.target,()->p.level().getEntitiesOfClass(net.minecraft.world.entity.item.ItemEntity.class,p.getBoundingBox().inflate(64),e->e.isAlive()&&e.getItem().is(item)&&(e.getOwner()==null||e.getOwner()==p)&&e.entityTags().stream().noneMatch(tag->tag.startsWith("aeloria_loot:")&&!tag.equals(PetLoot.tag(p)))).stream().min(Comparator.comparingDouble(p::distanceToSqr)));
            if(dropped.isPresent())return new Target("quest",q.name,"Ramasser les objets",dim(p),dropped.get().position());
        }
        Set<String> wanted=new HashSet<>();if(o.type.equals("kill"))wanted.add(o.target.replace("mmorpg:",""));
        else if(o.type.equals("collect"))ConfigManager.mobs().forEach((key,cfg)->{if(cfg.drops.stream().anyMatch(drop->drop.chance>0&&!VanillaMobDrops.vanilla(drop.item)&&sameItem(drop.item,o.target)))wanted.add(key);});
        if(!wanted.isEmpty()){
            var mob=scan(p,"mob:"+new TreeSet<>(wanted),()->p.level().getEntitiesOfClass(net.minecraft.world.entity.Mob.class,p.getBoundingBox().inflate(80,40,80),m->m.isAlive()&&!(m instanceof com.mmorpg.entity.NpcEntity)&&!(m instanceof com.mmorpg.entity.hub.ClassMasterEntity)&&!(m instanceof com.mmorpg.entity.dummy.TrainingDummyEntity)&&matches(m,wanted)).stream().min(Comparator.comparingDouble(p::distanceToSqr)));
            if(mob.isPresent())return new Target("quest",q.name,o.type.equals("collect")?"Récupérer le butin":"Vaincre la cible",dim(p),mob.get().position());
            var region=region(p,q,wanted);if(region!=null)return region;
        }
        return new Target("quest",q.name,o.type.equals("level")?"Progresser jusqu’au niveau "+o.count:o.type.equals("collect")?"Explorer pour trouver les matériaux":"Explorer pour trouver les cibles",dim(p),null);
    }
    /** Objectifs « ouvrir un ecran » du tutoriel : montre la station du spawn (forge, banque...) ou le PNJ correspondant, au lieu de « Explorer pour trouver les cibles ». */
    private static Target actionTarget(ServerPlayer p,QuestDef q,QuestDef.Objective o){
        String key=o.target==null?"":o.target.split("\\|")[0];
        String block=switch(key){case "screen:ForgeScreen"->"forge_arcanique";case "screen:CompressorScreen"->"presse_compression";case "screen:BankScreen"->"banque_aeloria";case "screen:AuctionScreen"->"hdv_aeloria";case "screen:TeleporterScreen"->"teleporteur";case "screen:WeeklyQuestScreen"->"quetes_hebdo";default->null;};
        var server=p.level().getServer();
        if(block!=null){
            var origin=SpawnData.get(server).origin();if(origin==null)return null;
            String dim=SpawnBuilder.DIM.identifier().toString();String label=switch(block){case "forge_arcanique"->"Aller à la Forge Arcanique";case "presse_compression"->"Aller à la presse de compression";case "banque_aeloria"->"Aller à la banque";case "hdv_aeloria"->"Aller à l’hôtel des ventes";case "teleporteur"->"Aller au téléporteur";default->"Aller à la pancarte hebdomadaire";};
            Vec3 best=null;
            for(var s:ConfigManager.spawn().stations){if(!s.block.equals(block))continue;var at=origin.offset(HubMarket.CX+s.x,0,s.z);var v=Vec3.atCenterOf(at);if(best==null||(dim.equals(dim(p))&&p.position().distanceToSqr(v)<p.position().distanceToSqr(best)))best=v;}
            if(best==null)return null;
            return route(p,new Target("quest",q.name,label,dim,best,dim.equals(dim(p))?NetworkConfig.current.role.name():"MAIN"));
        }
        if(key.equals("job:fermier")){var origin=SpawnData.get(server).origin();if(origin==null)return null;String dim=SpawnBuilder.DIM.identifier().toString();
            return route(p,new Target("quest",q.name,"Aller à la ferme du spawn",dim,Vec3.atCenterOf(origin.offset(HubMarket.CX-29,0,17)),dim.equals(dim(p))?NetworkConfig.current.role.name():"MAIN"));}
        if(key.equals("stat:fish_caught"))return new Target("quest",q.name,"Trouve un lac ou une rivière",dim(p),null);
        var role=switch(key){case "screen:ShopScreen"->com.mmorpg.entity.NpcEntity.Role.MARCHAND;case "screen:DungeonMasterScreen"->com.mmorpg.entity.NpcEntity.Role.DONJON;case "screen:ArenaScreen"->com.mmorpg.entity.NpcEntity.Role.PVP;case "screen:PremiumStoreScreen"->com.mmorpg.entity.NpcEntity.Role.BOUTIQUE;case "job:mineur"->com.mmorpg.entity.NpcEntity.Role.MINES;default->null;};
        if(role==null)return null;
        CompoundTag best=null;double bd=Double.MAX_VALUE;
        for(var e:com.mmorpg.world.NpcDirectory.get(server).snapshot()){
            if(!(e instanceof CompoundTag t)||t.getIntOr("role",-1)!=role.ordinal()||t.getBooleanOr("tutorialGuide",false)||!t.getStringOr("dimension","").equals(dim(p)))continue;
            double d=p.position().distanceToSqr(Vec3.atCenterOf(BlockPos.of(t.getLongOr("pos",0))));if(d<bd){bd=d;best=t;}
        }
        if(best==null)return null;
        return new Target("quest",q.name,"Aller voir : "+best.getStringOr("name",role.label),dim(p),Vec3.atCenterOf(BlockPos.of(best.getLongOr("pos",0))));
    }
    private static boolean sameItem(String a,String b){return a.replace("mmorpg:","").equals(b.replace("mmorpg:",""));}
    private static boolean matches(net.minecraft.world.entity.Mob m,Set<String> wanted){
        var md=m.getExistingDataOrNull(com.mmorpg.registry.ModAttachments.MOB);String key=m instanceof com.mmorpg.entity.RpgMob r?r.mobKey():net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE.getKey(m.getType()).toString();
        return wanted.contains(key)||wanted.contains("*")&&(md!=null&&md.initialized()||m instanceof net.minecraft.world.entity.monster.Monster)||wanted.contains("boss")&&md!=null&&md.boss;
    }
    private static Target region(ServerPlayer p,QuestDef q,Set<String> wanted){
        for(var z:com.mmorpg.zone.HuntZones.forMobs(wanted)){
            var c=z.center();boolean inside=z.contains(p.level(),p.getX(),p.getY(),p.getZ());
            if(z.dimension.equals(dim(p)))return new Target("quest",q.name,(inside?"Chercher les cibles dans ":"Zone de chasse · ")+z.title(),dim(p),new Vec3(c.x,inside?p.getY():c.y,c.z));
        }
        for(var type:com.mmorpg.world.DungeonBuilder.DungeonType.values()){
            var key=com.mmorpg.registry.ModItems.get(type.bossKey);String boss=key instanceof com.mmorpg.item.SummonKeyItem k?k.bossKey():"";
            boolean bossObjective=wanted.contains("boss")||wanted.contains(boss);boolean mobs=type.mobs.get().stream().anyMatch(t->wanted.contains(net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE.getKey(t).toString().replace("mmorpg:","")));
            if(!bossObjective&&!mobs)continue;
            var slot=com.mmorpg.dungeon.InstanceManager.slotAt(p.level().getServer(),p.level(),p.getX(),p.getZ());
            if(slot!=null&&com.mmorpg.dungeon.InstanceManager.typeOf(slot.pool)==type)return new Target("quest",q.name,bossObjective?"Rejoindre l’antre du boss":"Avancer dans le donjon",dim(p),new Vec3(slot.x+.5,slot.y+1,slot.z+(bossObjective?com.mmorpg.dungeon.Layout.ARENA.z():com.mmorpg.dungeon.Layout.R1.z())));
            var portal=com.mmorpg.world.AdventurePortalData.get(p.level().getServer()).all().stream().filter(a->a.dimension().equals(p.level().dimension())&&a.kind().equals("donjon")&&a.dungeon().equals(type.id)&&RpgPlayers.get(p).level>=com.mmorpg.dungeon.DungeonMaster.requiredLevel(type,a.difficulty())).min(Comparator.comparingDouble(a->p.position().distanceToSqr(Vec3.atCenterOf(a.pos()))));
            if(portal.isPresent())return new Target("quest",q.name,"Portail · "+type.label,dim(p),Vec3.atCenterOf(portal.get().pos()));
        }
        return null;
    }
    private static com.mmorpg.world.AdventurePortalData.Portal portal(ServerPlayer p,String kind,int region){return com.mmorpg.world.AdventurePortalData.get(p.level().getServer()).all().stream().filter(a->a.dimension().equals(p.level().dimension())&&a.kind().equals(kind)).min(Comparator.comparingDouble(a->p.position().distanceToSqr(Vec3.atCenterOf(a.pos())))).orElse(null);}
    private static Target route(ServerPlayer p,Target target){
        if(target.dimension.equals(dim(p))&&target.backend.equals(NetworkConfig.current.role.name()))return target;
        String kind=target.backend.equals("HUB")?"hub":target.backend.equals("MAIN")?"spawn":"";
        if(!kind.isEmpty()&&target.pos!=null){var portal=portal(p,kind,-1);if(portal!=null)return new Target(target.kind,target.title,"Portail vers l’objectif",dim(p),Vec3.atCenterOf(portal.pos()));}
        var back=returnPortal(p,target.title);return back!=null?back:new Target(target.kind,target.title,"Autre monde · "+target.label,target.dimension,null);
    }
    private static Target returnPortal(ServerPlayer p,String title){
        var hub=HubData.get(p.level().getServer());if(hub.exists()&&p.level().dimension().equals(hub.dimension()))return new Target("quest",title,"Portail du spawn",dim(p),Vec3.atCenterOf(hub.originAt(p.getX()).offset(HubPortals.HUB_GATE_X,0,0)));
        var passer=scan(p,"passer",()->p.level().getEntitiesOfClass(com.mmorpg.entity.NpcEntity.class,p.getBoundingBox().inflate(160),n->n.role()==com.mmorpg.entity.NpcEntity.Role.SORTIE).stream().min(Comparator.comparingDouble(p::distanceToSqr)));if(passer.isPresent())return new Target("quest",title,"Passeur · Retour au spawn",dim(p),passer.get().position());
        if(NetworkConfig.current.role==NetworkConfig.Role.MAIN)return null;
        var placed=com.mmorpg.world.AdventurePortalData.get(p.level().getServer()).all().stream().filter(a->a.dimension().equals(p.level().dimension())&&a.kind().equals("spawn")).findFirst();return placed.map(a->new Target("quest",title,"Portail du spawn",dim(p),Vec3.atCenterOf(a.pos()))).orElse(null);
    }
}
