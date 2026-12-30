package com.mmorpg.mixin;

import net.minecraft.client.gui.Hud;
import net.minecraft.network.chat.Component;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

/** Lecture des titres et du message d'action vanilla, redessines par {@code ScreenTexts}. */
@Mixin(Hud.class)
public interface HudTextAccessor {
    @Accessor("title") Component aeloria$title();
    @Accessor("subtitle") Component aeloria$subtitle();
    @Accessor("titleTime") int aeloria$titleTime();
    @Accessor("titleFadeInTime") int aeloria$fadeIn();
    @Accessor("titleStayTime") int aeloria$stay();
    @Accessor("titleFadeOutTime") int aeloria$fadeOut();
    @Accessor("overlayMessageString") Component aeloria$overlay();
    @Accessor("overlayMessageTime") int aeloria$overlayTime();
    @Accessor("animateOverlayMessageColor") boolean aeloria$overlayRainbow();
}
