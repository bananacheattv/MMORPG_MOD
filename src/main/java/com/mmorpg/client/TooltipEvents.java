package com.mmorpg.client;

import com.mmorpg.MMORPG;
import com.mmorpg.client.ui.RpgTooltip;
import com.mojang.datafixers.util.Either;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.RegisterClientTooltipComponentFactoriesEvent;
import net.neoforged.neoforge.client.event.RenderTooltipEvent;

/** Remplace l'infobulle de tous les objets du mod par la carte custom {@link RpgTooltip}. */
@EventBusSubscriber(modid = MMORPG.MODID, value = Dist.CLIENT)
public final class TooltipEvents {
    private static final Identifier STYLE = MMORPG.id("aeloria");

    private TooltipEvents() {
    }

    @SubscribeEvent
    public static void factories(RegisterClientTooltipComponentFactoriesEvent e) {
        e.register(RpgTooltip.Data.class, RpgTooltip::new);
    }

    private static boolean ours(net.minecraft.world.item.ItemStack stack) {
        return !stack.isEmpty() && BuiltInRegistries.ITEM.getKey(stack.getItem()).getNamespace().equals(MMORPG.MODID);
    }

    @SubscribeEvent
    public static void gather(RenderTooltipEvent.GatherComponents e) {
        if (!ours(e.getItemStack())) return;
        e.getTooltipElements().clear();
        e.getTooltipElements().add(Either.right(new RpgTooltip.Data(e.getItemStack())));
    }

    @SubscribeEvent
    public static void texture(RenderTooltipEvent.Texture e) {
        if (ours(e.getItemStack())) e.setTexture(STYLE);
    }
}
