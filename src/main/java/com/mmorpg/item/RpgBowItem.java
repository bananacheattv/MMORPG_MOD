package com.mmorpg.item;

import com.mmorpg.combat.RpgCombat;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.arrow.AbstractArrow;
import net.minecraft.world.entity.projectile.arrow.Arrow;
import net.minecraft.world.item.BowItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

import java.util.function.Consumer;

/** Arc RPG : ne consomme pas de fleches, les degats dependent de l'Attaque du joueur et de la tension de l'arc. */
public class RpgBowItem extends BowItem implements RpgEquipment, ItemTooltips.HasCard {
    /** Full draw in 10 ticks (0.5 seconds), twice as fast as a vanilla bow. */
    public static float rpgPowerForTime(int ticks) { return BowItem.getPowerForTime(Math.clamp(ticks, 0, 10) * 2); }
    private final RpgItemDef def;

    public RpgBowItem(Properties properties, RpgItemDef def) {
        super(properties.stacksTo(1));
        this.def = def;
    }

    @Override
    public RpgItemDef rpgDef() {
        return def;
    }

    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        if(player instanceof net.minecraft.server.level.ServerPlayer p&&!com.mmorpg.server.WeaponAccess.allowed(p,player.getItemInHand(hand),true))return InteractionResult.FAIL;
        player.startUsingItem(hand);
        return InteractionResult.CONSUME;
    }

    @Override
    public boolean releaseUsing(ItemStack stack, Level level, LivingEntity entity, int remainingTime) {
        if (!(entity instanceof Player player)) {
            return false;
        }
        if(player instanceof net.minecraft.server.level.ServerPlayer p&&!com.mmorpg.server.WeaponAccess.allowed(p,stack,true))return false;
        int held = this.getUseDuration(stack, entity) - remainingTime;
        float pow = rpgPowerForTime(held);
        if (pow < 0.1F) {
            return false;
        }
        if (level instanceof ServerLevel) {
            Arrow arrow = new Arrow(level, player, new ItemStack(Items.ARROW), stack);
            arrow.shootFromRotation(player, player.getXRot(), player.getYRot(), 0.0F, pow * 3.2F, 0.8F);
            if (player instanceof net.minecraft.server.level.ServerPlayer sp) {
                var target = com.mmorpg.combat.AutoLock.find(sp);
                if (target != null) {
                    Vec3 d = com.mmorpg.combat.AutoLock.aimPoint(target).subtract(arrow.position());
                    double t = d.length() / Math.max(0.5, pow * 3.2F);
                    arrow.shoot(d.x, d.y + 0.025 * t * t, d.z, pow * 3.2F, 0.0F);
                }
            }
            arrow.getPersistentData().putString("aeloria_weapon_class",def.playerClass().name());
            arrow.setCritArrow(pow >= 1.0F);
            arrow.pickup = AbstractArrow.Pickup.CREATIVE_ONLY;
            RpgCombat.tagArrowMultiplier(arrow, pow >= 1.0F ? 1.15 : pow);
            level.addFreshEntity(arrow);
        }
        level.playSound(null, player.getX(), player.getY(), player.getZ(), SoundEvents.ARROW_SHOOT, SoundSource.PLAYERS,
                1.0F, 1.0F / (level.getRandom().nextFloat() * 0.4F + 1.2F) + pow * 0.5F);
        return true;
    }

    @Override
    public Component getName(ItemStack stack) {
        MutableComponent name = Component.translatable(this.getDescriptionId()).withColor(def.rarity().rgb());
        int up = RpgEquipment.upgrade(stack);
        if (up > 0) name.append(Component.literal(" +" + up).withColor(0xFFD040));
        return name;
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display, Consumer<Component> out, TooltipFlag flag) {
        tooltipCard(stack).lines(out);
    }

    @Override
    public ItemTooltips.Card tooltipCard(ItemStack stack) {
        ItemTooltips.Card card = ItemTooltips.card(stack, def, "Arc");
        card.extras.add(Component.literal("Ne nécessite pas de flèches").withColor(0x80C0FF));
        card.extras.add(Component.literal("Charge complète : 0,5 seconde").withColor(0x80C0FF));
        return card;
    }

    @Override
    public boolean isFoil(ItemStack stack) {
        return RpgEquipment.upgrade(stack) >= 7 || super.isFoil(stack);
    }
}
