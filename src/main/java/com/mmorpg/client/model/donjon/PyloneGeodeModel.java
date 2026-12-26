// Genere automatiquement par art/boss_donjons/generer.py pylone_geode - ne pas modifier a la main (relancer le script).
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

/** Modele et animations de Cristal résonnant (format Modded Entity de Blockbench, art/boss_donjons/pylone_geode/pylone_geode). */
public final class PyloneGeodeModel {
    public static final ModelLayerLocation LAYER = new ModelLayerLocation(MMORPG.id("pylone_geode"), "main");

    private PyloneGeodeModel() {
    }

    public static LayerDefinition createBodyLayer() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        PartDefinition p_racine = root.addOrReplaceChild("racine", CubeListBuilder.create(), PartPose.offset(0F, 24F, 0F));
        PartDefinition p_socle = p_racine.addOrReplaceChild("socle", CubeListBuilder.create().texOffs(0, 54).addBox(-13F, -7F, -13F, 26F, 7F, 26F, new CubeDeformation(0F)).texOffs(0, 87).addBox(-9F, -11F, -9F, 18F, 4F, 18F, new CubeDeformation(0F)), PartPose.offset(0F, 0F, 0F));
        PartDefinition p_pointe_0 = p_socle.addOrReplaceChild("pointe_0", CubeListBuilder.create().texOffs(56, 109).addBox(-2F, -10F, -2F, 4F, 10F, 4F, new CubeDeformation(0F)), PartPose.offsetAndRotation(-10F, -7F, 4F, 0.1631F, 0F, 0.3858F));
        PartDefinition p_pointe_1 = p_socle.addOrReplaceChild("pointe_1", CubeListBuilder.create().texOffs(40, 109).addBox(-2F, -13F, -2F, 4F, 13F, 4F, new CubeDeformation(0F)), PartPose.offsetAndRotation(1F, -7F, 11F, 0.4173F, 0F, -0.0359F));
        PartDefinition p_pointe_2 = p_socle.addOrReplaceChild("pointe_2", CubeListBuilder.create().texOffs(56, 109).addBox(-2F, -10F, -2F, 4F, 10F, 4F, new CubeDeformation(0F)), PartPose.offsetAndRotation(11F, -7F, 2F, 0.0948F, 0F, -0.408F));
        PartDefinition p_pointe_3 = p_socle.addOrReplaceChild("pointe_3", CubeListBuilder.create().texOffs(40, 109).addBox(-2F, -13F, -2F, 4F, 13F, 4F, new CubeDeformation(0F)), PartPose.offsetAndRotation(6F, -7F, -9F, -0.3587F, 0F, -0.2163F));
        PartDefinition p_pointe_4 = p_socle.addOrReplaceChild("pointe_4", CubeListBuilder.create().texOffs(56, 109).addBox(-2F, -10F, -2F, 4F, 10F, 4F, new CubeDeformation(0F)), PartPose.offsetAndRotation(-7F, -7F, -8F, -0.3165F, 0F, 0.2744F));
        PartDefinition p_cristal = p_racine.addOrReplaceChild("cristal", CubeListBuilder.create().texOffs(0, 0).addBox(-7F, -18F, -7F, 14F, 40F, 14F, new CubeDeformation(0F)).texOffs(72, 87).addBox(-5F, -26F, -5F, 10F, 8F, 10F, new CubeDeformation(0F)).texOffs(72, 109).addBox(-2F, -33F, -2F, 4F, 7F, 4F, new CubeDeformation(0F)).texOffs(0, 109).addBox(-5F, 22F, -5F, 10F, 7F, 10F, new CubeDeformation(0F)).texOffs(88, 109).addBox(-4F, -2F, -8F, 8F, 8F, 1F, new CubeDeformation(0F)), PartPose.offset(0F, -44F, 0F));
        PartDefinition p_anneau_0 = p_racine.addOrReplaceChild("anneau_0", CubeListBuilder.create().texOffs(106, 109).addBox(-18.5F, -3F, -1.5F, 3F, 5F, 3F, new CubeDeformation(0F)).texOffs(0, 126).addBox(-12.5F, -3F, 11.5F, 3F, 5F, 3F, new CubeDeformation(0F)).texOffs(106, 109).addBox(2.5F, -3F, 15.5F, 3F, 5F, 3F, new CubeDeformation(0F)).texOffs(0, 126).addBox(13.5F, -3F, 5.5F, 3F, 5F, 3F, new CubeDeformation(0F)).texOffs(106, 109).addBox(13.5F, -3F, -8.5F, 3F, 5F, 3F, new CubeDeformation(0F)).texOffs(0, 126).addBox(2.5F, -3F, -18.5F, 3F, 5F, 3F, new CubeDeformation(0F)).texOffs(106, 109).addBox(-12.5F, -3F, -14.5F, 3F, 5F, 3F, new CubeDeformation(0F)), PartPose.offset(0F, -32F, 0F));
        PartDefinition p_anneau_1 = p_racine.addOrReplaceChild("anneau_1", CubeListBuilder.create().texOffs(106, 109).addBox(-14.5F, -3F, -1.5F, 3F, 5F, 3F, new CubeDeformation(0F)).texOffs(0, 126).addBox(-5.5F, -3F, 10.5F, 3F, 5F, 3F, new CubeDeformation(0F)).texOffs(106, 109).addBox(9.5F, -3F, 6.5F, 3F, 5F, 3F, new CubeDeformation(0F)).texOffs(0, 126).addBox(9.5F, -3F, -9.5F, 3F, 5F, 3F, new CubeDeformation(0F)).texOffs(106, 109).addBox(-5.5F, -3F, -13.5F, 3F, 5F, 3F, new CubeDeformation(0F)), PartPose.offset(0F, -54F, 0F));
        return LayerDefinition.create(mesh, 128, 256);
    }

    /** Dans l'ordre des indices de PyloneGeodeAnims. */
    public static AnimationDefinition[] animations() {
        return new AnimationDefinition[]{
        BlockbenchAnimations.parse(new String[]{
                "anneau_0|r|0,0,0,0,l;0.5,0,45,5.6569,l;1,0,90,8,l;1.5,0,135,5.6569,l;2,0,180,0,l;2.5,0,225,-5.6569,l;3,0,270,-8,l;3.5,0,315,-5.6569,l;4,0,360,0,l\nanneau_1|r|0,0,0,0,l;0.5,0,-67.5,-5.6569,l;1,0,-135,-8,l;1.5,0,-202.5,-5.6569,l;2,0,-270,0,l;2.5,0,-337.5,5.6569,l;3,0,-405,8,l;3.5,0,-472.5,5.6569,l;4,0,-540,0,l\ncristal|p|0,0,0,0,c;0.5,0,1.4142,0,c;1,0,2,0,c;1.5,0,1.4142,0,c;2,0,0,0,c;2.5,0,-1.4142,0,c;3,0,-2,0,c;3.5,0,-1.4142,0,c;4,0,0,0,c\ncristal|r|0,0,0,0,l;0.5,0,-45,0,l;1,0,-90,0,l;1.5,0,-135,0,l;2,0,-180,0,l;2.5,0,-225,0,l;3,0,-270,0,l;3.5,0,-315,0,l;4,0,-360,0,l"
        }, 4F, true),
        BlockbenchAnimations.parse(new String[]{
                "anneau_0|r|0,0,0,0,l;0.125,0,45,5.6569,l;0.25,0,90,8,l;0.375,0,135,5.6569,l;0.5,0,180,0,l;0.625,0,225,-5.6569,l;0.75,0,270,-8,l;0.875,0,315,-5.6569,l;1,0,360,0,l\nanneau_0|s|0,0.1,0.1,0.1,l;0.12,0.1936,0.1936,0.1936,l;0.3,0.55,0.55,0.55,l;0.48,0.9064,0.9064,0.9064,l;0.6,1,1,1,l;0.68,1,1,1,l;0.8,1,1,1,l;0.92,1,1,1,l;1,1,1,1,l\nanneau_1|r|0,0,0,0,l;0.125,0,-67.5,-5.6569,l;0.25,0,-135,-8,l;0.375,0,-202.5,-5.6569,l;0.5,0,-270,0,l;0.625,0,-337.5,5.6569,l;0.75,0,-405,8,l;0.875,0,-472.5,5.6569,l;1,0,-540,0,l\nanneau_1|s|0,0.1,0.1,0.1,l;0.12,0.1936,0.1936,0.1936,l;0.3,0.55,0.55,0.55,l;0.48,0.9064,0.9064,0.9064,l;0.6,1,1,1,l;0.68,1,1,1,l;0.8,1,1,1,l;0.92,1,1,1,l;1,1,1,1,l\ncristal|p|0,0,-36,0,l;0.12,0,-31.736,0,l;0.3,0,-15.5,0,l;0.48,0,0.736,0,l;0.6,0,5,0,l;0.68,0,4.48,0,l;0.8,0,2.5,0,l;0.92,0,0.52,0,l;1,0,0,0,l\ncristal|r|0,0,0,0,l;0.125,0,-45,0,l;0.25,0,-90,0,l;0.375,0,-135,0,l;0.5,0,-180,0,l;0.625,0,-225,0,l;0.75,0,-270,0,l;0.875,0,-315,0,l;1,0,-360,0,l\ncristal|s|0,0.1,0.1,0.1,l;0.12,0.2144,0.2144,0.2144,l;0.3,0.65,0.65,0.65,l;0.48,1.0856,1.0856,1.0856,l;0.6,1.2,1.2,1.2,l;0.68,1.1792,1.1792,1.1792,l;0.8,1.1,1.1,1.1,l;0.92,1.0208,1.0208,1.0208,l;1,1,1,1,l"
        }, 1F, false),
        BlockbenchAnimations.parse(new String[]{
                "cristal|r|0,0,0,0,l;0.08,-14,0,-10,l;0.144,-12.544,0,-8.96,l;0.24,-7,0,-5,l;0.336,-1.456,0,-1.04,l;0.4,0,0,0,l\ncristal|s|0,1,1,1,l;0.08,1.14,0.88,1.14,l;0.144,1.1254,0.8925,1.1254,l;0.24,1.07,0.94,1.07,l;0.336,1.0146,0.9875,1.0146,l;0.4,1,1,1,l"
        }, 0.4F, false),
        BlockbenchAnimations.parse(new String[]{
                "anneau_0|s|0,1,1,1,l;0.08,1,1,1,l;0.2,1,1,1,l;0.32,1,1,1,l;0.4,1,1,1,l;0.55,1.8,1.8,1.8,l;0.64,1.6129,1.6129,1.6129,l;0.775,0.9005,0.9005,0.9005,l;0.91,0.1881,0.1881,0.1881,l;1,0.001,0.001,0.001,l\nanneau_1|s|0,1,1,1,l;0.08,1,1,1,l;0.2,1,1,1,l;0.32,1,1,1,l;0.4,1,1,1,l;0.55,1.8,1.8,1.8,l;0.64,1.6129,1.6129,1.6129,l;0.775,0.9005,0.9005,0.9005,l;0.91,0.1881,0.1881,0.1881,l;1,0.001,0.001,0.001,l\ncristal|r|0,0,0,0,l;0.08,0,0,2.6,l;0.2,0,0,12.5,l;0.32,0,0,22.4,l;0.4,0,0,25,l\ncristal|s|0,1,1,1,l;0.08,1.0312,1.0104,1.0312,l;0.2,1.15,1.05,1.15,l;0.32,1.2688,1.0896,1.2688,l;0.4,1.3,1.1,1.3,l;0.55,0.001,0.001,0.001,l;0.64,0.001,0.001,0.001,l;0.775,0.001,0.001,0.001,l;0.91,0.001,0.001,0.001,l;1,0.001,0.001,0.001,l"
        }, 1F, false)
        };
    }
}
