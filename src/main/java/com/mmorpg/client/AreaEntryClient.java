package com.mmorpg.client;

import com.mmorpg.MMORPG;
import com.mmorpg.client.cinematic.Ease;
import com.mmorpg.client.hud.TitleCard;
import com.mmorpg.network.Payloads;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent;
import net.neoforged.neoforge.client.event.ViewportEvent;

/**
 * Annonces d'exploration et de donjon : zone, entree de donjon, salle de boss, vague, phase, victoire. Le texte est toujours une
 * {@link TitleCard} (meme style que l'apparition des boss) ; la mise en scene autour change selon le style : bandes de cinema,
 * vignette qui pulse, eclair, tremblement, rayons.
 * Tout est calcule avec le temps reel : la fluidite ne depend pas du nombre d'images par seconde.
 */
@EventBusSubscriber(modid = MMORPG.MODID, value = Dist.CLIENT)
public final class AreaEntryClient {
    public static final Identifier LAYER = MMORPG.id("area_entry");
    private static final float ZONE_SECONDS = 4.4F;
    private static final float BOSS_SECONDS = 6.4F;
    private static final float SHAKE_SECONDS = 1.6F;

    private static String title = "";
    private static String subtitle = "";
    private static String lore = "";
    private static int style;
    private static int color = 0xFFD060;
    private static long startNanos;
    private static boolean active;
    private static TitleCard card;

    private AreaEntryClient() {
    }

    public static void start(Payloads.AreaEntry p) {
        DiscordPresence.onArea(p);
        title = p.title().toUpperCase(java.util.Locale.ROOT);
        subtitle = p.subtitle();
        lore = p.lore();
        style = p.style();
        color = p.color() & 0xFFFFFF;
        startNanos = com.mmorpg.client.ShowClock.nanos();
        card = prepare();
        active = true;
        if (style == Payloads.AreaEntry.DUNGEON) VoiceClient.narrate(p.title() + " — " + lore);
    }

    public static boolean active() {
        return active;
    }

    private static TitleCard prepare() {
        TitleCard.Tone tone = TitleCard.Tone.of(color);
        return switch (style) {
            case Payloads.AreaEntry.BOSS_ROOM -> TitleCard.of(lore.isEmpty() ? "Antre du boss" : lore, title, subtitle, "", tone, 3.0F);
            case Payloads.AreaEntry.WAVE -> TitleCard.of(lore.replace("/", " / "), title, subtitle, "", tone, title.contains("FINALE") ? 3.0F : 2.6F).pace(1.6F);
            case Payloads.AreaEntry.PHASE -> TitleCard.of(title, "PHASE " + roman(lore), subtitle, "", tone, 3.0F).pace(1.4F);
            case Payloads.AreaEntry.VICTORY -> TitleCard.of("", title, subtitle, lore, tone, 3.6F);
            case Payloads.AreaEntry.DUNGEON -> TitleCard.of("Donjon", title, lore, subtitle, tone, 3.0F);
            default -> TitleCard.of("", title, subtitle, "", tone, 2.4F);
        };
    }

    private static String roman(String phase) {
        return switch (phase) {
            case "1" -> "I";
            case "2" -> "II";
            case "3" -> "III";
            case "4" -> "IV";
            default -> phase;
        };
    }

    /** Interrompt l'animation en cours (outils de verification). */
    public static void cancel() {
        active = false;
    }

    private static float seconds() {
        return (com.mmorpg.client.ShowClock.nanos() - startNanos) / 1.0E9F;
    }

    private static float total() {
        return switch (style) {
            case Payloads.AreaEntry.BOSS_ROOM -> BOSS_SECONDS;
            case Payloads.AreaEntry.WAVE -> 3.4F;
            case Payloads.AreaEntry.PHASE -> 4.4F;
            case Payloads.AreaEntry.VICTORY -> 7.8F;
            case Payloads.AreaEntry.DUNGEON -> 7.2F;
            default -> ZONE_SECONDS;
        };
    }

    // ================================================================== tremblement (salle de boss)

    @SubscribeEvent
    public static void onAngles(ViewportEvent.ComputeCameraAngles event) {
        if (!active || (style != Payloads.AreaEntry.BOSS_ROOM && style != Payloads.AreaEntry.PHASE && style != Payloads.AreaEntry.WAVE)) return;
        float t = seconds();
        float length = style == Payloads.AreaEntry.BOSS_ROOM ? SHAKE_SECONDS : style == Payloads.AreaEntry.PHASE ? 1.2F : 0.5F;
        if (t > length) return;
        float amp = (1F - Ease.OUT_CUBIC.apply(t / length)) * (style == Payloads.AreaEntry.BOSS_ROOM ? 1.6F : style == Payloads.AreaEntry.PHASE ? 2.4F : 0.7F);
        float time = t * 38F;
        event.setPitch(event.getPitch() + Mth.sin(time) * amp * 0.55F);
        event.setYaw(event.getYaw() + Mth.sin(time * 0.83F + 1.7F) * amp * 0.45F);
        event.setRoll(event.getRoll() + Mth.sin(time * 1.21F + 0.4F) * amp * 0.6F);
    }

    @SubscribeEvent
    public static void onLogout(ClientPlayerNetworkEvent.LoggingOut event) {
        active = false;
    }

    // ================================================================== affichage

    public static void render(GuiGraphicsExtractor g, DeltaTracker delta) {
        if (!active) return;
        float t = seconds();
        if (t >= total()) {
            active = false;
            return;
        }
        switch (style) {
            case Payloads.AreaEntry.BOSS_ROOM -> drawBoss(g, t);
            case Payloads.AreaEntry.WAVE -> drawWave(g, t);
            // phase I : le carton-titre du boss (BossTitleCard) annonce deja l'apparition, on ne garde que la secousse
            case Payloads.AreaEntry.PHASE -> {
                if (!"1".equals(lore)) drawPhase(g, t);
            }
            case Payloads.AreaEntry.VICTORY -> drawVictory(g, t);
            case Payloads.AreaEntry.DUNGEON -> drawDungeon(g, t);
            default -> drawZone(g, t);
        }
    }

    /** Vignette des cotes : degrade horizontal par bandes (fillGradient ne sait faire que du vertical). */
    static void sides(GuiGraphicsExtractor g, int w, int h, int edge, int hot) {
        int strips = Math.min(edge, 24);
        for (int i = 0; i < strips; i++) {
            int a = Math.round((hot >>> 24) * (1F - (i + 0.5F) / strips));
            if (a <= 0) continue;
            int x0 = edge * i / strips, x1 = edge * (i + 1) / strips;
            g.fill(x0, 0, x1, h, (a << 24) | (hot & 0xFFFFFF));
            g.fill(w - x1, 0, w - x0, h, (a << 24) | (hot & 0xFFFFFF));
        }
    }

    private static int alpha(float a) {
        return Mth.clamp((int) (a * 255F), 0, 255) << 24;
    }

    /** Carte centree ; descend si besoin pour ne pas passer sous la barre de vie du boss. */
    private static void card(GuiGraphicsExtractor g, float t, float height, float fade, float shake) {
        int w = g.guiWidth();
        int cy = Math.max(Math.round(g.guiHeight() * height), Math.round(66F + card.above()));
        g.pose().pushMatrix();
        g.pose().translate(Mth.sin(t * 61F) * shake, Mth.sin(t * 47F + 1F) * shake);
        card.draw(g, w / 2F, cy, w * 0.84F, t, TitleCard.fadeOut(t, total(), fade));
        g.pose().popMatrix();
    }

    private static void cinemaBars(GuiGraphicsExtractor g, float amount) {
        int h = g.guiHeight();
        int bar = Math.round(h * 0.10F * amount);
        if (bar <= 0) return;
        g.fill(0, 0, g.guiWidth(), bar, 0xFF000000);
        g.fill(0, h - bar, g.guiWidth(), h, 0xFF000000);
    }

    private static void flash(GuiGraphicsExtractor g, float t, float seconds, int rgb, float strength) {
        float f = 1F - Mth.clamp(t / seconds, 0F, 1F);
        if (f > 0.01F) g.fill(0, 0, g.guiWidth(), g.guiHeight(), rgb | alpha(f * strength));
    }

    private static void vignette(GuiGraphicsExtractor g, int rgb, float a) {
        int w = g.guiWidth();
        int h = g.guiHeight();
        int edge = Math.round(Math.min(w, h) * 0.24F);
        int hot = alpha(a) | rgb;
        g.fillGradient(0, 0, w, edge, hot, alpha(0F));
        g.fillGradient(0, h - edge, w, h, alpha(0F), hot);
        sides(g, w, h, edge, hot);
    }

    private static void drawZone(GuiGraphicsExtractor g, float t) {
        card(g, t, 0.28F, 0.8F, 0F);
    }

    private static void drawBoss(GuiGraphicsExtractor g, float t) {
        float k = TitleCard.fadeOut(t, total(), 1F);
        cinemaBars(g, Ease.OUT_CUBIC.apply(t / 0.6F) * k);
        float pulse = 0.55F + 0.45F * Mth.sin(t * 5.2F);
        vignette(g, 0x700000, (0.22F + 0.18F * pulse) * Ease.OUT_CUBIC.apply(t / 0.8F) * k);
        flash(g, t, 0.45F, 0xFFE0D0, 0.38F);
        card(g, t, 0.36F, 1F, Math.max(0F, 1F - t / SHAKE_SECONDS) * 4F);
    }

    private static void drawWave(GuiGraphicsExtractor g, float t) {
        card(g, t, 0.30F, 0.7F, Math.max(0F, 1F - t / 0.45F) * 3F);
    }

    private static void drawPhase(GuiGraphicsExtractor g, float t) {
        float k = TitleCard.fadeOut(t, total(), 0.9F);
        float pulse = 0.5F + 0.5F * Mth.sin(t * 7F);
        vignette(g, color, (0.28F + 0.2F * pulse) * Ease.OUT_CUBIC.apply(t / 0.5F) * k);
        flash(g, t, 0.35F, 0xFFE0C0, 0.45F);
        card(g, t, 0.36F, 0.9F, Math.max(0F, 1F - t / 0.9F) * 4F);
    }

    /** Victoire : rayons d'or qui tournent derriere la carte. */
    private static void drawVictory(GuiGraphicsExtractor g, float t) {
        int w = g.guiWidth();
        int h = g.guiHeight();
        int cy = Math.round(h * 0.38F);
        float k = Ease.OUT_CUBIC.apply(t / 0.8F) * TitleCard.fadeOut(t, total(), 1.3F);
        cinemaBars(g, Ease.OUT_CUBIC.apply(t / 0.7F) * TitleCard.fadeOut(t, total(), 1F));
        vignette(g, 0x806000, 0.30F * k);
        g.fillGradient(0, 0, w, h, alpha(0.10F * k) | 0x201000, alpha(0.22F * k) | 0x402800);
        flash(g, t, 0.6F, 0xFFFFE8, 0.6F);
        int rays = 16;
        int len = Math.round(Math.max(w, h) * 0.75F);
        for (int i = 0; i < rays; i++) {
            g.pose().pushMatrix();
            g.pose().translate(w / 2F, cy);
            g.pose().rotate((float) (Math.PI * 2 * i / rays) + t * 0.18F);
            float wob = 0.55F + 0.45F * Mth.sin(t * 2.2F + i * 1.7F);
            int half = i % 2 == 0 ? 3 : 1;
            g.fillGradient(40, -half, 40 + len, half, color | alpha(0.34F * k * wob), color | alpha(0F));
            g.pose().popMatrix();
        }
        card(g, t, 0.38F, 1.3F, 0F);
    }

    private static void drawDungeon(GuiGraphicsExtractor g, float t) {
        float k = TitleCard.fadeOut(t, total(), 1.2F);
        cinemaBars(g, Ease.OUT_CUBIC.apply(t / 0.8F) * k);
        g.fillGradient(0, 0, g.guiWidth(), g.guiHeight(), alpha(0.30F * k), alpha(0.45F * k));
        vignette(g, 0x000000, 0.45F * k);
        card(g, t, 0.36F, 1.2F, 0F);
    }
}
