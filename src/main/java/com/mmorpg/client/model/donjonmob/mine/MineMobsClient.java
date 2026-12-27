package com.mmorpg.client.model.donjonmob.mine;

import com.mmorpg.MMORPG;
import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.client.model.donjonmob.DungeonMobModel;
import com.mmorpg.client.model.donjonmob.DungeonMobRenderer;
import com.mmorpg.client.model.donjonmob.MobFxStyles;
import com.mmorpg.client.model.donjonmob.MobHazardRenderer;
import com.mmorpg.entity.donjonmob.MobHazard;
import com.mmorpg.entity.donjonmob.mine.MineMobs;
import com.mmorpg.entity.donjonmob.mine.PicassierAnims;
import com.mmorpg.entity.donjonmob.mine.PicassierEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.Random;

/** Client des mobs de la Mine d'Amethyste : rendus, couches de modele et peintres des tirs et des zones. */
public final class MineMobsClient {
    private static final Identifier CRISTAUX = tex("cristaux"), ROCHER = tex("rocher"), CERCLE = tex("cercle"), FISSURE = tex("fissure");

    private MineMobsClient() {
    }

    private static Identifier tex(String name) {
        return MMORPG.id("textures/entity/mine_vfx/" + name + ".png");
    }

    public static void renderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(MineMobs.PICASSIER.get(), c -> new DungeonMobRenderer<>(c,
                new DungeonMobModel(c.bakeLayer(PicassierModel.LAYER), PicassierModel.animations(), PicassierAnims.LENGTH_TICKS,
                        DungeonMobModel.Move.WALK, "tete", 0.35F),
                "picassier", PicassierAnims.COUNT, 0.9F, PicassierEntity.RENDER_SCALE));
        MobFxStyles.hazard(PicassierEntity.STYLE_CRISTAUX, MineMobsClient::crystalLine);
        MobFxStyles.hazard(PicassierEntity.STYLE_ROCHER, MineMobsClient::fallingRock);
        MobFxStyles.hazard(PicassierEntity.STYLE_FISSURE, MineMobsClient::groundCrack);
    }

    public static void layers(EntityRenderersEvent.RegisterLayerDefinitions event) {
        event.registerLayerDefinition(PicassierModel.LAYER, PicassierModel::createBodyLayer);
    }

    // ------------------------------------------------------------------------------------------ peintres

    /** Deux quads croises verticaux de largeur w entre y0 et y1 (texture entiere, v = 0 en haut). */
    static void crossed(VertexConsumer b, PoseStack.Pose p, float x, float z, float y0, float y1, float w, float rot, float lean, int col) {
        for (int j = 0; j < 2; j++) {
            float c = Mth.cos(rot + j * Mth.HALF_PI) * w, sn = Mth.sin(rot + j * Mth.HALF_PI) * w;
            float lx = Mth.cos(rot) * lean, lz = Mth.sin(rot) * lean;
            FxDraw.quad(b, p, new Vector3f(x - c, y0, z - sn), new Vector3f(x + c, y0, z + sn), new Vector3f(x + c + lx, y1, z + sn + lz),
                    new Vector3f(x - c + lx, y1, z - sn + lz), 0, 0, 1, 1, col);
        }
    }

    /**
     * Ligne de cristaux du Picassier : une trainee de lumiere violette court au ras du sol devant la pointe, puis chaque
     * grappe jaillit a son tour (2 ticks, leger rebond), luit, reste, et rentre dans le sol a la fin.
     */
    private static void crystalLine(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, yaw = s.yaw * Mth.DEG_TO_RAD;
        float dx = -Mth.sin(yaw), dz = Mth.cos(yaw);
        int n = Math.max(1, (int) (s.radius / MobHazard.LINE_STEP));
        Random rnd = new Random(s.seed * 31L);
        float fadeAll = Mth.clamp((s.life - t) / 10.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(CRISTAUX), (p, b) -> {
            for (int i = 0; i < n; i++) {
                float side = (rnd.nextFloat() - 0.5F) * 0.7F, hgt = 1.0F + rnd.nextFloat() * 0.7F + Math.min(i, 6) * 0.07F;
                float w = 0.45F + rnd.nextFloat() * 0.2F, lean = (rnd.nextFloat() - 0.5F) * 0.5F, rot = rnd.nextFloat() * Mth.PI;
                float up = t - s.delay - i;
                float k = up < 0 ? 0 : up < 2 ? FxDraw.ease(up / 2.0F) * 1.15F : up < 3 ? 1.15F - 0.15F * (up - 2) : 1.0F;
                float sink = Mth.clamp((t - (s.life - 12)) / 12.0F, 0.0F, 1.0F);
                if (k <= 0) continue;
                float dd = (float) (1.2 + i * MobHazard.LINE_STEP);
                float x = dx * dd - dz * side, z = dz * dd + dx * side;
                crossed(b, p, x, z, -0.2F - sink * hgt, hgt * k - 0.2F - sink * hgt, w, rot, lean * k, 0xFFFFFFFF);
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            int risen = Math.min(n, (int) (t - s.delay));
            for (int i = 0; i < risen; i++) {
                float dd = (float) (1.2 + i * MobHazard.LINE_STEP);
                float fresh = Mth.clamp(1.0F - (t - s.delay - i) / 10.0F, 0.0F, 1.0F);
                FxDraw.ground(b, p, dx * dd, 0.05F, dz * dd, 0.9F, 0, FxDraw.col(MineMobs.AME, (0.2F + 0.6F * fresh) * fadeAll));
            }
            float head = Mth.clamp(t - s.delay, 0, n);
            for (int i = (int) head; i < Math.min(n, head + 4); i++) {
                float dd = (float) (1.2 + i * MobHazard.LINE_STEP);
                FxDraw.ground(b, p, dx * dd, 0.04F, dz * dd, 0.55F, 0, FxDraw.col(MineMobs.PALE, 0.3F * (1 - (i - head) / 4.0F)));
            }
        });
        out.submitCustomGeometry(ps, FxDraw.decal(FISSURE), (p, b) -> {
            for (int i = 0; i < Math.min(n, (int) (t - s.delay)); i++) {
                float dd = (float) (1.2 + i * MobHazard.LINE_STEP);
                FxDraw.ground(b, p, dx * dd, 0.03F, dz * dd, 0.8F, yaw + i, FxDraw.colA(0x000000, 0.55F * fadeAll));
            }
        });
    }

    /**
     * Rocher de l'eboulement : cercle a crans qui se resserre et clignote de plus en plus vite, ombre qui grossit, puis le
     * rocher tombe (8 derniers ticks), s'ecrase, se fend en deux moities qui roulent, et la roche fendue luit puis s'eteint.
     */
    private static void fallingRock(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, d = s.delay, r = s.radius;
        float warn = Mth.clamp(t / d, 0.0F, 1.0F), fade = Mth.clamp((s.life - t) / 12.0F, 0.0F, 1.0F);
        if (t < d) {
            float open = FxDraw.ease(Mth.clamp(t / 6.0F, 0.0F, 1.0F));
            float blink = 0.6F + 0.4F * Mth.sin(t * (0.4F + warn * 1.5F));
            out.submitCustomGeometry(ps, FxDraw.additive(CERCLE), (p, b) -> {
                FxDraw.ground(b, p, 0, 0.04F, 0, r * open, t * 0.02F, FxDraw.col(0xE0B090, (0.35F + 0.55F * warn) * blink));
                FxDraw.ground(b, p, 0, 0.05F, 0, r * (1.0F - 0.7F * warn), -t * 0.04F, FxDraw.col(MineMobs.AME, 0.35F * warn));
            });
            out.submitCustomGeometry(ps, FxDraw.smoky(FxDraw.GLOW), (p, b) ->
                    FxDraw.ground(b, p, 0, 0.035F, 0, r * (0.25F + 0.8F * warn), 0, FxDraw.colA(0x000000, 0.6F * warn)));
        }
        float fall = d - 8;
        if (t < fall) return;
        float rot = (s.seed % 13) * 0.45F;
        if (t < d) {
            float k = Mth.clamp((t - fall) / 8.0F, 0.0F, 1.0F);
            float y = 10.0F * (1.0F - k * k) + 0.55F;
            out.submitCustomGeometry(ps, FxDraw.translucent(ROCHER), (p, b) -> {
                FxDraw.billboard(b, p, cam, 0, y, 0, 1.25F, rot + t * 0.2F, 0xFFFFFFFF);
            });
            return;
        }
        float a = t - d;
        float split = FxDraw.ease(Mth.clamp(a / 10.0F, 0.0F, 1.0F));
        float sink = Mth.clamp((a - 18) / (s.life - d - 18.0F), 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.translucent(ROCHER), (p, b) -> {
            float sz = 0.95F * (1.0F - 0.5F * sink);
            FxDraw.billboard(b, p, cam, -0.55F * split, 0.45F - sink * 0.6F, 0.2F * split, sz, rot - split * 1.2F, FxDraw.colA(0xFFFFFF, 1.0F - sink));
            FxDraw.billboard(b, p, cam, 0.6F * split, 0.4F - sink * 0.6F, -0.25F * split, sz * 0.85F, rot + 2 + split * 1.4F, FxDraw.colA(0xFFFFFF, 1.0F - sink));
        });
        float flash = Mth.clamp(1.0F - a / 8.0F, 0.0F, 1.0F);
        out.submitCustomGeometry(ps, FxDraw.decal(FISSURE), (p, b) ->
                FxDraw.ground(b, p, 0, 0.03F, 0, r * 1.2F, rot, FxDraw.colA(0x000000, 0.6F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FISSURE), (p, b) ->
                FxDraw.ground(b, p, 0, 0.045F, 0, r * 1.2F, rot, FxDraw.col(MineMobs.AME, (0.3F + 0.7F * flash) * fade)));
        if (flash > 0) out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.06F, 0, r * 1.6F, 0, FxDraw.col(0xFFE0C0, 0.5F * flash)));
    }

    /** Roche fendue sous le fer : failles sombres, lueur violette au fond qui s'eteint lentement. */
    private static void groundCrack(MobHazardRenderer.State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float t = s.age, open = FxDraw.ease(Mth.clamp(t / 3.0F, 0.0F, 1.0F)), fade = Mth.clamp((s.life - t) / 25.0F, 0.0F, 1.0F);
        float flash = Mth.clamp(1.0F - t / 10.0F, 0.0F, 1.0F);
        float rot = s.yaw * Mth.DEG_TO_RAD;
        out.submitCustomGeometry(ps, FxDraw.decal(FISSURE), (p, b) ->
                FxDraw.ground(b, p, 0, 0.03F, 0, s.radius * open, rot, FxDraw.colA(0x000000, 0.7F * fade)));
        out.submitCustomGeometry(ps, FxDraw.additive(FISSURE), (p, b) ->
                FxDraw.ground(b, p, 0, 0.04F, 0, s.radius * open, rot, FxDraw.col(MineMobs.AME, (0.35F + 0.65F * flash) * fade)));
        if (flash > 0) out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.ground(b, p, 0, 0.05F, 0, s.radius * 1.3F, 0, FxDraw.col(0xFFE9C0, 0.55F * flash)));
    }
}
