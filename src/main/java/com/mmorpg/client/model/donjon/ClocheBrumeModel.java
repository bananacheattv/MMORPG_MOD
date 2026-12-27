// Genere automatiquement par art/boss_donjons/generer.py cloche_brume - ne pas modifier a la main (relancer le script).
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

/** Modele et animations de Cloche de brume (format Modded Entity de Blockbench, art/boss_donjons/cloche_brume/cloche_brume). */
public final class ClocheBrumeModel {
    public static final ModelLayerLocation LAYER = new ModelLayerLocation(MMORPG.id("cloche_brume"), "main");

    private ClocheBrumeModel() {
    }

    public static LayerDefinition createBodyLayer() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        PartDefinition p_racine = root.addOrReplaceChild("racine", CubeListBuilder.create(), PartPose.offset(0F, 24F, 0F));
        PartDefinition p_potence = p_racine.addOrReplaceChild("potence", CubeListBuilder.create().texOffs(0, 77).addBox(-12F, -5F, -12F, 24F, 5F, 24F, new CubeDeformation(0F)).texOffs(0, 0).addBox(-15.5F, -72F, -2.5F, 5F, 72F, 5F, new CubeDeformation(0F)).texOffs(0, 0).addBox(10.5F, -72F, -2.5F, 5F, 72F, 5F, new CubeDeformation(0F)).texOffs(0, 176).addBox(-17F, -76F, -3F, 34F, 6F, 6F, new CubeDeformation(0F)).texOffs(96, 106).addBox(12F, -70F, -3.5F, 3F, 26F, 1F, new CubeDeformation(0F)).texOffs(96, 106).addBox(-15F, -70F, -3.5F, 3F, 26F, 1F, new CubeDeformation(0F)), PartPose.offset(0F, 0F, 0F));
        PartDefinition p_cloche = p_racine.addOrReplaceChild("cloche", CubeListBuilder.create().texOffs(104, 159).addBox(-1.5F, 0F, -1.5F, 3F, 10F, 3F, new CubeDeformation(0F)).texOffs(64, 159).addBox(-5F, 9F, -5F, 10F, 5F, 10F, new CubeDeformation(0F)).texOffs(0, 135).addBox(-8F, 14F, -8F, 16F, 8F, 16F, new CubeDeformation(0F)).texOffs(20, 0).addBox(-10F, 22F, -10F, 20F, 16F, 20F, new CubeDeformation(0F)).texOffs(0, 106).addBox(-12F, 37F, -12F, 24F, 5F, 24F, new CubeDeformation(0F)).texOffs(0, 159).addBox(-8F, 40.5F, -8F, 16F, 1F, 16F, new CubeDeformation(0F)), PartPose.offset(0F, -70F, 0F));
        PartDefinition p_battant = p_cloche.addOrReplaceChild("battant", CubeListBuilder.create().texOffs(64, 135).addBox(-1F, 0F, -1F, 2F, 22F, 2F, new CubeDeformation(0F)).texOffs(80, 176).addBox(-3F, 20F, -3F, 6F, 6F, 6F, new CubeDeformation(0F)), PartPose.offset(0F, 24F, 0F));
        return LayerDefinition.create(mesh, 128, 256);
    }

    /** Dans l'ordre des indices de ClocheBrumeAnims. */
    public static AnimationDefinition[] animations() {
        return new AnimationDefinition[]{
        BlockbenchAnimations.parse(new String[]{
                "battant|r|0,0,0,-6,c;0.75,4,0,0,c;1.5,0,0,6,c;2.25,-4,0,0,c;3,0,0,-6,c\ncloche|r|0,0,0,8,c;0.75,-4,0,0,c;1.5,0,0,-8,c;2.25,4,0,0,c;3,0,0,8,c"
        }, 3F, true),
        BlockbenchAnimations.parse(new String[]{
                "battant|r|0,0,0,0,l;0.14,0,0,-3.12,l;0.35,0,0,-15,l;0.56,0,0,-26.88,l;0.7,0,0,-30,l;0.73,0,0,-26.88,l;0.775,0,0,-15,l;0.82,0,0,-3.12,l;0.85,0,0,0,l;0.88,0,0,0,l;0.925,0,0,0,l;0.97,0,0,0,l;1,0,0,0,l\ncloche|p|0,0,-76,0,l;0.1,0,-66.848,0,l;0.25,0,-32,0,l;0.4,0,2.848,0,l;0.5,0,12,0,l;0.54,0,10.44,0,l;0.6,0,4.5,0,l;0.66,0,-1.44,0,l;0.7,0,-3,0,l;0.76,0,-2.688,0,l;0.85,0,-1.5,0,l;0.94,0,-0.312,0,l;1,0,0,0,l\ncloche|r|0,0,0,0,l;0.14,0,0,3.12,l;0.35,0,0,15,l;0.56,0,0,26.88,l;0.7,0,0,30,l;0.73,0,0,25.216,l;0.775,0,0,7,l;0.82,0,0,-11.216,l;0.85,0,0,-16,l;0.88,0,0,-13.504,l;0.925,0,0,-4,l;0.97,0,0,5.504,l;1,0,0,8,l\npotence|p|0,0,-76,0,l;0.1,0,-67.888,0,l;0.25,0,-37,0,l;0.4,0,-6.112,0,l;0.5,0,2,0,l;0.54,0,1.792,0,l;0.6,0,1,0,l;0.66,0,0.208,0,l;0.7,0,0,0,l;0.76,0,0,0,l;0.85,0,0,0,l;0.94,0,0,0,l;1,0,0,0,l"
        }, 1F, false),
        BlockbenchAnimations.parse(new String[]{
                "battant|r|0,0,0,0,l;0.08,0,0,-40,l;0.114,0,0,-33.76,l;0.165,0,0,-10,l;0.216,0,0,13.76,l;0.25,0,0,20,l;0.3,0,0,17.92,l;0.375,0,0,10,l;0.45,0,0,2.08,l;0.5,0,0,0,l\ncloche|r|0,0,0,0,l;0.08,0,0,34,l;0.114,0,0,28.592,l;0.165,0,0,8,l;0.216,0,0,-12.592,l;0.25,0,0,-18,l;0.3,0,0,-16.128,l;0.375,0,0,-9,l;0.45,0,0,-1.872,l;0.5,0,0,0,l"
        }, 0.5F, false),
        BlockbenchAnimations.parse(new String[]{
                "cloche|p|0,0,0,0,l;0.35,0,-34,0,l;0.37,0,-33.584,0,l;0.4,0,-32,0,l;0.43,0,-30.416,0,l;0.45,0,-30,0,l;0.56,0,-33.12,0,l;0.725,0,-45,0,l;0.89,0,-56.88,0,l;1,0,-60,0,l\ncloche|r|0,0,0,0,l;0.07,-2.08,0,3.12,l;0.175,-10,0,15,l;0.28,-17.92,0,26.88,l;0.35,-20,0,30,l;0.48,-21.04,0,34.16,l;0.675,-25,0,50,l;0.87,-28.96,0,65.84,l;1,-30,0,70,l\ncloche|s|0,1,1,1,l;0.09,1.0104,0.9896,1.0104,l;0.225,1.05,0.95,1.05,l;0.36,1.0896,0.9104,1.0896,l;0.45,1.1,0.9,1.1,l;1,0.001,0.001,0.001,l\npotence|p|0,0,0,0,l;0.35,0,0,0,l;0.37,0,0,0,l;0.4,0,0,0,l;0.43,0,0,0,l;0.45,0,0,0,l;0.56,0,-4.16,0,l;0.725,0,-20,0,l;0.89,0,-35.84,0,l;1,0,-40,0,l\npotence|r|0,0,0,0,l;0.07,0,0,0,l;0.175,0,0,0,l;0.28,0,0,0,l;0.35,0,0,0,l;0.48,0,0,2.08,l;0.675,0,0,10,l;0.87,0,0,17.92,l;1,0,0,20,l"
        }, 1F, false)
        };
    }
}
