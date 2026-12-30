package com.mmorpg.dungeon;

import com.mmorpg.network.SharedLedger;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.*;
import net.minecraft.core.BlockPos;
import java.util.*;

/** The advertised expedition is shared across backends and survives reconnects. */
public final class DungeonVariants {
    public static final class Plans {public Map<String,Long> seeds=new HashMap<>();}
    public static long preview(MinecraftServer server,String pool,String owner){
        return SharedLedger.access(server,"expedition-plans",Plans.class,Plans::new,s->s.seeds.computeIfAbsent(pool+"/"+owner,k->new Random().nextLong(1,Long.MAX_VALUE)));
    }
    public static Map<String,Long> choices(MinecraftServer server,String owner){
        return SharedLedger.access(server,"expedition-plans",Plans.class,Plans::new,s->{var out=new LinkedHashMap<String,Long>();for(var type:com.mmorpg.world.DungeonBuilder.DungeonType.values())for(int difficulty=0;difficulty<3;difficulty++){String pool=InstanceManager.pool(type,difficulty);out.put(pool,s.seeds.computeIfAbsent(pool+"/"+owner,k->new Random().nextLong(1,Long.MAX_VALUE)));}return out;});
    }
    public static void finish(MinecraftServer server,String pool,String owner){if(!owner.isEmpty())SharedLedger.access(server,"expedition-plans",Plans.class,Plans::new,s->s.seeds.remove(pool+"/"+owner));}
    public static boolean active(ServerLevel level){return level.dimension().equals(InstanceManager.DIM);}
    public static int modifier(long seed){return (int)Math.floorMod(seed/3,3);}
    public static String description(long seed){return new String[]{"Renforts : +20 % de vie","Brume : ralentissements brefs","Surcharge : éclairs annoncés"}[modifier(seed)]+" · Runes cachées";}
    public static long seedAt(ServerLevel level,BlockPos origin){var s=InstanceManager.slotAt(level.getServer(),level,origin.getX(),origin.getZ());return s==null?Math.max(1,Math.abs(origin.asLong())):s.variantSeed;}
    public static void scaleMob(net.minecraft.world.entity.Mob mob,ServerLevel level){
        var slot=InstanceManager.slotAt(level.getServer(),level,mob.getX(),mob.getZ());if(slot==null||modifier(slot.variantSeed)!=0)return;
        var d=mob.getExistingDataOrNull(com.mmorpg.registry.ModAttachments.MOB);if(d!=null&&d.initialized()&&!mob.getPersistentData().getBooleanOr("variant_scaled",false)){
            d.maxHp*=1.2f;d.hp=d.maxHp;mob.setData(com.mmorpg.registry.ModAttachments.MOB,d);mob.getPersistentData().putBoolean("variant_scaled",true);
        }
    }
}
