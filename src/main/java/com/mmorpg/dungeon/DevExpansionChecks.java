package com.mmorpg.dungeon;
import com.mmorpg.registry.*;
import com.mmorpg.store.*;
import com.mmorpg.server.*;
import com.mmorpg.network.*;
import net.minecraft.server.level.*;
import net.minecraft.core.*;
import net.minecraft.world.item.*;
import net.minecraft.world.level.block.*;
import net.minecraft.world.entity.EntitySpawnReason;
import java.util.*;

/** Real server regression suite. Runs only inside the isolated network-check world. */
public final class DevExpansionChecks {
 private static void check(boolean value,String message){if(!value)throw new AssertionError("expansion: "+message);}
 private static void rejects(Runnable action,String message){try{action.run();throw new AssertionError(message);}catch(IllegalArgumentException expected){}}
 public static void run(ServerPlayer source)throws Exception{
  if(!Boolean.getBoolean("mmorpg.checkNetwork"))throw new IllegalStateException("Development checks only");
  var server=source.level().getServer();var original=NetworkConfig.current;NetworkConfig.current=new NetworkConfig();
  var p=net.neoforged.neoforge.common.util.FakePlayerFactory.get(source.level(),new com.mojang.authlib.GameProfile(UUID.randomUUID(),"ExpansionChecks"));var d=RpgPlayers.get(p);d.playerClass=com.mmorpg.rpg.PlayerClass.GUERRIER;RpgPlayers.recompute(p);
  try{
   var cfg=StoreConfig.load(server);StoreConfig.validate(cfg);check(cfg.ranks.size()==5&&cfg.ranks.getFirst().id.equals("aelorien"),"five public grades with free Aelorien");
   check(cfg.products.stream().noneMatch(x->x.id.contains("fondateur")||x.id.contains("responsable")||x.id.contains("administrateur")||x.id.contains("moderateur")||x.id.contains("builder")),"staff cannot be purchased");
   check(!cfg.paymentBridgeEnabled&&cfg.websiteUrl.isEmpty(),"money payments disabled before site launch");
   var id=p.getUUID();String external="test:"+UUID.randomUUID();StoreLedger.credit(server,id,10000,external);StoreLedger.credit(server,id,10000,external);
   check(StoreLedger.access(server,s->StoreLedger.account(s,id).credits)==10000,"external payment idempotent");rejects(()->StoreLedger.credit(server,id,10001,external),"conflicting payment must fail");
   rejects(()->StoreLedger.credit(server,id,-10,"negative"),"negative credit must fail");
   var buy=UUID.randomUUID();StoreLedger.buy(server,id,"lucky_celeste",buy);StoreLedger.buy(server,id,"lucky_celeste",buy);
   check(StoreLedger.access(server,s->StoreLedger.account(s,id).credits)==9900&&StoreLedger.access(server,s->StoreLedger.account(s,id).pending.size())==1,"purchase retry cannot debit or deliver twice");
   for(int i=0;i<36;i++)p.getInventory().setItem(i,new ItemStack(Items.STONE,64));PremiumStore.deliver(p);
   check(StoreLedger.access(server,s->StoreLedger.account(s,id).pending.size())==1,"paid delivery retained for full inventory");
   p.getInventory().setItem(0,ItemStack.EMPTY);PremiumStore.deliver(p);check(p.getInventory().countItem(ModItems.LUCKY_BLOCKS.getFirst().get())==1,"paid item delivered into free slot");PremiumStore.deliver(p);check(p.getInventory().countItem(ModItems.LUCKY_BLOCKS.getFirst().get())==1,"delivery retry cannot duplicate");
   StoreLedger.buy(server,id,"grade_eclaireur",UUID.randomUUID());StoreLedger.buy(server,id,"grade_gardien",UUID.randomUUID());
   check(StoreLedger.access(server,s->StoreLedger.account(s,id).credits)==8700,"grade upgrades charge price difference");
   rejects(()->StoreLedger.buy(server,id,"grade_eclaireur",UUID.randomUUID()),"owned/lower grade refused");
   rejects(()->StoreLedger.buy(server,id,"lucky_neant",UUID.randomUUID(),1),"stale or forged display price refused");
   PremiumStore.refresh(p);check(d.rankTier==2&&d.auctionSlots==20&&d.rankLabel.equals("Gardien")&&d.cosmetics.contains("halo_dore"),"rank prefix, auction benefit and cosmetic apply");
   var saved=d.save();var copy=new com.mmorpg.rpg.PlayerData();copy.load(saved);check(copy.rankLabel.equals(d.rankLabel)&&copy.guildReceipts.equals(d.guildReceipts),"grade and delivery receipts survive profile roundtrip");
   String secret="aeloria-test-secret-000000000000000000000";byte[] body="{payment:one}".getBytes(java.nio.charset.StandardCharsets.UTF_8);var mac=javax.crypto.Mac.getInstance("HmacSHA256");mac.init(new javax.crypto.spec.SecretKeySpec(secret.getBytes(java.nio.charset.StandardCharsets.UTF_8),"HmacSHA256"));String signature=HexFormat.of().formatHex(mac.doFinal(body));
   check(CreditBridge.validSignature(body,signature,secret)&&!CreditBridge.validSignature("changed".getBytes(),signature,secret)&&!CreditBridge.validSignature(body,signature,"short"),"signed bridge authenticates exact bytes and rejects tampering");
   for(var tier:com.mmorpg.block.LuckyTier.values())check(!com.mmorpg.config.ConfigManager.loot().table(tier.id).isEmpty(),"configured lucky table "+tier.id);
   p.getInventory().clearContent();p.getInventory().setItem(0,new ItemStack(ModItems.LUCKY_BLOCK.get(),3));LuckyMigration.inventory(p.getInventory());check(p.getInventory().countItem(ModItems.LUCKY_BLOCKS.getFirst().get())==3&&p.getInventory().countItem(ModItems.LUCKY_BLOCK.get())==0,"legacy lucky blocks migrate without loss");
   var origin=p.blockPosition().offset(2,0,0);p.setPos(origin.getX(),origin.getY(),origin.getZ());
   for(var tier:com.mmorpg.block.LuckyTier.values()){p.level().setBlock(origin,ModBlocks.LUCKY_BLOCKS.get(tier.ordinal()).get().defaultBlockState(),2);check(LuckyBlockManager.roll(p,origin),"tier opens "+tier.id);check(!LuckyBlockManager.roll(p,origin),"tier cannot roll twice "+tier.id);}
   check(cfg.products.stream().anyMatch(x->x.id.equals("argile_alchimie")&&x.category.equals("Alchimie")),"alchemy clay sold in store");
   {var copyCfg=new com.google.gson.Gson().fromJson(new com.google.gson.Gson().toJson(cfg),StoreConfig.Config.class);copyCfg.products.removeIf(x->x.category.equals("Alchimie"));var old=StoreConfig.class.getDeclaredMethod("ensureAlchemy",StoreConfig.Config.class);old.setAccessible(true);old.invoke(null,copyCfg);check(copyCfg.products.stream().filter(x->x.category.equals("Alchimie")).count()==2,"old catalogues receive clay products");}
   for(var row:com.mmorpg.alchemy.Alchemy.GRID){check(row.length==8,"alchemy rows have 8 cells");for(var c:row)check(com.mmorpg.crafting.ForgeRecipes.resolveItem(c.item())!=Items.AIR&&c.count()>0,"alchemy reward exists "+c.item());}
   {var a=new net.minecraft.nbt.CompoundTag();p.getInventory().clearContent();a.putString("action","start");com.mmorpg.alchemy.Alchemy.action(p,a);check(!com.mmorpg.alchemy.Alchemy.state(p,"").getBooleanOr("active",true),"alchemy refuses without clay");
    var clay=com.mmorpg.crafting.ForgeRecipes.resolveItem(com.mmorpg.alchemy.Alchemy.CLAY);int wins=0,fails=0,top=0;
    for(int t=0;t<60;t++){p.getInventory().clearContent();p.getInventory().setItem(0,new ItemStack(clay,1));a.putString("action","start");com.mmorpg.alchemy.Alchemy.action(p,a);var st=com.mmorpg.alchemy.Alchemy.state(p,"");check(st.getBooleanOr("active",false)&&st.getIntOr("row",-1)==0&&p.getInventory().countItem(clay)==0,"clay consumed, run starts");
     a.putString("action","start");com.mmorpg.alchemy.Alchemy.action(p,a);
     int goal=t%5+1;while(true){st=com.mmorpg.alchemy.Alchemy.state(p,"");if(!st.getBooleanOr("active",false))break;a.putString("action",st.getIntOr("row",0)>=goal?"cash":"step");com.mmorpg.alchemy.Alchemy.action(p,a);}
     st=com.mmorpg.alchemy.Alchemy.state(p,"");int rr=st.getIntOr("rewardRow",-1),rc=st.getIntOr("rewardCol",-1),reached=st.getIntOr("row",0);boolean failed=st.getBooleanOr("failed",false);
     check(st.getBooleanOr("over",false)&&rr>=0&&rr<5&&rc>=0&&rc<8,"alchemy run settles");check(failed?rr==Math.max(1,reached-1)-1:rr==reached-1,"reward row follows reached essay");
     var cell=com.mmorpg.alchemy.Alchemy.GRID[rr][rc];check(p.getInventory().countItem(com.mmorpg.crafting.ForgeRecipes.resolveItem(cell.item()))==cell.count(),"alchemy reward delivered once");
     if(failed)fails++;else wins++;top=Math.max(top,reached);}
    check(wins>0&&fails>0&&top>=4,"alchemy has wins, failures and high rows");p.getInventory().clearContent();}
   com.mmorpg.MMORPG.LOGGER.info("[CODEX CHECKS] ALCHEMY PASS: clay store item, grid, attempts, failure fallback, rewards");
   com.mmorpg.MMORPG.LOGGER.info("[CODEX CHECKS] CREDIT_STORE PASS: signed bridge, idempotent payment/debit/delivery, full inventory, grade upgrades, staff isolation, persistence and five lucky tiers");
   // Same advertised seed for a party, a fresh seed after release, and no global reroll of a resumed expedition.
   String pool=InstanceManager.pool(com.mmorpg.world.DungeonBuilder.DungeonType.CRYPTE_GOBELINE,0),owner=UUID.randomUUID().toString();long first=DungeonVariants.preview(server,pool,owner);
   check(first==DungeonVariants.preview(server,pool,owner),"preview stable across requests");DungeonVariants.finish(server,pool,owner);check(first!=DungeonVariants.preview(server,pool,owner),"new expedition rerolls");
   var level=server.getLevel(InstanceManager.DIM);var slot=new InstanceData.Slot(pool,9999,20000,101,InstanceManager.Z_BASE,owner,server.getTickCount(),true);slot.variantSeed=first;InstanceData.get(server).slots.add(slot);var o=new BlockPos(slot.x,slot.y,slot.z);
   try{
    for(int x=-35;x<=35;x++)for(int z=-30;z<=230;z++)level.setBlock(o.offset(x,-1,z),Blocks.STONE.defaultBlockState(),2);
    var plan=Blueprint.of(InstanceManager.typeOf(pool)).meta;
    var player=net.neoforged.neoforge.common.util.FakePlayerFactory.get(level,new com.mojang.authlib.GameProfile(UUID.randomUUID(),"RuneChecks"));RpgPlayers.get(player).playerClass=com.mmorpg.rpg.PlayerClass.MAGE;
    for(var r:plan.runes){var at=Blueprint.at(o,r);player.setPos(at.getX()+.5,at.getY(),at.getZ()+.5);var hit=new net.minecraft.world.phys.BlockHitResult(net.minecraft.world.phys.Vec3.atCenterOf(at),Direction.UP,at,false);DungeonSecrets.interact(new net.neoforged.neoforge.event.entity.player.PlayerInteractEvent.RightClickBlock(player,net.minecraft.world.InteractionHand.MAIN_HAND,at,hit));}
    check(plan.runes.length==3&&RpgPlayers.get(player).cosmetics.contains("aura_arcane")&&!RpgPlayers.get(player).cosmetics.contains("trainee_etoiles"),"real rune clicks unlock the cosmetic of the difficulty");
    {player.setPos(o.getX(),o.getY(),o.getZ()+20);DungeonRun.enter(player,slot);var run=DungeonRun.find(server,slot);check(run!=null&&!run.done,"run starts on entry");
     check(DungeonRun.roomAt(slot,net.minecraft.world.phys.Vec3.atCenterOf(Blueprint.at(o,plan.spawn)))==0&&plan.rooms.get(DungeonRun.roomAt(slot,net.minecraft.world.phys.Vec3.atCenterOf(Blueprint.at(o,plan.altar)))).k.equals("boss"),"map room lookup");
     DungeonRun.victory(level,Blueprint.at(o,plan.altar));var board=DungeonRun.ranking(server,slot.pool);check(!board.isEmpty()&&run.done&&run.hasBonus&&level.getBlockState(BlockPos.of(run.bonusPos)).is(ModBlocks.DUNGEON_CHEST.get()),"victory records speed time and spawns no-death bonus chest");
     DungeonRun.cleanup(server,slot);check(DungeonRun.find(server,slot)==null,"run cleared on reset");
    }
    var barrier=o.offset(2,0,150);level.setBlock(barrier,Blocks.AIR.defaultBlockState(),2);com.mmorpg.entity.WorldBarricades.place(level,java.util.List.of(barrier));check(level.getBlockState(barrier).is(Blocks.OAK_FENCE),"engineer obstacle exists physically");
    com.mmorpg.network.SharedLedger.access(server,"mob-barricades",com.mmorpg.entity.WorldBarricades.State.class,com.mmorpg.entity.WorldBarricades.State::new,state->{state.cells.forEach(c->c.expires=0);return null;});
    var cleanup=com.mmorpg.entity.WorldBarricades.class.getDeclaredMethod("clean",net.minecraft.server.MinecraftServer.class,boolean.class);cleanup.setAccessible(true);cleanup.invoke(null,server,false);check(level.isEmptyBlock(barrier),"barricades expire and restore walkable space");
    // dungeon session loot: a reconnection on the spot or a backpack must not shelter it, items owned before entering stay
    var looter=net.neoforged.neoforge.common.util.FakePlayerFactory.get(level,new com.mojang.authlib.GameProfile(UUID.randomUUID(),"SessionChecks"));looter.setPos(o.getX()+.5,o.getY(),o.getZ()+130);looter.getInventory().clearContent();
    var bag=Backpacks.inventory(looter);bag.setItem(2,new ItemStack(Items.GOLD_INGOT,2));looter.tickCount=7;SessionLoot.onTick(new net.neoforged.neoforge.event.tick.PlayerTickEvent.Post(looter));
    looter.getInventory().add(new ItemStack(Items.DIAMOND,5));bag.setItem(3,new ItemStack(Items.EMERALD,3));bag.setChanged();SessionLoot.logout(looter);looter.tickCount=27;SessionLoot.onTick(new net.neoforged.neoforge.event.tick.PlayerTickEvent.Post(looter));
    String lostLoot=SessionLoot.onDeath(looter);level.getEntitiesOfClass(net.minecraft.world.entity.item.ItemEntity.class,looter.getBoundingBox().inflate(3)).forEach(net.minecraft.world.entity.Entity::discard);
    check(lostLoot.contains("minecraft:diamond*5")&&lostLoot.contains("minecraft:emerald*3")&&looter.getInventory().countItem(Items.DIAMOND)==0&&Backpacks.inventory(looter).countItem(Items.EMERALD)==0,"session loot survives neither relog nor backpack: "+lostLoot);
    check(Backpacks.inventory(looter).countItem(Items.GOLD_INGOT)==2&&!RpgPlayers.get(looter).backpacks.toString().contains("emerald"),"items carried in before entry are kept and the backpack is saved");
    var center=Blueprint.at(o,plan.arena);for(int x=-14;x<=14;x++)for(int z=-14;z<=14;z++)for(int y=0;y>=-4;y--)level.setBlock(center.offset(x,y,z),Blocks.DEEPSLATE_TILES.defaultBlockState(),2);
    Class<?> pending=Arrays.stream(BossTerrain.class.getDeclaredClasses()).filter(c->c.getSimpleName().equals("Pending")).findFirst().orElseThrow();var constructor=pending.getDeclaredConstructors()[0];constructor.setAccessible(true);var change=BossTerrain.class.getDeclaredMethod("change",pending,UUID.class);change.setAccessible(true);UUID battle=UUID.randomUUID();
    change.invoke(null,constructor.newInstance(level,center,0L,2,0),battle);check(level.isEmptyBlock(center.offset(8,0,4))&&!level.isEmptyBlock(center),"boss destroys bridge while preserving safe center");
    BossTerrain.restore(server,battle.toString());check(level.getBlockState(center.offset(8,0,4)).is(Blocks.DEEPSLATE_TILES),"terrain journal restores after battle");
    change.invoke(null,constructor.newInstance(level,center,0L,2,1),battle);check(level.getBlockState(center.offset(10,0,5)).is(Blocks.WATER)&&!level.getBlockState(center).is(Blocks.WATER),"flood leaves safe central island");BossTerrain.restore(server,battle.toString());
   }finally{InstanceData.get(server).slots.remove(slot);InstanceData.get(server).dirty();DungeonVariants.finish(server,pool,owner);}
   check(com.mmorpg.quest.SpawnDiscovery.definitions().size()==5&&com.mmorpg.quest.SpawnDiscovery.definitions().values().stream().allMatch(q->q.giver.startsWith("spawn_decouverte_")),"five spawn-specific introductory quests");
   var hall=new com.mmorpg.guild.GuildStore.Guild();hall.hallIndex=1;hall.hallLevel=3;hall.banner="EMERAUDE";hall.bosses=3;var job=com.mmorpg.guild.GuildHall.build(hall);check(job.blocks.size()>20000&&job.blocks.stream().filter(c->c.state().is(Blocks.SKELETON_SKULL)).count()==2,"upgraded hall includes exactly earned trophies");
   check(com.mmorpg.entity.MobCooperation.role("druide_test")==com.mmorpg.entity.MobCooperation.Role.HEALER&&com.mmorpg.entity.MobCooperation.role("eclaireur_test")==com.mmorpg.entity.MobCooperation.Role.SCOUT&&com.mmorpg.entity.MobCooperation.role("gobelin_test")==com.mmorpg.entity.MobCooperation.Role.ENGINEER,"monster keys map to all squad roles");
   com.mmorpg.MMORPG.LOGGER.info("[CODEX CHECKS] EXPEDITIONS PASS: stable previews/rerolls, hidden runes and cosmetic, map rooms, speed record, reversible bridge/flood, spawn quests, hall upgrades, earned trophies and session loot (relog, backpack)");
  }finally{NetworkConfig.current=original;}
 }
}
