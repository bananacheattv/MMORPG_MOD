// Genere automatiquement par art/mobs_donjons/generer.py laboratoire_acide gelatide - ne pas modifier a la main (relancer le script).
package com.mmorpg.client.model.donjonmob.labo;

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

/** Modele et animations de Gélatide (format Modded Entity de Blockbench, art/mobs_donjons/laboratoire_acide/gelatide/gelatide). */
public final class GelatideModel {
    public static final ModelLayerLocation LAYER = new ModelLayerLocation(MMORPG.id("gelatide"), "main");

    private GelatideModel() {
    }

    public static LayerDefinition createBodyLayer() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        PartDefinition p_racine = root.addOrReplaceChild("racine", CubeListBuilder.create(), PartPose.offset(0F, 24F, 0F));
        PartDefinition p_corps = p_racine.addOrReplaceChild("corps", CubeListBuilder.create().texOffs(0, 36).addBox(-13F, -4F, -13F, 26F, 4F, 26F, new CubeDeformation(0F)).texOffs(0, 0).addBox(-11F, -18F, -11F, 22F, 14F, 22F, new CubeDeformation(0F)).texOffs(0, 66).addBox(-8F, -23F, -8F, 16F, 5F, 16F, new CubeDeformation(0F)).texOffs(16, 87).addBox(-8F, -26F, -5F, 5F, 4F, 5F, new CubeDeformation(0F)).texOffs(68, 87).addBox(-6F, -9F, -11.6F, 12F, 3F, 1F, new CubeDeformation(0F)).texOffs(94, 87).addBox(2F, -10F, -12F, 2F, 2F, 1F, new CubeDeformation(0F)).texOffs(94, 87).addBox(-2F, -10F, -12F, 2F, 2F, 1F, new CubeDeformation(0F)).texOffs(94, 87).addBox(-5F, -10F, -12F, 2F, 2F, 1F, new CubeDeformation(0F)).texOffs(104, 66).addBox(9.5F, -11F, 2F, 3F, 2F, 9F, new CubeDeformation(0F)).texOffs(0, 87).addBox(-14F, -20F, -3F, 4F, 7F, 4F, new CubeDeformation(0F)).texOffs(96, 66).addBox(-8F, -28F, 7F, 2F, 12F, 2F, new CubeDeformation(0F)).texOffs(50, 87).addBox(-10F, -26F, 6.5F, 6F, 2F, 3F, new CubeDeformation(0F)), PartPose.offset(0F, 0F, 0F));
        PartDefinition p_oeil_d = p_corps.addOrReplaceChild("oeil_d", CubeListBuilder.create().texOffs(36, 87).addBox(-2.5F, -2.5F, -1.4F, 5F, 5F, 2F, new CubeDeformation(0F)).texOffs(100, 87).addBox(-1F, -1F, -2F, 2F, 2F, 1F, new CubeDeformation(0F)), PartPose.offset(-4.5F, -14F, -11F));
        PartDefinition p_oeil_g = p_corps.addOrReplaceChild("oeil_g", CubeListBuilder.create().texOffs(36, 87).addBox(-2.5F, -2.5F, -1.4F, 5F, 5F, 2F, new CubeDeformation(0F)).texOffs(100, 87).addBox(-1F, -1F, -2F, 2F, 2F, 1F, new CubeDeformation(0F)), PartPose.offset(4.5F, -14F, -11F));
        PartDefinition p_noyau = p_corps.addOrReplaceChild("noyau", CubeListBuilder.create().texOffs(64, 66).addBox(-4F, -18F, -4F, 8F, 6F, 8F, new CubeDeformation(0F)).texOffs(106, 87).addBox(-2.8F, -15.5F, -4.5F, 2F, 2F, 1F, new CubeDeformation(0F)).texOffs(106, 87).addBox(0.8F, -15.5F, -4.5F, 2F, 2F, 1F, new CubeDeformation(0F)), PartPose.offset(0F, -11F, 0F));
        return LayerDefinition.create(mesh, 128, 128);
    }

    /** Dans l'ordre des indices de GelatideAnims. */
    public static AnimationDefinition[] animations() {
        return new AnimationDefinition[]{
        BlockbenchAnimations.parse(new String[]{
                "corps|r|0,0,0,0,c;0.5,0,0,0,c;1,0,0,0,c;1.5,0,0,0,c;2,0,0,0,c\ncorps|s|0,1,1,1,c;0.5,1.05,0.94,1.05,c;1,1,1,1,c;1.5,0.96,1.05,0.96,c;2,1,1,1,c\nnoyau|r|0,0,0,0,c;0.5,0,-20,8,c;1,0,0,0,c;1.5,0,20,-8,c;2,0,0,0,c\noeil_d|r|0,0,0,0,c;0.5,0,0,0,c;1,0,0,0,c;1.5,0,0,0,c;2,0,0,0,c\noeil_g|r|0,0,0,0,c;0.5,0,0,0,c;1,0,0,0,c;1.5,0,0,0,c;2,0,0,0,c"
        }, 2F, true),
        BlockbenchAnimations.parse(new String[]{
                "corps|p|0,0,0,0,c;0.2,0,2,0,c;0.35,0,5,0,c;0.6,0,0,0,c;0.8,0,0,0,c\ncorps|r|0,0,0,0,c;0.2,-8,0,0,c;0.5,8,0,0,c;0.8,0,0,0,c\ncorps|s|0,1.14,0.82,1.14,c;0.2,0.9,1.14,0.9,c;0.45,0.94,1.08,0.94,c;0.6,1.18,0.8,1.18,c;0.8,1.14,0.82,1.14,c\nnoyau|r|0,0,0,0,c;0.2,0,0,0,c;0.5,0,0,0,c;0.8,0,0,0,c\noeil_d|r|0,0,0,0,c;0.2,0,0,0,c;0.5,0,0,0,c;0.8,0,0,0,c\noeil_g|r|0,0,0,0,c;0.2,0,0,0,c;0.5,0,0,0,c;0.8,0,0,0,c"
        }, 0.8F, true),
        BlockbenchAnimations.parse(new String[]{
                "corps|r|0,0,0,0,l;0.06,-1.04,0,0,l;0.15,-5,0,0,l;0.24,-8.96,0,0,l;0.3,-10,0,0,l;0.55,10,0,0,l;0.72,8.96,0,0,l;0.975,5,0,0,l;1.23,1.04,0,0,l;1.4,0,0,0,l\ncorps|s|0,1,1,1,l;0.06,1.0291,0.9646,1.0291,l;0.15,1.14,0.83,1.14,l;0.24,1.2509,0.6954,1.2509,l;0.3,1.28,0.66,1.28,l;0.33,1.2301,0.7318,1.2301,l;0.375,1.04,1.005,1.04,l;0.42,0.8499,1.2782,0.8499,l;0.45,0.8,1.35,0.8,l;0.55,0.8104,1.3323,0.8104,l;0.7,0.85,1.265,0.85,l;0.85,0.8896,1.1977,0.8896,l;0.95,0.9,1.18,0.9,l;0.97,0.9572,1.1093,0.9572,l;1,1.175,0.84,1.175,l;1.03,1.3928,0.5707,1.3928,l;1.05,1.45,0.5,1.45,l;1.12,1.4032,0.552,1.4032,l;1.225,1.225,0.75,1.225,l;1.33,1.0468,0.948,1.0468,l;1.4,1,1,1,l\nnoyau|r|0,0,0,0,l;0.06,0,0,0,l;0.15,0,0,0,l;0.24,0,0,0,l;0.3,0,0,0,l;0.55,0,0,0,l;0.72,0,0,0,l;0.975,0,0,0,l;1.23,0,0,0,l;1.4,0,0,0,l\noeil_d|r|0,0,0,0,l;0.06,0,0,0,l;0.15,0,0,0,l;0.24,0,0,0,l;0.3,0,0,0,l;0.55,0,0,0,l;0.72,0,0,0,l;0.975,0,0,0,l;1.23,0,0,0,l;1.4,0,0,0,l\noeil_g|r|0,0,0,0,l;0.06,0,0,0,l;0.15,0,0,0,l;0.24,0,0,0,l;0.3,0,0,0,l;0.55,0,0,0,l;0.72,0,0,0,l;0.975,0,0,0,l;1.23,0,0,0,l;1.4,0,0,0,l"
        }, 1.4F, false),
        BlockbenchAnimations.parse(new String[]{
                "corps|r|0,0,0,0,l;0.1,-1.872,0,0,l;0.25,-9,0,0,l;0.4,-16.128,0,0,l;0.5,-18,0,0,l;0.7,20,0,0,l;0.75,18.96,0,0,l;0.825,15,0,0,l;0.9,11.04,0,0,l;0.95,10,0,0,l;1.04,8.96,0,0,l;1.175,5,0,0,l;1.31,1.04,0,0,l;1.4,0,0,0,l\ncorps|s|0,1,1,1,l;0.1,1.0146,1.0042,0.9854,l;0.25,1.07,1.02,0.93,l;0.4,1.1254,1.0358,0.8746,l;0.5,1.14,1.04,0.86,l;0.54,1.1109,1.0275,0.9037,l;0.6,1,0.98,1.07,l;0.66,0.8891,0.9325,1.2363,l;0.7,0.86,0.92,1.28,l;0.76,0.8787,0.9262,1.2509,l;0.85,0.95,0.95,1.14,l;0.94,1.0213,0.9738,1.0291,l;1,1.04,0.98,1,l;1.08,1.0358,0.9821,1,l;1.2,1.02,0.99,1,l;1.32,1.0042,0.9979,1,l;1.4,1,1,1,l\nnoyau|r|0,0,0,0,l;0.1,0,0,0,l;0.25,0,0,0,l;0.4,0,0,0,l;0.5,0,0,0,l;0.7,0,0,0,l;0.75,0,0,0,l;0.825,0,0,0,l;0.9,0,0,0,l;0.95,0,0,0,l;1.04,0,0,0,l;1.175,0,0,0,l;1.31,0,0,0,l;1.4,0,0,0,l\noeil_d|r|0,0,0,0,l;0.1,0,0,0,l;0.25,0,0,0,l;0.4,0,0,0,l;0.5,0,0,0,l;0.7,0,0,0,l;0.75,0,0,0,l;0.825,0,0,0,l;0.9,0,0,0,l;0.95,0,0,0,l;1.04,0,0,0,l;1.175,0,0,0,l;1.31,0,0,0,l;1.4,0,0,0,l\noeil_g|r|0,0,0,0,l;0.1,0,0,0,l;0.25,0,0,0,l;0.4,0,0,0,l;0.5,0,0,0,l;0.7,0,0,0,l;0.75,0,0,0,l;0.825,0,0,0,l;0.9,0,0,0,l;0.95,0,0,0,l;1.04,0,0,0,l;1.175,0,0,0,l;1.31,0,0,0,l;1.4,0,0,0,l"
        }, 1.4F, false),
        BlockbenchAnimations.parse(new String[]{
                "corps|r|0,0,0,0,l;0.2,0,0,3,l;0.3,0,0,-4,l;0.4,0,0,5,l;0.5,0,0,-6,l;0.6,0,0,7,l;0.7,0,0,-8,l;0.8,0,0,9,l;1,0,0,0,l;1.2,0,0,0,l;1.5,0,0,0,l;1.8,0,0,0,l;2,0,0,0,l\ncorps|s|0,1,1,1,l;0.12,0.9844,1.0208,0.9844,l;0.3,0.925,1.1,0.925,l;0.48,0.8656,1.1792,0.8656,l;0.6,0.85,1.2,0.85,l;0.65,0.876,1.2052,0.876,l;0.725,0.975,1.225,0.975,l;0.8,1.074,1.2448,1.074,l;0.85,1.1,1.25,1.1,l;0.88,1.1364,1.1845,1.1364,l;0.925,1.275,0.935,1.275,l;0.97,1.4136,0.6855,1.4136,l;1,1.45,0.62,1.45,l;1.06,1.3928,0.6699,1.3928,l;1.15,1.175,0.86,1.175,l;1.24,0.9572,1.0501,0.9572,l;1.3,0.9,1.1,0.9,l;1.44,0.9104,1.0896,0.9104,l;1.65,0.95,1.05,0.95,l;1.86,0.9896,1.0104,0.9896,l;2,1,1,1,l\nnoyau|r|0,0,0,0,l;0.2,0,0,0,l;0.3,0,-40,0,l;0.4,0,-80,0,l;0.5,0,-120,0,l;0.6,0,-160,0,l;0.7,0,-200,0,l;0.8,0,-240,0,l;1,0,-360,0,l;1.2,0,-360,0,l;1.5,0,-360,0,l;1.8,0,-360,0,l;2,0,-360,0,l\noeil_d|r|0,0,0,0,l;0.2,0,0,0,l;0.3,0,0,0,l;0.4,0,0,0,l;0.5,0,0,0,l;0.6,0,0,0,l;0.7,0,0,0,l;0.8,0,0,0,l;1,0,0,40,l;1.2,0,0,35.84,l;1.5,0,0,20,l;1.8,0,0,4.16,l;2,0,0,0,l\noeil_g|r|0,0,0,0,l;0.2,0,0,0,l;0.3,0,0,0,l;0.4,0,0,0,l;0.5,0,0,0,l;0.6,0,0,0,l;0.7,0,0,0,l;0.8,0,0,0,l;1,0,0,-40,l;1.2,0,0,-35.84,l;1.5,0,0,-20,l;1.8,0,0,-4.16,l;2,0,0,0,l"
        }, 2F, false),
        BlockbenchAnimations.parse(new String[]{
                "corps|r|0,0,0,0,l;0.07,-18,0,8,l;0.1,-15.088,0,6.544,l;0.145,-4,0,1,l;0.19,7.088,0,-4.544,l;0.22,10,0,-6,l;0.266,8.96,0,-5.376,l;0.335,5,0,-3,l;0.404,1.04,0,-0.624,l;0.45,0,0,0,l\ncorps|s|0,1,1,1,l;0.014,1.0208,0.9813,1.0208,l;0.035,1.1,0.91,1.1,l;0.056,1.1792,0.8387,1.1792,l;0.07,1.2,0.82,1.2,l;0.1,1.1688,0.8491,1.1688,l;0.145,1.05,0.96,1.05,l;0.19,0.9312,1.0709,0.9312,l;0.22,0.9,1.1,0.9,l;0.266,0.9104,1.0896,0.9104,l;0.335,0.95,1.05,0.95,l;0.404,0.9896,1.0104,0.9896,l;0.45,1,1,1,l\nnoyau|r|0,0,0,0,l;0.07,0,-40,20,l;0.1,0,-35.84,17.92,l;0.145,0,-20,10,l;0.19,0,-4.16,2.08,l;0.22,0,0,0,l;0.266,0,0,0,l;0.335,0,0,0,l;0.404,0,0,0,l;0.45,0,0,0,l\noeil_d|r|0,0,0,0,l;0.07,0,0,0,l;0.1,0,0,0,l;0.145,0,0,0,l;0.19,0,0,0,l;0.22,0,0,0,l;0.266,0,0,0,l;0.335,0,0,0,l;0.404,0,0,0,l;0.45,0,0,0,l\noeil_g|r|0,0,0,0,l;0.07,0,0,0,l;0.1,0,0,0,l;0.145,0,0,0,l;0.19,0,0,0,l;0.22,0,0,0,l;0.266,0,0,0,l;0.335,0,0,0,l;0.404,0,0,0,l;0.45,0,0,0,l"
        }, 0.45F, false),
        BlockbenchAnimations.parse(new String[]{
                "corps|r|0,0,0,0,l;0.12,0,0,0,l;0.3,0,0,0,l;0.48,0,0,0,l;0.6,0,0,0,l;0.76,0,0,0,l;1,0,0,0,l;1.24,0,0,0,l;1.4,0,0,0,l;1.56,0,0,0,l;1.8,0,0,0,l;2.04,0,0,0,l;2.2,0,0,0,l\ncorps|s|0,1,1,1,l;0.06,0.9844,1.026,0.9844,l;0.15,0.925,1.125,0.925,l;0.24,0.8656,1.224,0.8656,l;0.3,0.85,1.25,0.85,l;0.35,0.8916,1.1928,0.8916,l;0.425,1.05,0.975,1.05,l;0.5,1.2084,0.7572,1.2084,l;0.55,1.25,0.7,1.25,l;0.72,1.2968,0.6501,1.2968,l;0.975,1.475,0.46,1.475,l;1.23,1.6532,0.2699,1.6532,l;1.4,1.7,0.22,1.7,l;1.56,1.7156,0.2096,1.7156,l;1.8,1.775,0.17,1.775,l;2.04,1.8344,0.1304,1.8344,l;2.2,1.85,0.12,1.85,l\nnoyau|p|0,0,0,0,l;0.11,0,0,0,l;0.275,0,0,0,l;0.44,0,0,0,l;0.55,0,0,0,l;0.72,0,-1.872,0,l;0.975,0,-9,0,l;1.23,0,-16.128,0,l;1.4,0,-18,0,l;1.56,0,-18.208,0,l;1.8,0,-19,0,l;2.04,0,-19.792,0,l;2.2,0,-20,0,l\nnoyau|r|0,0,0,0,l;0.12,-3.12,-6.24,4.16,l;0.3,-15,-30,20,l;0.48,-26.88,-53.76,35.84,l;0.6,-30,-60,40,l;0.76,-35.2,-66.24,45.2,l;1,-55,-90,65,l;1.24,-74.8,-113.76,84.8,l;1.4,-80,-120,90,l;1.56,-80,-120,90,l;1.8,-80,-120,90,l;2.04,-80,-120,90,l;2.2,-80,-120,90,l\noeil_d|r|0,0,0,0,l;0.12,0,0,0,l;0.3,0,0,0,l;0.48,0,0,0,l;0.6,0,0,0,l;0.76,0,0,0,l;1,0,0,0,l;1.24,0,0,0,l;1.4,0,0,0,l;1.56,0,0,0,l;1.8,0,0,0,l;2.04,0,0,0,l;2.2,0,0,0,l\noeil_g|r|0,0,0,0,l;0.12,0,0,0,l;0.3,0,0,0,l;0.48,0,0,0,l;0.6,0,0,0,l;0.76,0,0,0,l;1,0,0,0,l;1.24,0,0,0,l;1.4,0,0,0,l;1.56,0,0,0,l;1.8,0,0,0,l;2.04,0,0,0,l;2.2,0,0,0,l"
        }, 2.2F, false)
        };
    }
}
