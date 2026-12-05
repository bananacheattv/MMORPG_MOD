package com.mmorpg.client;

import com.mmorpg.MMORPG;
import com.mmorpg.client.screen.MenuScreen;
import com.mmorpg.network.Payloads;
import com.mmorpg.rpg.PlayerData;
import com.mojang.blaze3d.platform.InputConstants;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RegisterKeyMappingsEvent;

/** Raccourcis configurables, charges uniquement sur le client physique. */
@EventBusSubscriber(modid = MMORPG.MODID, value = Dist.CLIENT)
public final class Keys {
    public static final KeyMapping.Category CATEGORY = new KeyMapping.Category(MMORPG.id("mmorpg"));
    public static final KeyMapping MENU = new KeyMapping("key.mmorpg.menu", InputConstants.KEY_M, CATEGORY);
    public static final KeyMapping MAP = new KeyMapping("key.mmorpg.map", InputConstants.KEY_K, CATEGORY);
    public static final KeyMapping PING = new KeyMapping("key.mmorpg.ping", InputConstants.KEY_X, CATEGORY);
    public static final KeyMapping STREAMER = new KeyMapping("key.mmorpg.streamer", InputConstants.UNKNOWN.getValue(), CATEGORY);
    public static final KeyMapping MOUNT = new KeyMapping("key.mmorpg.mount", InputConstants.KEY_N, CATEGORY);
    /** Saute la cinematique d'arrivee. */
    public static final KeyMapping TARGET = new KeyMapping("key.mmorpg.target", InputConstants.KEY_Y, CATEGORY);
    public static final KeyMapping SKIP = new KeyMapping("key.mmorpg.skip", InputConstants.KEY_SPACE, CATEGORY);
    public static final KeyMapping HUD_EDIT = new KeyMapping("key.mmorpg.hud_edit", InputConstants.KEY_U, CATEGORY);
    public static final KeyMapping CAMERA_NEAR = new KeyMapping("key.mmorpg.camera_near", InputConstants.KEY_PAGEUP, CATEGORY);
    public static final KeyMapping CAMERA_FAR = new KeyMapping("key.mmorpg.camera_far", InputConstants.KEY_PAGEDOWN, CATEGORY);
    public static final KeyMapping ZOOM = new KeyMapping("key.mmorpg.zoom", InputConstants.KEY_C, CATEGORY);
    /** Maintenu : libère le curseur (caméra figée) pour cliquer les dialogues. */
    public static final KeyMapping FREE_CURSOR = new KeyMapping("key.mmorpg.free_cursor", InputConstants.KEY_LALT, CATEGORY);
    public static final KeyMapping[] SKILLS = createSkills();

    private Keys() {
    }

    private static KeyMapping[] createSkills() {
        int[] defaults = {InputConstants.KEY_R, InputConstants.KEY_B, InputConstants.KEY_G,
                InputConstants.KEY_H, InputConstants.KEY_J, InputConstants.KEY_V};
        KeyMapping[] mappings = new KeyMapping[PlayerData.SKILL_SLOTS];
        for (int i = 0; i < mappings.length; i++) {
            mappings[i] = new KeyMapping("key.mmorpg.skill" + (i + 1),
                    i < defaults.length ? defaults[i] : InputConstants.UNKNOWN.getValue(), CATEGORY);
        }
        return mappings;
    }

    @SubscribeEvent
    public static void register(RegisterKeyMappingsEvent event) {
        event.registerCategory(CATEGORY);
        event.register(MENU);
        event.register(HUD_EDIT);
        event.register(SKIP);
        event.register(MOUNT);
        event.register(MAP);
        event.register(PING);
        event.register(TARGET);
        event.register(STREAMER);
        event.register(CAMERA_NEAR);
        event.register(CAMERA_FAR);
        event.register(ZOOM);
        event.register(FREE_CURSOR);
        event.register(ArchitectClient.KEY);
        for (KeyMapping skill : SKILLS) event.register(skill);
    }

    @SubscribeEvent
    public static void onClientTick(ClientTickEvent.Post event) {
        Minecraft mc = Minecraft.getInstance();
        QolClient.tick();
        boolean free = mc.player != null && mc.level != null && mc.gui.screen() == null;
        while (FREE_CURSOR.consumeClick()) if (free && !(mc.gui.screen() instanceof FreeCursorScreen)) mc.gui.setScreen(new FreeCursorScreen());
        while (MAP.consumeClick()) if (free) mc.gui.setScreen(new com.mmorpg.client.screen.WorldMapScreen());
        while (TARGET.consumeClick()) if (free) com.mmorpg.client.hud.MmoHud.toggleLock(mc);
        while (PING.consumeClick()) if (free) QolClient.sendPing();
        while (STREAMER.consumeClick()) {
            ClientConfig.STREAMER_MODE.set(!ClientConfig.STREAMER_MODE.get());
            if (mc.player != null) mc.player.sendOverlayMessage(net.minecraft.network.chat.Component.literal("Mode streamer : " + (ClientConfig.STREAMER_MODE.get() ? "activé" : "désactivé")));
        }
        while (CAMERA_NEAR.consumeClick()) if (mc.player != null && mc.gui.screen() == null) MountCameraClient.zoom(-1);
        while (CAMERA_FAR.consumeClick()) if (mc.player != null && mc.gui.screen() == null) MountCameraClient.zoom(1);
        while (MENU.consumeClick()) {
            if (mc.player != null && mc.level != null && mc.gui.screen() == null) {
                MenuScreen.open(MenuScreen.lastTab);
            }
        }
        while (MOUNT.consumeClick()) {
            if (mc.player != null && mc.level != null && mc.gui.screen() == null) {
                ClientNet.send(new Payloads.MountAction(Payloads.MountAction.TOGGLE, ""));
            }
        }
        while (HUD_EDIT.consumeClick()) {
            if (mc.player != null && mc.level != null && mc.gui.screen() == null) {
                mc.gui.setScreen(new com.mmorpg.client.screen.HudEditorScreen(null));
            }
        }
        for (int slot = 0; slot < SKILLS.length; slot++) {
            while (SKILLS[slot].consumeClick()) {
                if (mc.player != null && mc.level != null && mc.gui.screen() == null) {
                    ClientNet.send(new Payloads.SkillAction(Payloads.SkillAction.CAST, slot, ""));
                }
            }
        }
    }
}
