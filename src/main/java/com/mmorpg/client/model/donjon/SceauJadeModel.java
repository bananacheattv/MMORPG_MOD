// Genere automatiquement par art/boss_donjons/generer.py sceau_jade - ne pas modifier a la main (relancer le script).
package com.mmorpg.client.model.donjon;

import com.mmorpg.MMORPG;
import com.mmorpg.client.model.BlockbenchAnimations;
import net.minecraft.client.animation.AnimationDefinition;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeDeformation;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;

/** Modele et animations de Sceau impérial de jade (format Modded Entity de Blockbench, art/boss_donjons/sceau_jade/sceau_jade). */
public final class SceauJadeModel {
    public static final ModelLayerLocation LAYER = new ModelLayerLocation(MMORPG.id("sceau_jade"), "main");

    private SceauJadeModel() {
    }

    public static LayerDefinition createBodyLayer() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        PartDefinition p_racine = root.addOrReplaceChild("racine", CubeListBuilder.create(), PartPose.offset(0F, 24F, 0F));
        PartDefinition p_sceau = p_racine.addOrReplaceChild("sceau", CubeListBuilder.create().texOffs(0, 0).addBox(-9F, 0F, -9F, 18F, 12F, 18F, new CubeDeformation(0F)).texOffs(0, 30).addBox(-9.5F, 0F, -9.5F, 19F, 2F, 19F, new CubeDeformation(0F)).texOffs(0, 51).addBox(-9.5F, 10F, -9.5F, 19F, 2F, 19F, new CubeDeformation(0F)).texOffs(56, 72).addBox(-7F, 12F, -7F, 14F, 1F, 14F, new CubeDeformation(0F)).texOffs(0, 72).addBox(-7F, -3F, -7F, 14F, 3F, 14F, new CubeDeformation(0F)), PartPose.offset(0F, -22F, 0F));
        PartDefinition p_dragon = p_sceau.addOrReplaceChild("dragon", CubeListBuilder.create().texOffs(52, 89).addBox(-3F, -10F, -3F, 6F, 6F, 6F, new CubeDeformation(0F)), PartPose.offset(0F, -3F, 0F));
        p_dragon.addOrReplaceChild("dragon_anneau_0_r", CubeListBuilder.create().texOffs(76, 89).addBox(-3F, -3F, -3F, 6F, 5F, 6F, new CubeDeformation(0F)), PartPose.offset(4F, -2F, -4F));
        p_dragon.addOrReplaceChild("dragon_anneau_1_r", CubeListBuilder.create().texOffs(76, 89).addBox(-3F, -3F, -3F, 6F, 5F, 6F, new CubeDeformation(0F)), PartPose.offsetAndRotation(-4F, -2F, -4F, 0F, -1.5708F, 0F));
        p_dragon.addOrReplaceChild("dragon_anneau_2_r", CubeListBuilder.create().texOffs(76, 89).addBox(-3F, -3F, -3F, 6F, 5F, 6F, new CubeDeformation(0F)), PartPose.offsetAndRotation(-4F, -2F, 4F, 0F, -3.1416F, 0F));
        p_dragon.addOrReplaceChild("dragon_anneau_3_r", CubeListBuilder.create().texOffs(76, 89).addBox(-3F, -3F, -3F, 6F, 5F, 6F, new CubeDeformation(0F)), PartPose.offsetAndRotation(4F, -2F, 4F, 0F, -4.7124F, 0F));
        p_dragon.addOrReplaceChild("dragon_cou_r", CubeListBuilder.create().texOffs(100, 89).addBox(-2F, -7F, -2F, 4F, 7F, 4F, new CubeDeformation(0F)), PartPose.offsetAndRotation(0F, -9F, -3F, 0.3491F, 0F, 0F));
        p_dragon.addOrReplaceChild("dragon_tete_r", CubeListBuilder.create().texOffs(0, 89).addBox(-3F, -4F, -5F, 6F, 5F, 8F, new CubeDeformation(0F)), PartPose.offsetAndRotation(0F, -15F, -5F, 0.1745F, 0F, 0F));
        p_dragon.addOrReplaceChild("dragon_machoire_r", CubeListBuilder.create().texOffs(32, 102).addBox(-2.5F, 1F, -6F, 5F, 2F, 5F, new CubeDeformation(0F)), PartPose.offsetAndRotation(0F, -15F, -5F, 0.1745F, 0F, 0F));
        p_dragon.addOrReplaceChild("dragon_yeux_r", CubeListBuilder.create().texOffs(68, 102).addBox(-3.5F, -2F, -3F, 7F, 1F, 2F, new CubeDeformation(0F)), PartPose.offsetAndRotation(0F, -15F, -5F, 0.1745F, 0F, 0F));
        p_dragon.addOrReplaceChild("dragon_crete_r", CubeListBuilder.create().texOffs(28, 89).addBox(-0.5F, -7F, -2F, 1F, 4F, 9F, new CubeDeformation(0F)), PartPose.offsetAndRotation(0F, -15F, -5F, 0.1745F, 0F, 0F));
        p_dragon.addOrReplaceChild("dragon_corne_1_r", CubeListBuilder.create().texOffs(64, 102).addBox(-0.5F, -4F, 0F, 1F, 4F, 1F, new CubeDeformation(0F)), PartPose.offsetAndRotation(-2F, -18F, -4F, 0.5236F, 0F, 0.3491F));
        p_dragon.addOrReplaceChild("dragon_corne__1_r", CubeListBuilder.create().texOffs(64, 102).addBox(-0.5F, -4F, 0F, 1F, 4F, 1F, new CubeDeformation(0F)), PartPose.offsetAndRotation(2F, -18F, -4F, 0.5236F, 0F, -0.3491F));
        p_dragon.addOrReplaceChild("dragon_queue_r", CubeListBuilder.create().texOffs(0, 102).addBox(-2F, -2F, -1F, 3F, 3F, 7F, new CubeDeformation(0F)), PartPose.offsetAndRotation(-3F, -2F, 6F, 0F, -0.6981F, 0F));
        PartDefinition p_gland = p_sceau.addOrReplaceChild("gland", CubeListBuilder.create().texOffs(48, 89).addBox(-1.5F, 0F, -0.5F, 1F, 12F, 1F, new CubeDeformation(0F)).texOffs(52, 102).addBox(-2.5F, 9F, -1.5F, 3F, 3F, 3F, new CubeDeformation(0F)).texOffs(20, 102).addBox(-2.5F, 12F, -1.5F, 3F, 6F, 3F, new CubeDeformation(0F)), PartPose.offset(-9F, 4F, 0F));
        return LayerDefinition.create(mesh, 128, 128);
    }

    /** Dans l'ordre des indices de SceauJadeAnims. */
    public static AnimationDefinition[] animations() {
        return new AnimationDefinition[]{
        BlockbenchAnimations.parse(new String[]{
                "gland|r|0,0,0,0,c;0.1875,0,0,7.0711,c;0.375,0,0,10,c;0.5625,0,0,7.0711,c;0.75,0,0,0,c;0.9375,0,0,-7.0711,c;1.125,0,0,-10,c;1.3125,0,0,-7.0711,c;1.5,0,0,0,c\nsceau|p|0,0,0,0,c;1.5,0,3,0,c;3,0,0,0,c\nsceau|r|0,0,0,0,l;3,0,-90,0,l"
        }, 3F, true),
        BlockbenchAnimations.parse(new String[]{
                "racine|r|0,0,0,0,l;0.2,0,-37.44,0,l;0.5,0,-180,0,l;0.8,0,-322.56,0,l;1,0,-360,0,l\nracine|s|0,0.05,0.05,0.05,l;0.12,0.1644,0.1644,0.1644,l;0.3,0.6,0.6,0.6,l;0.48,1.0356,1.0356,1.0356,l;0.6,1.15,1.15,1.15,l;0.68,1.1344,1.1344,1.1344,l;0.8,1.075,1.075,1.075,l;0.92,1.0156,1.0156,1.0156,l;1,1,1,1,l"
        }, 1F, false),
        BlockbenchAnimations.parse(new String[]{
                "dragon|r|0,0,0,0,l;0.08,20,0,0,l;0.164,17.92,0,0,l;0.29,10,0,0,l;0.416,2.08,0,0,l;0.5,0,0,0,l\nracine|s|0,1,1,1,l;0.06,1.12,1.12,1.12,l;0.148,1.1075,1.1075,1.1075,l;0.28,1.06,1.06,1.06,l;0.412,1.0125,1.0125,1.0125,l;0.5,1,1,1,l\nsceau|r|0,0,0,0,l;0.05,-8,0,6,l;0.15,6,0,-5,l;0.25,-4,0,3,l;0.3,-3.584,0,2.688,l;0.375,-2,0,1.5,l;0.45,-0.416,0,0.312,l;0.5,0,0,0,l"
        }, 0.5F, false),
        BlockbenchAnimations.parse(new String[]{
                "racine|s|0,1,1,1,l;0.06,1.026,1.026,1.026,l;0.15,1.125,1.125,1.125,l;0.24,1.224,1.224,1.224,l;0.3,1.25,1.25,1.25,l;0.45,0.01,0.01,0.01,l;0.52,0.01,0.01,0.01,l;0.625,0.01,0.01,0.01,l;0.73,0.01,0.01,0.01,l;0.8,0.01,0.01,0.01,l\nsceau|r|0,0,0,0,l;0.06,0,-12.48,0,l;0.15,0,-60,0,l;0.24,0,-107.52,0,l;0.3,0,-120,0,l"
        }, 0.8F, false)
        };
    }
}
