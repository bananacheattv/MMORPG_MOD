// Genere automatiquement par art/boss_donjons/generer.py lys_solaire - ne pas modifier a la main (relancer le script).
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

/** Modele et animations de Lys solaire (format Modded Entity de Blockbench, art/boss_donjons/lys_solaire/lys_solaire). */
public final class LysSolaireModel {
    public static final ModelLayerLocation LAYER = new ModelLayerLocation(MMORPG.id("lys_solaire"), "main");

    private LysSolaireModel() {
    }

    public static LayerDefinition createBodyLayer() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        PartDefinition p_racine = root.addOrReplaceChild("racine", CubeListBuilder.create(), PartPose.offset(0F, 24F, 0F));
        PartDefinition p_tige = p_racine.addOrReplaceChild("tige", CubeListBuilder.create().texOffs(0, 60).addBox(-9F, -4F, -9F, 18F, 4F, 18F, new CubeDeformation(0F)).texOffs(0, 0).addBox(-2F, -58F, -2F, 4F, 56F, 4F, new CubeDeformation(0F)), PartPose.offset(0F, 0F, 0F));
        p_tige.addOrReplaceChild("tige_epine_0_r", CubeListBuilder.create().texOffs(72, 116).addBox(-1F, -2F, -5F, 2F, 2F, 4F, new CubeDeformation(0F)), PartPose.offsetAndRotation(0F, -26F, 0F, 0F, -0.5236F, 0F));
        p_tige.addOrReplaceChild("tige_epine_1_r", CubeListBuilder.create().texOffs(72, 116).addBox(-1F, -2F, -5F, 2F, 2F, 4F, new CubeDeformation(0F)), PartPose.offsetAndRotation(0F, -35F, 0F, 0F, -2.618F, 0F));
        p_tige.addOrReplaceChild("tige_epine_2_r", CubeListBuilder.create().texOffs(72, 116).addBox(-1F, -2F, -5F, 2F, 2F, 4F, new CubeDeformation(0F)), PartPose.offsetAndRotation(0F, -44F, 0F, 0F, -4.7124F, 0F));
        PartDefinition p_feuille_0 = p_tige.addOrReplaceChild("feuille_0", CubeListBuilder.create(), PartPose.offset(0F, -8F, 0F));
        p_feuille_0.addOrReplaceChild("feuille_0_feuille_0_c_r", CubeListBuilder.create().texOffs(36, 0).addBox(-3F, -1F, -22F, 6F, 1F, 22F, new CubeDeformation(0F)), PartPose.offsetAndRotation(0F, 0F, -1F, -0.4887F, 0F, 0F));
        PartDefinition p_feuille_1 = p_tige.addOrReplaceChild("feuille_1", CubeListBuilder.create(), PartPose.offsetAndRotation(0F, -8F, 0F, 0F, -3.1416F, 0F));
        p_feuille_1.addOrReplaceChild("feuille_1_feuille_1_c_r", CubeListBuilder.create().texOffs(72, 60).addBox(-3F, -1F, -20F, 6F, 1F, 20F, new CubeDeformation(0F)), PartPose.offsetAndRotation(0F, 0F, -1F, -0.4887F, 0F, 0F));
        PartDefinition p_feuille_2 = p_tige.addOrReplaceChild("feuille_2", CubeListBuilder.create(), PartPose.offsetAndRotation(0F, -20F, 0F, 0F, -1.5708F, 0F));
        p_feuille_2.addOrReplaceChild("feuille_2_feuille_2_c_r", CubeListBuilder.create().texOffs(0, 82).addBox(-3F, -1F, -18F, 6F, 1F, 18F, new CubeDeformation(0F)), PartPose.offsetAndRotation(0F, 0F, -1F, -0.4887F, 0F, 0F));
        PartDefinition p_feuille_3 = p_tige.addOrReplaceChild("feuille_3", CubeListBuilder.create(), PartPose.offsetAndRotation(0F, -20F, 0F, 0F, -4.7124F, 0F));
        p_feuille_3.addOrReplaceChild("feuille_3_feuille_3_c_r", CubeListBuilder.create().texOffs(48, 82).addBox(-3F, -1F, -18F, 6F, 1F, 18F, new CubeDeformation(0F)), PartPose.offsetAndRotation(0F, 0F, -1F, -0.4887F, 0F, 0F));
        PartDefinition p_feuille_4 = p_tige.addOrReplaceChild("feuille_4", CubeListBuilder.create(), PartPose.offsetAndRotation(0F, -34F, 0F, 0F, -0.7854F, 0F));
        p_feuille_4.addOrReplaceChild("feuille_4_feuille_4_c_r", CubeListBuilder.create().texOffs(0, 101).addBox(-3F, -1F, -14F, 6F, 1F, 14F, new CubeDeformation(0F)), PartPose.offsetAndRotation(0F, 0F, -1F, -0.4887F, 0F, 0F));
        PartDefinition p_feuille_5 = p_tige.addOrReplaceChild("feuille_5", CubeListBuilder.create(), PartPose.offsetAndRotation(0F, -34F, 0F, 0F, -3.927F, 0F));
        p_feuille_5.addOrReplaceChild("feuille_5_feuille_5_c_r", CubeListBuilder.create().texOffs(40, 101).addBox(-3F, -1F, -14F, 6F, 1F, 14F, new CubeDeformation(0F)), PartPose.offsetAndRotation(0F, 0F, -1F, -0.4887F, 0F, 0F));
        PartDefinition p_feuille_6 = p_tige.addOrReplaceChild("feuille_6", CubeListBuilder.create(), PartPose.offsetAndRotation(0F, -46F, 0F, 0F, -2.3562F, 0F));
        p_feuille_6.addOrReplaceChild("feuille_6_feuille_6_c_r", CubeListBuilder.create().texOffs(0, 116).addBox(-3F, -1F, -10F, 6F, 1F, 10F, new CubeDeformation(0F)), PartPose.offsetAndRotation(0F, 0F, -1F, -0.4887F, 0F, 0F));
        PartDefinition p_fleur = p_racine.addOrReplaceChild("fleur", CubeListBuilder.create().texOffs(80, 101).addBox(-5F, -3F, -5F, 10F, 5F, 10F, new CubeDeformation(0F)).texOffs(32, 116).addBox(-3F, -7F, -3F, 6F, 5F, 6F, new CubeDeformation(0F)).texOffs(56, 116).addBox(1.5F, -14F, -2.5F, 1F, 9F, 1F, new CubeDeformation(0F)).texOffs(84, 116).addBox(1F, -16F, -3F, 2F, 2F, 2F, new CubeDeformation(0F)).texOffs(56, 116).addBox(-2.5F, -14F, -1.5F, 1F, 9F, 1F, new CubeDeformation(0F)).texOffs(84, 116).addBox(-3F, -16F, -2F, 2F, 2F, 2F, new CubeDeformation(0F)).texOffs(56, 116).addBox(-0.5F, -14F, 1.5F, 1F, 9F, 1F, new CubeDeformation(0F)).texOffs(84, 116).addBox(-1F, -16F, 1F, 2F, 2F, 2F, new CubeDeformation(0F)).texOffs(56, 116).addBox(1.5F, -14F, 0.5F, 1F, 9F, 1F, new CubeDeformation(0F)).texOffs(84, 116).addBox(1F, -16F, 0F, 2F, 2F, 2F, new CubeDeformation(0F)).texOffs(56, 116).addBox(-2.5F, -14F, 1.5F, 1F, 9F, 1F, new CubeDeformation(0F)).texOffs(84, 116).addBox(-3F, -16F, 1F, 2F, 2F, 2F, new CubeDeformation(0F)), PartPose.offset(0F, -58F, 0F));
        PartDefinition p_petale_0 = p_fleur.addOrReplaceChild("petale_0", CubeListBuilder.create(), PartPose.offset(0F, -2F, 0F));
        p_petale_0.addOrReplaceChild("petale_0_petale_0_c_r", CubeListBuilder.create().texOffs(16, 0).addBox(-4F, -22F, -2F, 8F, 22F, 2F, new CubeDeformation(0F)), PartPose.offsetAndRotation(0F, 0F, -3F, 0.8378F, 0F, 0F));
        p_petale_0.addOrReplaceChild("petale_0_petale_0_bout_r", CubeListBuilder.create().texOffs(60, 116).addBox(-2F, -26F, -3F, 4F, 5F, 2F, new CubeDeformation(0F)), PartPose.offsetAndRotation(0F, 0F, -3F, 0.8378F, 0F, 0F));
        PartDefinition p_petale_1 = p_fleur.addOrReplaceChild("petale_1", CubeListBuilder.create(), PartPose.offsetAndRotation(0F, -2F, 0F, 0F, -1.0472F, 0F));
        p_petale_1.addOrReplaceChild("petale_1_petale_1_c_r", CubeListBuilder.create().texOffs(16, 0).addBox(-4F, -22F, -2F, 8F, 22F, 2F, new CubeDeformation(0F)), PartPose.offsetAndRotation(0F, 0F, -3F, 0.8378F, 0F, 0F));
        p_petale_1.addOrReplaceChild("petale_1_petale_1_bout_r", CubeListBuilder.create().texOffs(60, 116).addBox(-2F, -26F, -3F, 4F, 5F, 2F, new CubeDeformation(0F)), PartPose.offsetAndRotation(0F, 0F, -3F, 0.8378F, 0F, 0F));
        PartDefinition p_petale_2 = p_fleur.addOrReplaceChild("petale_2", CubeListBuilder.create(), PartPose.offsetAndRotation(0F, -2F, 0F, 0F, -2.0944F, 0F));
        p_petale_2.addOrReplaceChild("petale_2_petale_2_c_r", CubeListBuilder.create().texOffs(16, 0).addBox(-4F, -22F, -2F, 8F, 22F, 2F, new CubeDeformation(0F)), PartPose.offsetAndRotation(0F, 0F, -3F, 0.8378F, 0F, 0F));
        p_petale_2.addOrReplaceChild("petale_2_petale_2_bout_r", CubeListBuilder.create().texOffs(60, 116).addBox(-2F, -26F, -3F, 4F, 5F, 2F, new CubeDeformation(0F)), PartPose.offsetAndRotation(0F, 0F, -3F, 0.8378F, 0F, 0F));
        PartDefinition p_petale_3 = p_fleur.addOrReplaceChild("petale_3", CubeListBuilder.create(), PartPose.offsetAndRotation(0F, -2F, 0F, 0F, -3.1416F, 0F));
        p_petale_3.addOrReplaceChild("petale_3_petale_3_c_r", CubeListBuilder.create().texOffs(16, 0).addBox(-4F, -22F, -2F, 8F, 22F, 2F, new CubeDeformation(0F)), PartPose.offsetAndRotation(0F, 0F, -3F, 0.8378F, 0F, 0F));
        p_petale_3.addOrReplaceChild("petale_3_petale_3_bout_r", CubeListBuilder.create().texOffs(60, 116).addBox(-2F, -26F, -3F, 4F, 5F, 2F, new CubeDeformation(0F)), PartPose.offsetAndRotation(0F, 0F, -3F, 0.8378F, 0F, 0F));
        PartDefinition p_petale_4 = p_fleur.addOrReplaceChild("petale_4", CubeListBuilder.create(), PartPose.offsetAndRotation(0F, -2F, 0F, 0F, -4.1888F, 0F));
        p_petale_4.addOrReplaceChild("petale_4_petale_4_c_r", CubeListBuilder.create().texOffs(16, 0).addBox(-4F, -22F, -2F, 8F, 22F, 2F, new CubeDeformation(0F)), PartPose.offsetAndRotation(0F, 0F, -3F, 0.8378F, 0F, 0F));
        p_petale_4.addOrReplaceChild("petale_4_petale_4_bout_r", CubeListBuilder.create().texOffs(60, 116).addBox(-2F, -26F, -3F, 4F, 5F, 2F, new CubeDeformation(0F)), PartPose.offsetAndRotation(0F, 0F, -3F, 0.8378F, 0F, 0F));
        PartDefinition p_petale_5 = p_fleur.addOrReplaceChild("petale_5", CubeListBuilder.create(), PartPose.offsetAndRotation(0F, -2F, 0F, 0F, -5.236F, 0F));
        p_petale_5.addOrReplaceChild("petale_5_petale_5_c_r", CubeListBuilder.create().texOffs(16, 0).addBox(-4F, -22F, -2F, 8F, 22F, 2F, new CubeDeformation(0F)), PartPose.offsetAndRotation(0F, 0F, -3F, 0.8378F, 0F, 0F));
        p_petale_5.addOrReplaceChild("petale_5_petale_5_bout_r", CubeListBuilder.create().texOffs(60, 116).addBox(-2F, -26F, -3F, 4F, 5F, 2F, new CubeDeformation(0F)), PartPose.offsetAndRotation(0F, 0F, -3F, 0.8378F, 0F, 0F));
        return LayerDefinition.create(mesh, 128, 128);
    }

    /** Dans l'ordre des indices de LysSolaireAnims. */
    public static AnimationDefinition[] animations() {
        return new AnimationDefinition[]{
        BlockbenchAnimations.parse(new String[]{
                "fleur|r|0,0,0,3,c;1.5,0,0,-3,c;3,0,0,3,c\nfleur|s|0,1,1,1,c;1.5,1.05,1.05,1.05,c;3,1,1,1,c\npetale_0|r|0,0,0,0,c;1.5,6,0,0,c;3,0,0,0,c\npetale_1|r|0,0,0,0,c;1.5,6,0,0,c;3,0,0,0,c\npetale_2|r|0,0,0,0,c;1.5,6,0,0,c;3,0,0,0,c\npetale_3|r|0,0,0,0,c;1.5,6,0,0,c;3,0,0,0,c\npetale_4|r|0,0,0,0,c;1.5,6,0,0,c;3,0,0,0,c\npetale_5|r|0,0,0,0,c;1.5,6,0,0,c;3,0,0,0,c"
        }, 3F, true),
        BlockbenchAnimations.parse(new String[]{
                "fleur|s|0,0.92,0.92,0.92,c;2,0.92,0.92,0.92,c\npetale_0|r|0,-40,0,0,c;1,-37,0,0,c;2,-40,0,0,c\npetale_1|r|0,-40,0,0,c;1,-37,0,0,c;2,-40,0,0,c\npetale_2|r|0,-40,0,0,c;1,-37,0,0,c;2,-40,0,0,c\npetale_3|r|0,-40,0,0,c;1,-37,0,0,c;2,-40,0,0,c\npetale_4|r|0,-40,0,0,c;1,-37,0,0,c;2,-40,0,0,c\npetale_5|r|0,-40,0,0,c;1,-37,0,0,c;2,-40,0,0,c"
        }, 2F, true),
        BlockbenchAnimations.parse(new String[]{
                "fleur|r|0,0,0,0,l;0.06,-12,0,14,l;0.098,-10.336,0,11.92,l;0.155,-4,0,4,l;0.212,2.336,0,-3.92,l;0.25,4,0,-6,l;0.3,3.584,0,-5.376,l;0.375,2,0,-3,l;0.45,0.416,0,-0.624,l;0.5,0,0,0,l\nfleur|s|0,1,1,1,l;0.06,1.12,0.9,1.12,l;0.148,1.1075,0.9104,1.1075,l;0.28,1.06,0.95,1.06,l;0.412,1.0125,0.9896,1.0125,l;0.5,1,1,1,l"
        }, 0.5F, false),
        BlockbenchAnimations.parse(new String[]{
                "fleur|s|0,1,1,1,l;0.2,1.35,1.35,1.35,l;0.3,0.001,0.001,0.001,l;0.44,0.001,0.001,0.001,l;0.65,0.001,0.001,0.001,l;0.86,0.001,0.001,0.001,l;1,0.001,0.001,0.001,l\ntige|p|0,0,0,0,l;0.06,0,0,0,l;0.15,0,0,0,l;0.24,0,0,0,l;0.3,0,0,0,l;0.44,0,-3.12,0,l;0.65,0,-15,0,l;0.86,0,-26.88,0,l;1,0,-30,0,l\ntige|r|0,0,0,0,l;0.06,0,0,1.04,l;0.15,0,0,5,l;0.24,0,0,8.96,l;0.3,0,0,10,l;0.44,-4.16,0,15.2,l;0.65,-20,0,35,l;0.86,-35.84,0,54.8,l;1,-40,0,60,l"
        }, 1F, false)
        };
    }
}
