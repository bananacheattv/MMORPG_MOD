package com.mmorpg.alchemy;
import com.mmorpg.MMORPG;
import com.mmorpg.network.*;
import com.mmorpg.server.RpgPlayers;
import net.minecraft.nbt.*;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import java.util.*;

/**
 * Grille d'alchimie : une argile (vendue uniquement en boutique) = une tentative. On monte les essais un par un ;
 * chaque essai reussi tire une case de la ligne, un echec fait retomber d'une ligne. La recompense est la case de la derniere ligne tenue.
 * L'etat de la tentative reste en memoire ; il est solde a la deconnexion.
 */
@EventBusSubscriber(modid=MMORPG.MODID)
public final class Alchemy {
    public static final String CLAY="mmorpg:argile_alchimie";
    public record Cell(String item,int count){}
    public static final int ROWS=5,COLS=8;
    /** Chances de reussite des essais 1 a 5. */
    public static final int[] CHANCE={100,80,65,50,35};
    private static Cell c(String item,int n){return new Cell("mmorpg:"+item,n);}
    public static final Cell[][] GRID={
        {c("potion_soin_mineure",3),c("potion_mana_mineure",3),c("potion_soin_mineure",5),c("potion_mana_mineure",5),c("potion_soin",1),c("potion_mana",1),c("nourriture_familier",3),c("cle_commune",1)},
        {c("potion_soin",3),c("potion_mana",3),c("potion_soin",5),c("potion_mana",5),c("parchemin_teleportation",1),c("nourriture_familier",6),c("cle_commune",1),c("cle_commune",2)},
        {c("potion_soin_majeure",2),c("potion_mana_majeure",2),c("potion_soin_majeure",4),c("potion_mana_majeure",4),c("cle_commune",3),c("cle_rare",1),c("charme_experience",1),c("parchemin_oubli",1)},
        {c("cle_rare",2),c("cle_epique",1),c("charme_chance",1),c("charme_experience",2),c("elixir_experience",1),c("coffre_cosmetique",1),c("lucky_celeste",1),c("lucky_sylvestre",1)},
        {c("cle_epique",2),c("cle_legendaire",1),c("lucky_infernal",1),c("lucky_givre",1),c("elixir_experience",2),c("coffre_cosmetique",2),c("rune_changement_classe",1),c("cle_mythique",1)}};
    /** row = lignes validees (0..5), picks[i] = case tiree a l'essai i+1, over = tentative finie (le tirage est alors donne). */
    static final class Run{int row;final int[] picks=new int[ROWS];boolean over;int rewardRow=-1,rewardCol=-1;boolean failed;}
    static final Map<UUID,Run> RUNS=new HashMap<>();

    static boolean isClay(ItemStack s){return !s.isEmpty()&&net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(s.getItem()).toString().equals(CLAY);}
    static int clayCount(ServerPlayer p){int n=0;var inv=p.getInventory();for(int i=0;i<inv.getContainerSize();i++)if(isClay(inv.getItem(i)))n+=inv.getItem(i).getCount();return n;}
    static boolean takeClay(ServerPlayer p){var inv=p.getInventory();for(int i=0;i<inv.getContainerSize();i++){var s=inv.getItem(i);if(isClay(s)){s.shrink(1);return true;}}return false;}

    public static CompoundTag state(ServerPlayer p,String message){
        var t=new CompoundTag();var run=RUNS.get(p.getUUID());t.putInt("clay",clayCount(p));t.putString("status",message);
        var grid=new ListTag();for(var row:GRID){var l=new ListTag();for(var cell:row){var e=new CompoundTag();e.putString("item",cell.item());e.putInt("count",cell.count());l.add(e);}grid.add(l);}t.put("grid",grid);
        t.putIntArray("chance",CHANCE);t.putBoolean("active",run!=null&&!run.over);
        if(run!=null){t.putInt("row",run.row);t.putIntArray("picks",Arrays.copyOf(run.picks,ROWS));t.putBoolean("over",run.over);t.putBoolean("failed",run.failed);t.putInt("rewardRow",run.rewardRow);t.putInt("rewardCol",run.rewardCol);}
        else{t.putInt("row",0);t.putIntArray("picks",new int[ROWS]);t.putInt("rewardRow",-1);t.putInt("rewardCol",-1);}
        return t;}
    public static void open(ServerPlayer p,String message){Net.toPlayer(p,new S2COpenScreen(S2COpenScreen.ALCHEMY,state(p,message)));}

    static void settle(ServerPlayer p,Run run,boolean failed){
        int from=failed&&run.row>=2?run.row-1:Math.max(1,run.row);
        int row=from-1;int col=run.picks[row];var cell=GRID[row][col];
        run.over=true;run.failed=failed;run.rewardRow=row;run.rewardCol=col;
        RpgPlayers.give(p,com.mmorpg.crafting.ForgeRecipes.resolveItem(cell.item()),cell.count());
        var item=new ItemStack(com.mmorpg.crafting.ForgeRecipes.resolveItem(cell.item()));
        p.sendSystemMessage(Component.literal("✦ Alchimie, essai "+(row+1)+" : "+cell.count()+" × ").append(item.getHoverName()).withColor(0xC8A2FF));
        p.level().playSound(null,p.blockPosition(),net.minecraft.sounds.SoundEvents.BREWING_STAND_BREW,net.minecraft.sounds.SoundSource.PLAYERS,1,1.1f);
    }
    public static void action(ServerPlayer p,CompoundTag data){
        if(NetworkPlayers.inTransit(p)||!p.isAlive()||p.isSpectator())return;
        String a=data.getStringOr("action","");var rnd=p.getRandom();var run=RUNS.get(p.getUUID());String msg="";
        switch(a){
            case "start"->{
                if(run!=null&&!run.over)msg="Une tentative est déjà en cours.";
                else if(p.getInventory().getFreeSlot()<0)msg="Libère une place dans ton inventaire.";
                else if(!takeClay(p))msg="Il te faut une argile d'alchimie (boutique).";
                else{run=new Run();RUNS.put(p.getUUID(),run);msg="Argile consommée. Tente le premier essai !";}}
            case "step"->{
                if(run==null||run.over)msg="Commence par utiliser une argile.";
                else{int next=run.row;if(rnd.nextInt(100)<CHANCE[next]){run.picks[next]=rnd.nextInt(COLS);run.row=next+1;
                        p.level().playSound(null,p.blockPosition(),net.minecraft.sounds.SoundEvents.AMETHYST_BLOCK_CHIME,net.minecraft.sounds.SoundSource.PLAYERS,1,1+next*.12f);
                        if(run.row>=ROWS){settle(p,run,false);msg="Essai 5 réussi : récompense maximale !";}else msg="Essai "+run.row+" réussi !";}
                    else{settle(p,run,true);msg="Échec à l'essai "+(next+1)+" : tu retombes d'une ligne.";}}}
            case "cash"->{if(run==null||run.over||run.row<1)msg="Rien à encaisser.";else{settle(p,run,false);msg="Récompense encaissée.";}}
            default->{}
        }
        open(p,msg);
    }
    @SubscribeEvent public static void logout(net.neoforged.neoforge.event.entity.player.PlayerEvent.PlayerLoggedOutEvent e){
        if(e.getEntity() instanceof ServerPlayer p){var run=RUNS.remove(p.getUUID());if(run!=null&&!run.over&&run.row>=1)try{settle(p,run,false);}catch(Exception ex){MMORPG.LOGGER.warn("Alchimie : {}",ex.getMessage());}}}
}
