package com.mmorpg.client.model.donjon;

import com.mmorpg.MMORPG;
import com.mmorpg.client.fx.FxDraw;
import com.mmorpg.entity.donjon.DungeonShotEntity;
import com.mmorpg.entity.donjon.GeodraxEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.state.EntityRenderState;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.ArrayList;
import java.util.List;

/** Tirs des boss de donjon, dessines selon leur aspect ({@link DungeonShotEntity#style()}). */
public class DungeonShotRenderer extends EntityRenderer<DungeonShotEntity, DungeonShotRenderer.State> {
    private static final Identifier GEO_SHARD = MMORPG.id("textures/entity/geodrax/eclat_tir.png");
    private static final Identifier JAD_DISC = MMORPG.id("textures/entity/jadeon/disque_tir.png");
    private static final Identifier ALC_FLASK = MMORPG.id("textures/entity/alchimere/fiole_tir.png");
    private static final Identifier GAL_ANCHOR = MMORPG.id("textures/entity/morvran/ancre_tir.png"), GAL_CHAIN = MMORPG.id("textures/entity/morvran/chaine.png");

    public static class State extends EntityRenderState {
        int style;
        float age;
        boolean returning;
        /** Main du lanceur, relative au tir (chaine), ou null. */
        Vector3f anchorTo;
        final Vector3f dir = new Vector3f(0, 0, 1);
        final List<Vector3f> trail = new ArrayList<>();
    }

    public DungeonShotRenderer(EntityRendererProvider.Context c) {
        super(c);
    }

    @Override
    public State createRenderState() {
        return new State();
    }

    @Override
    public boolean shouldRender(DungeonShotEntity entity, Frustum culler, double camX, double camY, double camZ, float partialTicks) {
        return true;
    }

    @Override
    public void extractRenderState(DungeonShotEntity e, State s, float partial) {
        super.extractRenderState(e, s, partial);
        s.style = e.style();
        s.age = e.tickCount + partial;
        s.anchorTo = null;
        s.returning = e.returning();
        if (e.getOwner() instanceof com.mmorpg.entity.donjon.MorvranEntity m) {
            Vec3 h = m.hand(partial), q = e.getPosition(partial);
            s.anchorTo = new Vector3f((float) (h.x - q.x), (float) (h.y - q.y), (float) (h.z - q.z));
        }
        Vec3 v = e.getDeltaMovement();
        if (v.lengthSqr() > 1.0E-6) s.dir.set((float) v.x, (float) v.y, (float) v.z).normalize();
        s.trail.clear();
        Vec3 p = e.getPosition(partial);
        for (Vec3 h : e.trail) s.trail.add(new Vector3f((float) (h.x - p.x), (float) (h.y - p.y), (float) (h.z - p.z)));
    }

    @Override
    public void submit(State s, PoseStack ps, SubmitNodeCollector out, CameraRenderState camera) {
        if (s.style == DungeonShotEntity.GEODE_SHARD) geodeShard(s, ps, out, camera.orientation);
        else if (s.style == DungeonShotEntity.ANCHOR) anchor(s, ps, out, camera.orientation);
        else if (s.style == DungeonShotEntity.RIVET) rivet(s, ps, out, camera.orientation);
        else if (s.style == DungeonShotEntity.JAD_DISC) jadeDisc(s, ps, out, camera.orientation);
        else if (s.style == DungeonShotEntity.ALC_FLASK) alcFlask(s, ps, out, camera.orientation);
        super.submit(s, ps, out, camera);
    }

    /** Eclat d'amethyste : prisme a deux quads croises pointe en avant, halo, fine trainee lilas. */
    private void geodeShard(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        Vector3f d = new Vector3f(s.dir);
        Vector3f side = new Vector3f(d).cross(0, 1, 0);
        if (side.lengthSquared() < 1.0E-4F) side.set(1, 0, 0);
        side.normalize();
        Vector3f up = new Vector3f(side).cross(d).normalize();
        float len = 0.75F, w = 0.17F;
        Vector3f tip = new Vector3f(d).mul(len * 0.5F), tail = new Vector3f(d).mul(-len * 0.5F);
        out.submitCustomGeometry(ps, FxDraw.translucent(GEO_SHARD), (p, b) -> {
            for (Vector3f n : new Vector3f[]{side, up}) {
                Vector3f o = new Vector3f(n).mul(w);
                FxDraw.quad(b, p, new Vector3f(tail).sub(o), new Vector3f(tail).add(o), new Vector3f(tip).add(o), new Vector3f(tip).sub(o), 0, 0, 1, 1, 0xFFFFFFFF);
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.5F, 0, FxDraw.col(GeodraxEntity.AME, 0.55F));
            FxDraw.billboard(b, p, cam, d.x * 0.25F, d.y * 0.25F, d.z * 0.25F, 0.18F, 0, FxDraw.col(GeodraxEntity.PALE, 0.9F));
            for (int i = 1; i < s.trail.size(); i++) {
                Vector3f a = s.trail.get(i - 1), c = s.trail.get(i);
                float k0 = 1.0F - (i - 1) / (float) s.trail.size(), k1 = 1.0F - i / (float) s.trail.size();
                FxDraw.ribbon(b, p, cam, a, c, 0.11F * k0, 0.11F * k1, 0, 1, FxDraw.col(GeodraxEntity.PALE, 0.5F * k0), FxDraw.col(GeodraxEntity.DEEP, 0.3F * k1));
            }
        });
    }

    /** Disque bi de Jadeon : disque de jade a plat qui tournoie sur lui-meme (deux faces), halo vert, trainee d'or. */
    private void jadeDisc(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        float spin = s.age * 0.6F, r = 0.55F;
        float c = Mth.cos(spin) * r, sn = Mth.sin(spin) * r;
        out.submitCustomGeometry(ps, FxDraw.translucent(JAD_DISC), (p, b) -> {
            FxDraw.quad(b, p, new Vector3f(-c - sn, 0, -sn + c), new Vector3f(c - sn, 0, sn + c), new Vector3f(c + sn, 0, sn - c), new Vector3f(-c + sn, 0, -sn - c),
                    0, 0, 1, 1, 0xFFFFFFFF);
            FxDraw.quad(b, p, new Vector3f(-c + sn, 0.01F, -sn - c), new Vector3f(c + sn, 0.01F, sn - c), new Vector3f(c - sn, 0.01F, sn + c), new Vector3f(-c - sn, 0.01F, -sn + c),
                    0, 0, 1, 1, 0xFFFFFFFF);
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.9F, 0, FxDraw.col(com.mmorpg.entity.donjon.JadeonEntity.SPIRIT, 0.45F));
            for (int i = 1; i < s.trail.size(); i++) {
                Vector3f a = s.trail.get(i - 1), d = s.trail.get(i);
                float k0 = 1.0F - (i - 1) / (float) s.trail.size(), k1 = 1.0F - i / (float) s.trail.size();
                FxDraw.ribbon(b, p, cam, a, d, 0.22F * k0, 0.22F * k1, 0, 1, FxDraw.col(com.mmorpg.entity.donjon.JadeonEntity.GOLD, 0.55F * k0),
                        FxDraw.col(com.mmorpg.entity.donjon.JadeonEntity.JADE, 0.3F * k1));
            }
        });
    }

    /** Rivet chauffe a blanc de Fornax : point blanc-jaune, halo de braise, trainee orange qui s'eteint. */
    private void rivet(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.42F, 0, FxDraw.col(com.mmorpg.entity.donjon.FornaxEntity.EMBER, 0.7F));
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.16F, 0, FxDraw.col(com.mmorpg.entity.donjon.FornaxEntity.HOT, 1.0F));
            for (int i = 1; i < s.trail.size(); i++) {
                Vector3f a = s.trail.get(i - 1), c = s.trail.get(i);
                float k0 = 1.0F - (i - 1) / (float) s.trail.size(), k1 = 1.0F - i / (float) s.trail.size();
                FxDraw.ribbon(b, p, cam, a, c, 0.1F * k0, 0.1F * k1, 0, 1, FxDraw.col(com.mmorpg.entity.donjon.FornaxEntity.HOT, 0.7F * k0),
                        FxDraw.col(com.mmorpg.entity.donjon.FornaxEntity.EMBER, 0.3F * k1));
            }
        });
    }

    /** Ancre lancee : profil d'ancre en deux quads croises qui tourne sur elle-meme, halo des noyes, et la chaine maillon par
     *  maillon jusqu'au poing de Morvran (legerement detendue a l'aller, tendue au retour). */
    private void anchor(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        Vector3f d = new Vector3f(s.dir);
        if (s.anchorTo != null && s.anchorTo.lengthSquared() > 0.01F) d.set(s.anchorTo).negate().normalize();   // pointe a l'oppose du poing
        Vector3f side = new Vector3f(d).cross(0, 1, 0);
        if (side.lengthSquared() < 1.0E-4F) side.set(1, 0, 0);
        side.normalize();
        Vector3f up = new Vector3f(side).cross(d).normalize();
        float spin = s.age * 0.5F;
        Vector3f a1 = new Vector3f(side).mul(Mth.cos(spin)).add(new Vector3f(up).mul(Mth.sin(spin)));
        Vector3f a2 = new Vector3f(d).cross(a1).normalize();
        float len = 1.7F, w = 0.85F;
        Vector3f tip = new Vector3f(d).mul(len * 0.55F), tail = new Vector3f(d).mul(-len * 0.45F);
        out.submitCustomGeometry(ps, FxDraw.translucent(GAL_ANCHOR), (p, b) -> {
            for (Vector3f n : new Vector3f[]{a1, a2}) {
                Vector3f o = new Vector3f(n).mul(w);
                FxDraw.quad(b, p, new Vector3f(tail).sub(o), new Vector3f(tail).add(o), new Vector3f(tip).add(o), new Vector3f(tip).sub(o), 0, 0, 1, 1, 0xFFFFFFFF);
                FxDraw.quad(b, p, new Vector3f(tip).sub(o), new Vector3f(tip).add(o), new Vector3f(tail).add(o), new Vector3f(tail).sub(o), 0, 1, 1, 0, 0xFFFFFFFF);
            }
        });
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) ->
                FxDraw.billboard(b, p, cam, 0, 0, 0, 1.4F, 0, FxDraw.col(com.mmorpg.entity.donjon.MorvranEntity.GHOST, 0.35F)));
        if (s.anchorTo == null) return;
        Vector3f to = new Vector3f(s.anchorTo);
        float dist = to.length();
        int n = Math.max(2, (int) (dist / 0.34F));
        float sag = s.returning ? 0.0F : Math.min(0.8F, dist * 0.06F);
        out.submitCustomGeometry(ps, FxDraw.translucent(GAL_CHAIN), (p, b) -> {
            Vector3f prev = new Vector3f(tail);
            for (int i = 1; i <= n; i++) {
                float k = i / (float) n;
                Vector3f q = new Vector3f(tail).lerp(to, k).add(0, -Mth.sin(k * Mth.PI) * sag, 0);
                FxDraw.ribbon(b, p, cam, prev, q, 0.09F, 0.09F, 0, 1, 0xFFFFFFFF, 0xFFFFFFFF);
                prev = q;
            }
        });
    }

    /** Fiole d'Alchimere : fiole de verre qui tournoie en vol, halo vert, trainee de gouttes d'acide. */
    private void alcFlask(State s, PoseStack ps, SubmitNodeCollector out, Quaternionf cam) {
        out.submitCustomGeometry(ps, FxDraw.translucent(ALC_FLASK), (p, b) -> FxDraw.billboard(b, p, cam, 0, 0, 0, 0.55F, s.age * 0.5F, 0xFFFFFFFF));
        out.submitCustomGeometry(ps, FxDraw.additive(FxDraw.GLOW), (p, b) -> {
            FxDraw.billboard(b, p, cam, 0, 0, 0, 0.9F, 0, FxDraw.col(com.mmorpg.entity.donjon.AlchimereEntity.ACID, 0.4F));
            for (int i = 1; i < s.trail.size(); i++) {
                Vector3f a = s.trail.get(i - 1), c = s.trail.get(i);
                float k0 = 1.0F - (i - 1) / (float) s.trail.size(), k1 = 1.0F - i / (float) s.trail.size();
                FxDraw.ribbon(b, p, cam, a, c, 0.14F * k0, 0.14F * k1, 0, 1, FxDraw.col(com.mmorpg.entity.donjon.AlchimereEntity.PALE, 0.5F * k0),
                        FxDraw.col(com.mmorpg.entity.donjon.AlchimereEntity.ACID, 0.25F * k1));
            }
        });
    }
}
