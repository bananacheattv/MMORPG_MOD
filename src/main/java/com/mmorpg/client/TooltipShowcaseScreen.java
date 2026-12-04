package com.mmorpg.client;

import com.mmorpg.MMORPG;
import com.mmorpg.item.Affixes;
import com.mmorpg.registry.ModDataComponents;
import com.mmorpg.item.RpgEquipment;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;

/** Banc de capture des infobulles custom (-Pshowcase=infobulles). */
final class TooltipShowcaseScreen extends Screen {
    private ItemStack stack = ItemStack.EMPTY;

    TooltipShowcaseScreen() {
        super(Component.literal("Infobulles"));
    }

    void show(String id) {
        stack = new ItemStack(BuiltInRegistries.ITEM.getValue(MMORPG.id(id)));
        if (stack.getItem() instanceof RpgEquipment eq && eq.rpgDef().slot() == com.mmorpg.item.RpgItemDef.Slot.WEAPON) {
            stack.set(ModDataComponents.UPGRADE.get(), 3);
            Affixes.roll(stack, eq.rpgDef(), new java.util.Random(7));
            stack.set(ModDataComponents.CREATOR.get(), "1Touchable");
        }
    }

    @Override
    public void extractRenderState(GuiGraphicsExtractor g, int mx, int my, float a) {
        g.fill(0, 0, width, height, 0xFF0E0A18);
        if (!stack.isEmpty()) g.setTooltipForNextFrame(font, stack, 40, 40);
    }
}
