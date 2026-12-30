package com.mmorpg.client.model.donjon;

import com.mmorpg.MMORPG;
import com.mmorpg.client.model.end.EndCreatureModel;
import com.mmorpg.client.model.end.EndCreatureRenderState;
import com.mmorpg.entity.donjon.DungeonWeakPoint;
import com.mmorpg.entity.donjon.PyloneGeodeAnims;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.client.renderer.entity.layers.LivingEntityEmissiveLayer;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;

/**
 * Rendu des points faibles des boss de donjon. Aspect {@link DungeonWeakPoint#GEODE_PYLON} : cristal resonnant de Geodrax
 * (modele anime art/boss_donjons/pylone_geode : surgit du sol, tremble a chaque coup, se brise) dont la lueur s'emballe a
 * mesure qu'il se fissure.
 */
public class DungeonWeakPointRenderer extends MobRenderer<DungeonWeakPoint, EndCreatureRenderState, EndCreatureModel> {
    private final Identifier texture;
    private final int count;

    /** Cristal resonnant de Geodrax. */
    public static DungeonWeakPointRenderer geode(EntityRendererProvider.Context c) {
        return new DungeonWeakPointRenderer(c, new EndCreatureModel(c.bakeLayer(PyloneGeodeModel.LAYER), PyloneGeodeModel.animations(),
                PyloneGeodeAnims.LENGTH_TICKS, EndCreatureModel.Move.WALK, "racine", 0.0F), "pylone_geode", PyloneGeodeAnims.COUNT);
    }

    /** Cloche de brume de Morvran. */
    public static DungeonWeakPointRenderer bell(EntityRendererProvider.Context c) {
        return new DungeonWeakPointRenderer(c, new EndCreatureModel(c.bakeLayer(ClocheBrumeModel.LAYER), ClocheBrumeModel.animations(),
                com.mmorpg.entity.donjon.ClocheBrumeAnims.LENGTH_TICKS, EndCreatureModel.Move.WALK, "racine", 0.0F), "cloche_brume",
                com.mmorpg.entity.donjon.ClocheBrumeAnims.COUNT);
    }

    /** Bulbe a spores de Mycorhize. */
    public static DungeonWeakPointRenderer spore(EntityRendererProvider.Context c) {
        return new DungeonWeakPointRenderer(c, new EndCreatureModel(c.bakeLayer(BulbeSporeModel.LAYER), BulbeSporeModel.animations(),
                com.mmorpg.entity.donjon.BulbeSporeAnims.LENGTH_TICKS, EndCreatureModel.Move.WALK, "racine", 0.0F), "bulbe_spore",
                com.mmorpg.entity.donjon.BulbeSporeAnims.COUNT);
    }

    /** Lys solaire de Ronceraine : clip 1 = ferme, melange selon {@link DungeonWeakPoint#closeAnim} (passe par la vitesse de marche). */
    public static DungeonWeakPointRenderer lily(EntityRendererProvider.Context c) {
        return new DungeonWeakPointRenderer(c, new EndCreatureModel(c.bakeLayer(LysSolaireModel.LAYER), LysSolaireModel.animations(),
                com.mmorpg.entity.donjon.LysSolaireAnims.LENGTH_TICKS, EndCreatureModel.Move.WALK, "racine", 0.0F), "lys_solaire",
                com.mmorpg.entity.donjon.LysSolaireAnims.COUNT) {
            @Override
            public void extractRenderState(DungeonWeakPoint e, EndCreatureRenderState s, float partial) {
                super.extractRenderState(e, s, partial);
                float k = Mth.lerp(partial, e.closeAnimO, e.closeAnim);
                s.walkAnimationSpeed = k / 2.2F;
                s.walkAnimationPos = s.ageInTicks / 0.9F;
            }
        };
    }

    /** Tuyau d'orgue de Vesperal : clip 1 = muet (volet ferme), melange selon {@link DungeonWeakPoint#closeAnim}. */
    public static DungeonWeakPointRenderer pipe(EntityRendererProvider.Context c) {
        return new DungeonWeakPointRenderer(c, new EndCreatureModel(c.bakeLayer(TuyauOrgueModel.LAYER), TuyauOrgueModel.animations(),
                com.mmorpg.entity.donjon.TuyauOrgueAnims.LENGTH_TICKS, EndCreatureModel.Move.WALK, "racine", 0.0F), "tuyau_orgue",
                com.mmorpg.entity.donjon.TuyauOrgueAnims.COUNT) {
            @Override
            public void extractRenderState(DungeonWeakPoint e, EndCreatureRenderState s, float partial) {
                super.extractRenderState(e, s, partial);
                float k = Mth.lerp(partial, e.closeAnimO, e.closeAnim);
                s.walkAnimationSpeed = k / 2.2F;
                s.walkAnimationPos = s.ageInTicks / 0.9F;
            }
        };
    }

    /** Enclume runique de Fornax : clip 1 = garde (marteau leve), melange selon {@link DungeonWeakPoint#closeAnim}. */
    public static DungeonWeakPointRenderer anvil(EntityRendererProvider.Context c) {
        return new DungeonWeakPointRenderer(c, new EndCreatureModel(c.bakeLayer(EnclumeRuniqueModel.LAYER), EnclumeRuniqueModel.animations(),
                com.mmorpg.entity.donjon.EnclumeRuniqueAnims.LENGTH_TICKS, EndCreatureModel.Move.WALK, "racine", 0.0F), "enclume_runique",
                com.mmorpg.entity.donjon.EnclumeRuniqueAnims.COUNT) {
            @Override
            public void extractRenderState(DungeonWeakPoint e, EndCreatureRenderState s, float partial) {
                super.extractRenderState(e, s, partial);
                float k = Mth.lerp(partial, e.closeAnimO, e.closeAnim);
                s.walkAnimationSpeed = k / 2.2F;
                s.walkAnimationPos = s.ageInTicks / 0.9F;
            }
        };
    }

    /** Double spectral d'Ysolde : meme modele, meme ombre et meme lueur que la comtesse (rien ne doit les distinguer). */
    public static DungeonWeakPointRenderer ysoldeDouble(EntityRendererProvider.Context c) {
        DungeonWeakPointRenderer r = new DungeonWeakPointRenderer(c, new EndCreatureModel(c.bakeLayer(YsoldeDoubleModel.LAYER), YsoldeDoubleModel.animations(),
                com.mmorpg.entity.donjon.YsoldeDoubleAnims.LENGTH_TICKS, EndCreatureModel.Move.WALK, "racine", 0.0F), "ysolde_double",
                com.mmorpg.entity.donjon.YsoldeDoubleAnims.COUNT);
        r.shadowRadius = 1.4F;
        return r;
    }

    /** Sceau imperial de Jadeon : flotte dans le dos de l'empereur. */
    public static DungeonWeakPointRenderer jadeSeal(EntityRendererProvider.Context c) {
        DungeonWeakPointRenderer r = new DungeonWeakPointRenderer(c, new EndCreatureModel(c.bakeLayer(SceauJadeModel.LAYER), SceauJadeModel.animations(),
                com.mmorpg.entity.donjon.SceauJadeAnims.LENGTH_TICKS, EndCreatureModel.Move.WALK, "racine", 0.0F), "sceau_jade",
                com.mmorpg.entity.donjon.SceauJadeAnims.COUNT);
        r.shadowRadius = 0.6F;
        return r;
    }

    public DungeonWeakPointRenderer(EntityRendererProvider.Context c, EndCreatureModel model, String key, int count) {
        super(c, model, 0.7F);
        this.texture = MMORPG.id("textures/entity/" + key + "/" + key + ".png");
        this.count = count;
        Identifier GLOW = MMORPG.id("textures/entity/" + key + "/" + key + "_emissive.png");
        this.addLayer(new LivingEntityEmissiveLayer<>(this, state -> GLOW,
                (state, age) -> state.deathTime > 0 ? Math.max(0.0F, 1.0F - state.deathTime / 15.0F)
                        : Mth.clamp(0.7F + 0.3F * state.charge * Mth.sin(age * (0.2F + state.charge * 0.8F)) + 0.2F * state.charge, 0.0F, 1.0F),
                this.getModel(), RenderTypes::entityTranslucentEmissive, false));
    }

    @Override
    public EndCreatureRenderState createRenderState() {
        return new EndCreatureRenderState(count);
    }

    @Override
    public void extractRenderState(DungeonWeakPoint e, EndCreatureRenderState s, float partial) {
        super.extractRenderState(e, s, partial);
        for (int i = 0; i < count; i++) s.anims[i].copyFrom(e.animStates[i]);
        s.charge = e.damageFraction();
        s.deathTime = e.broken() ? e.brokenTicks() + partial : 0.0F;
        s.hasRedOverlay = false;
        s.walkAnimationSpeed = 0.0F;
    }

    @Override
    protected void scale(EndCreatureRenderState state, PoseStack poseStack) {
        poseStack.scale(0.5F, 0.5F, 0.5F);
    }

    @Override
    protected float getFlipDegrees() {
        return 0.0F;
    }

    @Override
    public Identifier getTextureLocation(EndCreatureRenderState state) {
        return texture;
    }
}
