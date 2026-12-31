package com.mmorpg.item;

import com.mmorpg.entity.NpcEntity;
import com.mmorpg.server.*;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.network.chat.Component;
import net.minecraft.world.*;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;

/** Operator tool: right click edits or moves an NPC, two left clicks delete it. */
@net.neoforged.fml.common.EventBusSubscriber(modid=com.mmorpg.MMORPG.MODID)
public final class NpcEditorItem extends Item {
    public NpcEditorItem(Properties properties){super(properties.stacksTo(1));}
    public static boolean edit(ServerPlayer p,NpcEntity npc){
        if(!QuestEditor.allowed(p)){p.sendSystemMessage(Component.literal("Outil réservé aux opérateurs."));return false;}
        if(npc.level()!=p.level()||npc.distanceToSqr(p)>64||!p.hasLineOfSight(npc))return false;
        if(p.isShiftKeyDown()){NpcPlacement.select(p,npc);return true;}
        if(npc.role()==NpcEntity.Role.MARCHAND)MerchantEditor.open(p,npc);else QuestEditor.open(p,npc.getUUID().toString());
        return true;
    }
    private record Pending(java.util.UUID npc,int tick){}
    private static final java.util.Map<java.util.UUID,Pending> PENDING=new java.util.HashMap<>();
    /** Premier clic gauche : demande confirmation ; second clic sur le meme PNJ dans les 5 s : suppression. */
    public static boolean delete(ServerPlayer p,NpcEntity npc){
        if(!QuestEditor.allowed(p)){p.sendSystemMessage(Component.literal("Outil réservé aux opérateurs."));return false;}
        if(npc.level()!=p.level()||npc.distanceToSqr(p)>64||!p.hasLineOfSight(npc))return false;
        if(npc.role()==NpcEntity.Role.SORTIE){p.sendSystemMessage(Component.literal("La sortie d'un donjon ne se supprime pas."));return false;}
        int now=p.level().getServer().getTickCount();var last=PENDING.get(p.getUUID());
        if(last==null||!last.npc().equals(npc.getUUID())||now-last.tick()>100){
            PENDING.put(p.getUUID(),new Pending(npc.getUUID(),now));
            p.sendSystemMessage(Component.literal("Clic gauche encore une fois pour supprimer "+npc.displayName()+".").withColor(0xFF8060));return false;
        }
        PENDING.remove(p.getUUID());NpcPurge.delete(p.level().getServer(),npc);
        p.sendSystemMessage(Component.literal("PNJ supprimé : "+npc.displayName()));return true;
    }
    @net.neoforged.bus.api.SubscribeEvent(priority=net.neoforged.bus.api.EventPriority.HIGHEST)
    public static void onHitNpc(net.neoforged.neoforge.event.entity.player.AttackEntityEvent event){
        if(!(event.getTarget() instanceof NpcEntity npc)||!(event.getEntity().getMainHandItem().getItem() instanceof NpcEditorItem))return;
        event.setCanceled(true);
        if(event.getEntity() instanceof ServerPlayer p)delete(p,npc);
    }
    @Override public void appendHoverText(net.minecraft.world.item.ItemStack stack,TooltipContext context,net.minecraft.world.item.component.TooltipDisplay display,java.util.function.Consumer<Component> out,net.minecraft.world.item.TooltipFlag flag){
        out.accept(Component.literal("Clic droit sur un PNJ : modifier").withColor(0x80C0FF));
        out.accept(Component.literal("Maj + clic droit : sélectionner, puis clic droit au sol : déplacer").withColor(0xA0A0A0));
        out.accept(Component.literal("Clic gauche deux fois : supprimer").withColor(0xFF8060));
    }
    private static void aimed(ServerPlayer p){
        if(!QuestEditor.allowed(p)){p.sendSystemMessage(Component.literal("Outil réservé aux opérateurs."));return;}
        var start=p.getEyePosition();var end=p.pick(8,0,false).getLocation();
        var target=p.level().getEntitiesOfClass(NpcEntity.class,new net.minecraft.world.phys.AABB(start,end).inflate(1)).stream()
            .filter(n->n.getBoundingBox().inflate(.15).clip(start,end).isPresent())
            .min(java.util.Comparator.comparingDouble(n->n.getBoundingBox().inflate(.15).clip(start,end).orElse(end).distanceToSqr(start))).orElse(null);
        if(target==null||!edit(p,target))p.sendSystemMessage(Component.literal("Vise un PNJ visible à huit blocs maximum."));
    }
    @Override public InteractionResult use(Level level,Player player,InteractionHand hand){if(player instanceof ServerPlayer p)aimed(p);return InteractionResult.SUCCESS;}
    @Override public InteractionResult useOn(UseOnContext context){if(context.getPlayer() instanceof ServerPlayer p){if(!p.isShiftKeyDown()&&NpcPlacement.placeSelected(p,context.getClickedPos().relative(context.getClickedFace())))return InteractionResult.SUCCESS;aimed(p);}return InteractionResult.SUCCESS;}
}
