// Genere automatiquement par art/famille_end/generer.py ancre_neant - ne pas modifier a la main (relancer le script).
package com.mmorpg.client.model.end;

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

/** Modele et animations de Cristal d'ancrage du Néant (format Modded Entity de Blockbench, art/famille_end/ancre_neant/ancre_neant). */
public final class AncreNeantModel {
    public static final ModelLayerLocation LAYER = new ModelLayerLocation(MMORPG.id("ancre_neant"), "main");

    private AncreNeantModel() {
    }

    public static LayerDefinition createBodyLayer() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        PartDefinition p_racine = root.addOrReplaceChild("racine", CubeListBuilder.create(), PartPose.offset(0F, 24F, 0F));
        PartDefinition p_socle = p_racine.addOrReplaceChild("socle", CubeListBuilder.create().texOffs(48, 0).addBox(-11F, -6F, -11F, 22F, 6F, 22F, new CubeDeformation(0F)).texOffs(136, 0).addBox(-12F, -7F, -12F, 24F, 2F, 24F, new CubeDeformation(0F)).texOffs(0, 46).addBox(-7F, -11F, -7F, 14F, 4F, 14F, new CubeDeformation(0F)), PartPose.offset(0F, 0F, 0F));
        PartDefinition p_pointe_0 = p_socle.addOrReplaceChild("pointe_0", CubeListBuilder.create().texOffs(88, 46).addBox(-1.5F, -12F, -1.5F, 3F, 12F, 3F, new CubeDeformation(0F)), PartPose.offsetAndRotation(-7F, -7F, 7F, 0.2468F, 0F, 0.2468F));
        PartDefinition p_pointe_1 = p_socle.addOrReplaceChild("pointe_1", CubeListBuilder.create().texOffs(88, 46).addBox(-1.5F, -12F, -1.5F, 3F, 12F, 3F, new CubeDeformation(0F)), PartPose.offsetAndRotation(7F, -7F, 7F, 0.2468F, 0F, -0.2468F));
        PartDefinition p_pointe_2 = p_socle.addOrReplaceChild("pointe_2", CubeListBuilder.create().texOffs(88, 46).addBox(-1.5F, -12F, -1.5F, 3F, 12F, 3F, new CubeDeformation(0F)), PartPose.offsetAndRotation(7F, -7F, -7F, -0.2468F, 0F, -0.2468F));
        PartDefinition p_pointe_3 = p_socle.addOrReplaceChild("pointe_3", CubeListBuilder.create().texOffs(88, 46).addBox(-1.5F, -12F, -1.5F, 3F, 12F, 3F, new CubeDeformation(0F)), PartPose.offsetAndRotation(-7F, -7F, -7F, -0.2468F, 0F, 0.2468F));
        PartDefinition p_cristal = p_racine.addOrReplaceChild("cristal", CubeListBuilder.create().texOffs(0, 0).addBox(-6F, -16F, -6F, 12F, 34F, 12F, new CubeDeformation(0F)).texOffs(56, 46).addBox(-4F, -24F, -4F, 8F, 8F, 8F, new CubeDeformation(0F)).texOffs(132, 46).addBox(-2F, -30F, -2F, 4F, 6F, 4F, new CubeDeformation(0F)).texOffs(100, 46).addBox(-4F, 18F, -4F, 8F, 6F, 8F, new CubeDeformation(0F)).texOffs(148, 46).addBox(-3F, -2F, -7F, 6F, 6F, 1F, new CubeDeformation(0F)), PartPose.offset(0F, -40F, 0F));
        PartDefinition p_anneau_0 = p_racine.addOrReplaceChild("anneau_0", CubeListBuilder.create().texOffs(162, 46).addBox(-17.5F, -1.5F, -1.5F, 3F, 3F, 3F, new CubeDeformation(0F)).texOffs(174, 46).addBox(-9.5F, -1.5F, 12.5F, 3F, 3F, 3F, new CubeDeformation(0F)).texOffs(162, 46).addBox(6.5F, -1.5F, 12.5F, 3F, 3F, 3F, new CubeDeformation(0F)).texOffs(174, 46).addBox(14.5F, -1.5F, -1.5F, 3F, 3F, 3F, new CubeDeformation(0F)).texOffs(162, 46).addBox(6.5F, -1.5F, -15.5F, 3F, 3F, 3F, new CubeDeformation(0F)).texOffs(174, 46).addBox(-9.5F, -1.5F, -15.5F, 3F, 3F, 3F, new CubeDeformation(0F)), PartPose.offset(0F, -30F, 0F));
        PartDefinition p_anneau_1 = p_racine.addOrReplaceChild("anneau_1", CubeListBuilder.create().texOffs(162, 46).addBox(-13.5F, -1.5F, -1.5F, 3F, 3F, 3F, new CubeDeformation(0F)).texOffs(174, 46).addBox(-5.5F, -1.5F, 9.5F, 3F, 3F, 3F, new CubeDeformation(0F)).texOffs(162, 46).addBox(8.5F, -1.5F, 5.5F, 3F, 3F, 3F, new CubeDeformation(0F)).texOffs(174, 46).addBox(8.5F, -1.5F, -8.5F, 3F, 3F, 3F, new CubeDeformation(0F)).texOffs(162, 46).addBox(-5.5F, -1.5F, -12.5F, 3F, 3F, 3F, new CubeDeformation(0F)), PartPose.offset(0F, -50F, 0F));
        return LayerDefinition.create(mesh, 256, 64);
    }

    /** Dans l'ordre des indices de AncreNeantAnims. */
    public static AnimationDefinition[] animations() {
        return new AnimationDefinition[]{
        BlockbenchAnimations.parse(new String[]{
                "anneau_0|r|0,0,0,0,l;0.5,0,45,5.6569,l;1,0,90,8,l;1.5,0,135,5.6569,l;2,0,180,0,l;2.5,0,225,-5.6569,l;3,0,270,-8,l;3.5,0,315,-5.6569,l;4,0,360,0,l\nanneau_1|r|0,0,0,0,l;0.5,0,-67.5,-5.6569,l;1,0,-135,-8,l;1.5,0,-202.5,-5.6569,l;2,0,-270,0,l;2.5,0,-337.5,5.6569,l;3,0,-405,8,l;3.5,0,-472.5,5.6569,l;4,0,-540,0,l\ncristal|p|0,0,0,0,c;0.5,0,1.4142,0,c;1,0,2,0,c;1.5,0,1.4142,0,c;2,0,0,0,c;2.5,0,-1.4142,0,c;3,0,-2,0,c;3.5,0,-1.4142,0,c;4,0,0,0,c\ncristal|r|0,0,0,0,l;0.5,0,-45,0,l;1,0,-90,0,l;1.5,0,-135,0,l;2,0,-180,0,l;2.5,0,-225,0,l;3,0,-270,0,l;3.5,0,-315,0,l;4,0,-360,0,l"
        }, 4F, true),
        BlockbenchAnimations.parse(new String[]{
                "anneau_0|r|0,0,0,0,l;0.25,0,45,5.6569,l;0.5,0,90,8,l;0.75,0,135,5.6569,l;1,0,180,0,l;1.25,0,225,-5.6569,l;1.5,0,270,-8,l;1.75,0,315,-5.6569,l;2,0,360,0,l\nanneau_1|r|0,0,0,0,l;0.25,0,-67.5,-5.6569,l;0.5,0,-135,-8,l;0.75,0,-202.5,-5.6569,l;1,0,-270,0,l;1.25,0,-337.5,5.6569,l;1.5,0,-405,8,l;1.75,0,-472.5,5.6569,l;2,0,-540,0,l\ncristal|p|0,0,0,0,c;0.25,0,2.1213,0,c;0.5,0,3,0,c;0.75,0,2.1213,0,c;1,0,0,0,c;1.25,0,-2.1213,0,c;1.5,0,-3,0,c;1.75,0,-2.1213,0,c;2,0,0,0,c\ncristal|r|0,0,0,0,l;0.25,0,-45,0,l;0.5,0,-90,0,l;0.75,0,-135,0,l;1,0,-180,0,l;1.25,0,-225,0,l;1.5,0,-270,0,l;1.75,0,-315,0,l;2,0,-360,0,l"
        }, 2F, true),
        BlockbenchAnimations.parse(new String[]{
                "anneau_0|r|0,0,0,0,l;0.125,0,45,5.6569,l;0.25,0,90,8,l;0.375,0,135,5.6569,l;0.5,0,180,0,l;0.625,0,225,-5.6569,l;0.75,0,270,-8,l;0.875,0,315,-5.6569,l;1,0,360,0,l\nanneau_0|s|0,0.1,0.1,0.1,l;0.14,0.1936,0.1936,0.1936,l;0.35,0.55,0.55,0.55,l;0.56,0.9064,0.9064,0.9064,l;0.7,1,1,1,l;0.76,1,1,1,l;0.85,1,1,1,l;0.94,1,1,1,l;1,1,1,1,l\nanneau_1|r|0,0,0,0,l;0.125,0,-67.5,-5.6569,l;0.25,0,-135,-8,l;0.375,0,-202.5,-5.6569,l;0.5,0,-270,0,l;0.625,0,-337.5,5.6569,l;0.75,0,-405,8,l;0.875,0,-472.5,5.6569,l;1,0,-540,0,l\nanneau_1|s|0,0.1,0.1,0.1,l;0.14,0.1936,0.1936,0.1936,l;0.35,0.55,0.55,0.55,l;0.56,0.9064,0.9064,0.9064,l;0.7,1,1,1,l;0.76,1,1,1,l;0.85,1,1,1,l;0.94,1,1,1,l;1,1,1,1,l\ncristal|p|0,0,-30,0,l;0.14,0,-26.464,0,l;0.35,0,-13,0,l;0.56,0,0.464,0,l;0.7,0,4,0,l;0.76,0,3.584,0,l;0.85,0,2,0,l;0.94,0,0.416,0,l;1,0,0,0,l\ncristal|r|0,0,0,0,l;0.125,0,-45,0,l;0.25,0,-90,0,l;0.375,0,-135,0,l;0.5,0,-180,0,l;0.625,0,-225,0,l;0.75,0,-270,0,l;0.875,0,-315,0,l;1,0,-360,0,l\ncristal|s|0,0.1,0.1,0.1,l;0.14,0.2092,0.2092,0.2092,l;0.35,0.625,0.625,0.625,l;0.56,1.0408,1.0408,1.0408,l;0.7,1.15,1.15,1.15,l;0.76,1.1344,1.1344,1.1344,l;0.85,1.075,1.075,1.075,l;0.94,1.0156,1.0156,1.0156,l;1,1,1,1,l"
        }, 1F, false),
        BlockbenchAnimations.parse(new String[]{
                "cristal|r|0,0,0,0,l;0.08,-14,0,-10,l;0.144,-12.544,0,-8.96,l;0.24,-7,0,-5,l;0.336,-1.456,0,-1.04,l;0.4,0,0,0,l\ncristal|s|0,1,1,1,l;0.08,1.12,0.9,1.12,l;0.144,1.1075,0.9104,1.1075,l;0.24,1.06,0.95,1.06,l;0.336,1.0125,0.9896,1.0125,l;0.4,1,1,1,l"
        }, 0.4F, false),
        BlockbenchAnimations.parse(new String[]{
                "anneau_0|s|0,1,1,1,l;0.08,1,1,1,l;0.2,1,1,1,l;0.32,1,1,1,l;0.4,1,1,1,l;0.55,1.8,1.8,1.8,l;0.64,1.6129,1.6129,1.6129,l;0.775,0.9005,0.9005,0.9005,l;0.91,0.1881,0.1881,0.1881,l;1,0.001,0.001,0.001,l\nanneau_1|s|0,1,1,1,l;0.08,1,1,1,l;0.2,1,1,1,l;0.32,1,1,1,l;0.4,1,1,1,l;0.55,1.8,1.8,1.8,l;0.64,1.6129,1.6129,1.6129,l;0.775,0.9005,0.9005,0.9005,l;0.91,0.1881,0.1881,0.1881,l;1,0.001,0.001,0.001,l\ncristal|r|0,0,0,0,l;0.08,0,0,2.6,l;0.2,0,0,12.5,l;0.32,0,0,22.4,l;0.4,0,0,25,l\ncristal|s|0,1,1,1,l;0.08,1.0312,1.0104,1.0312,l;0.2,1.15,1.05,1.15,l;0.32,1.2688,1.0896,1.2688,l;0.4,1.3,1.1,1.3,l;0.55,0.001,0.001,0.001,l;0.64,0.001,0.001,0.001,l;0.775,0.001,0.001,0.001,l;0.91,0.001,0.001,0.001,l;1,0.001,0.001,0.001,l"
        }, 1F, false)
        };
    }
}
