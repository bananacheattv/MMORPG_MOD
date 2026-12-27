// Genere automatiquement par art/boss_donjons/generer.py bulbe_spore - ne pas modifier a la main (relancer le script).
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

/** Modele et animations de Bulbe à spores (format Modded Entity de Blockbench, art/boss_donjons/bulbe_spore/bulbe_spore). */
public final class BulbeSporeModel {
    public static final ModelLayerLocation LAYER = new ModelLayerLocation(MMORPG.id("bulbe_spore"), "main");

    private BulbeSporeModel() {
    }

    public static LayerDefinition createBodyLayer() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        PartDefinition p_racine = root.addOrReplaceChild("racine", CubeListBuilder.create(), PartPose.offset(0F, 24F, 0F));
        PartDefinition p_tige = p_racine.addOrReplaceChild("tige", CubeListBuilder.create().texOffs(0, 141).addBox(-10F, -5F, -10F, 20F, 5F, 20F, new CubeDeformation(0F)).texOffs(56, 202).addBox(10F, -5F, -12F, 2F, 5F, 2F, new CubeDeformation(0F)).texOffs(86, 187).addBox(7F, -7F, -15F, 8F, 2F, 8F, new CubeDeformation(0F)).texOffs(64, 202).addBox(-13F, -4F, -10F, 2F, 4F, 2F, new CubeDeformation(0F)).texOffs(0, 202).addBox(-15F, -6F, -12F, 6F, 2F, 6F, new CubeDeformation(0F)).texOffs(24, 202).addBox(-10F, -6F, 11F, 2F, 6F, 2F, new CubeDeformation(0F)).texOffs(86, 187).addBox(-13F, -8F, 8F, 8F, 2F, 8F, new CubeDeformation(0F)), PartPose.offset(0F, 0F, 0F));
        p_tige.addOrReplaceChild("tige_racine_0_r", CubeListBuilder.create().texOffs(0, 50).addBox(-2.5F, -34F, -2.5F, 5F, 34F, 5F, new CubeDeformation(0F)), PartPose.offsetAndRotation(5F, -2F, -4F, 0.1745F, 0F, 0.1396F));
        p_tige.addOrReplaceChild("tige_racine_1_r", CubeListBuilder.create().texOffs(20, 50).addBox(-2.5F, -34F, -2.5F, 5F, 34F, 5F, new CubeDeformation(0F)), PartPose.offsetAndRotation(-5F, -2F, -3F, 0.1396F, 0F, -0.1745F));
        p_tige.addOrReplaceChild("tige_racine_2_r", CubeListBuilder.create().texOffs(0, 50).addBox(-2.5F, -34F, -2.5F, 5F, 34F, 5F, new CubeDeformation(0F)), PartPose.offsetAndRotation(0F, -2F, 6F, -0.2094F, 0F, 0F));
        p_tige.addOrReplaceChild("tige_racine_3_r", CubeListBuilder.create().texOffs(20, 50).addBox(-2.5F, -34F, -2.5F, 5F, 34F, 5F, new CubeDeformation(0F)), PartPose.offsetAndRotation(6F, -2F, 5F, -0.1745F, 0F, 0.2094F));
        p_tige.addOrReplaceChild("tige_racine_4_r", CubeListBuilder.create().texOffs(0, 50).addBox(-2.5F, -34F, -2.5F, 5F, 34F, 5F, new CubeDeformation(0F)), PartPose.offsetAndRotation(-6F, -2F, 5F, -0.1396F, 0F, -0.2094F));
        p_tige.addOrReplaceChild("tige_pied_racine_0_r", CubeListBuilder.create().texOffs(0, 187).addBox(-2F, -3F, -2F, 4F, 3F, 12F, new CubeDeformation(0F)), PartPose.offsetAndRotation(12F, 0F, -8F, 0F, -0.6981F, 0F));
        p_tige.addOrReplaceChild("tige_pied_racine_1_r", CubeListBuilder.create().texOffs(32, 187).addBox(-2F, -3F, -2F, 4F, 3F, 10F, new CubeDeformation(0F)), PartPose.offsetAndRotation(-12F, 0F, -6F, 0F, 0.6981F, 0F));
        p_tige.addOrReplaceChild("tige_pied_racine_2_r", CubeListBuilder.create().texOffs(0, 187).addBox(-2F, -3F, -2F, 4F, 3F, 12F, new CubeDeformation(0F)), PartPose.offsetAndRotation(0F, 0F, 13F, 0F, -3.1416F, 0F));
        p_tige.addOrReplaceChild("tige_pied_racine_3_r", CubeListBuilder.create().texOffs(60, 187).addBox(-2F, -3F, -2F, 4F, 3F, 9F, new CubeDeformation(0F)), PartPose.offsetAndRotation(12F, 0F, 8F, 0F, -2.4435F, 0F));
        p_tige.addOrReplaceChild("tige_pied_racine_4_r", CubeListBuilder.create().texOffs(32, 187).addBox(-2F, -3F, -2F, 4F, 3F, 10F, new CubeDeformation(0F)), PartPose.offsetAndRotation(-11F, 0F, 9F, 0F, 2.4435F, 0F));
        PartDefinition p_bulbe = p_racine.addOrReplaceChild("bulbe", CubeListBuilder.create().texOffs(0, 0).addBox(-14F, -24F, -14F, 28F, 22F, 28F, new CubeDeformation(0F)).texOffs(40, 50).addBox(-11F, -30F, -11F, 22F, 6F, 22F, new CubeDeformation(0F)).texOffs(0, 115).addBox(-11F, -2F, -11F, 22F, 4F, 22F, new CubeDeformation(0F)).texOffs(80, 166).addBox(-6F, -33F, -6F, 12F, 3F, 12F, new CubeDeformation(0F)).texOffs(32, 202).addBox(-3F, -33.5F, -3F, 6F, 1F, 6F, new CubeDeformation(0F)).texOffs(72, 202).addBox(14F, -13F, -4F, 1F, 3F, 3F, new CubeDeformation(0F)).texOffs(80, 202).addBox(-14F, -17F, 2F, 1F, 3F, 3F, new CubeDeformation(0F)).texOffs(98, 202).addBox(1F, -21F, -15F, 3F, 3F, 1F, new CubeDeformation(0F)).texOffs(88, 202).addBox(-8F, -10F, 14F, 4F, 4F, 1F, new CubeDeformation(0F)).texOffs(114, 202).addBox(14F, -22F, 6F, 1F, 2F, 2F, new CubeDeformation(0F)).texOffs(106, 202).addBox(-11F, -24F, -12F, 2F, 2F, 2F, new CubeDeformation(0F)).texOffs(0, 89).addBox(-12F, -1F, -12F, 24F, 2F, 24F, new CubeDeformation(0F)).texOffs(0, 166).addBox(-10F, 1.5F, -10F, 20F, 1F, 20F, new CubeDeformation(0F)), PartPose.offset(0F, -34F, 0F));
        return LayerDefinition.create(mesh, 128, 256);
    }

    /** Dans l'ordre des indices de BulbeSporeAnims. */
    public static AnimationDefinition[] animations() {
        return new AnimationDefinition[]{
        BlockbenchAnimations.parse(new String[]{
                "bulbe|r|0,0,0,3,c;1.2,0,0,-3,c;2.4,0,0,3,c\nbulbe|s|0,1,1,1,c;0.3,1.08,1.08,1.08,c;0.6,1,1,1,c;0.8,1.05,1.05,1.05,c;1.2,1,1,1,c;2.4,1,1,1,c"
        }, 2.4F, true),
        BlockbenchAnimations.parse(new String[]{
                "bulbe|p|0,0,-60,0,l;0.1,0,-54.384,0,l;0.25,0,-33,0,l;0.4,0,-11.616,0,l;0.5,0,-6,0,l;0.55,0,-5.064,0,l;0.625,0,-1.5,0,l;0.7,0,2.064,0,l;0.75,0,3,0,l;0.8,0,2.688,0,l;0.875,0,1.5,0,l;0.95,0,0.312,0,l;1,0,0,0,l\nbulbe|s|0,0.3,0.3,0.3,l;0.12,0.352,0.352,0.352,l;0.3,0.55,0.55,0.55,l;0.48,0.748,0.748,0.748,l;0.6,0.8,0.8,0.8,l;0.64,0.8416,0.8416,0.8416,l;0.7,1,1,1,l;0.76,1.1584,1.1584,1.1584,l;0.8,1.2,1.2,1.2,l;0.84,1.1792,1.1792,1.1792,l;0.9,1.1,1.1,1.1,l;0.96,1.0208,1.0208,1.0208,l;1,1,1,1,l\ntige|p|0,0,-40,0,l;0.1,0,-35.632,0,l;0.25,0,-19,0,l;0.4,0,-2.368,0,l;0.5,0,2,0,l;0.55,0,1.792,0,l;0.625,0,1,0,l;0.7,0,0.208,0,l;0.75,0,0,0,l;0.8,0,0,0,l;0.875,0,0,0,l;0.95,0,0,0,l;1,0,0,0,l"
        }, 1F, false),
        BlockbenchAnimations.parse(new String[]{
                "bulbe|r|0,0,0,0,l;0.06,-10,0,12,l;0.098,-8.544,0,10.128,l;0.155,-3,0,3,l;0.212,2.544,0,-4.128,l;0.25,4,0,-6,l;0.3,3.584,0,-5.376,l;0.375,2,0,-3,l;0.45,0.416,0,-0.624,l;0.5,0,0,0,l\nbulbe|s|0,1,1,1,l;0.06,1.15,0.85,1.15,l;0.088,1.1261,0.876,1.1261,l;0.13,1.035,0.975,1.035,l;0.172,0.9439,1.074,0.9439,l;0.2,0.92,1.1,0.92,l;0.26,0.9283,1.0896,0.9283,l;0.35,0.96,1.05,0.96,l;0.44,0.9917,1.0104,0.9917,l;0.5,1,1,1,l"
        }, 0.5F, false),
        BlockbenchAnimations.parse(new String[]{
                "bulbe|s|0,1,1,1,l;0.25,1.4,1.4,1.4,l;0.32,0.001,0.001,0.001,l;0.456,0.001,0.001,0.001,l;0.66,0.001,0.001,0.001,l;0.864,0.001,0.001,0.001,l;1,0.001,0.001,0.001,l\ntige|p|0,0,0,0,l;0.06,0,0,0,l;0.15,0,0,0,l;0.24,0,0,0,l;0.3,0,0,0,l;0.44,0,-3.744,0,l;0.65,0,-18,0,l;0.86,0,-32.256,0,l;1,0,-36,0,l\ntige|r|0,0,0,0,l;0.06,0,0,0.624,l;0.15,0,0,3,l;0.24,0,0,5.376,l;0.3,0,0,6,l;0.44,-1.456,0,7.456,l;0.65,-7,0,13,l;0.86,-12.544,0,18.544,l;1,-14,0,20,l"
        }, 1F, false)
        };
    }
}
