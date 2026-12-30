package com.mmorpg.dungeon;
import net.minecraft.server.level.*;
import java.util.*;

/** Bounded visual fixtures in the private development save. Never enabled in production. */
@net.neoforged.fml.common.EventBusSubscriber(modid=com.mmorpg.MMORPG.MODID)
public final class DevExpansionVisual {
 private static final List<Runnable> STAGES=new ArrayList<>();
 public static void install(ServerPlayer p){
  if(!Boolean.getBoolean("mmorpg.expansionVisual"))throw new IllegalStateException("Private preview only");
  var server=p.level().getServer();
  var guild=new com.mmorpg.guild.GuildStore.Guild();guild.hallIndex=60;guild.hallLevel=3;guild.banner="VIOLET";guild.bannerPattern="ARBRE";guild.bosses=31;var hall=com.mmorpg.guild.GuildHall.build(guild);var hallLevel=server.getLevel(com.mmorpg.guild.GuildHall.DIM);
  STAGES.add(()->{hall.tick(hallLevel);if(hall.done()){com.mmorpg.guild.GuildHall.labels(hallLevel,guild);STAGES.removeFirst();}});
  p.getAbilities().flying=true;p.onUpdateAbilities();
 }
 @net.neoforged.bus.api.SubscribeEvent public static void tick(net.neoforged.neoforge.event.tick.ServerTickEvent.Post e){if(Boolean.getBoolean("mmorpg.expansionVisual")&&!STAGES.isEmpty())STAGES.getFirst().run();}
 @net.neoforged.bus.api.SubscribeEvent public static void stop(net.neoforged.neoforge.event.server.ServerStoppedEvent e){STAGES.clear();}
}
