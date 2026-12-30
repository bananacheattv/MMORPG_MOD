// Genere automatiquement par art/boss_donjons/generer.py enclume_runique - ne pas modifier a la main (relancer le script).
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

/** Modele et animations de Enclume runique (format Modded Entity de Blockbench, art/boss_donjons/enclume_runique/enclume_runique). */
public final class EnclumeRuniqueModel {
    public static final ModelLayerLocation LAYER = new ModelLayerLocation(MMORPG.id("enclume_runique"), "main");

    private EnclumeRuniqueModel() {
    }

    public static LayerDefinition createBodyLayer() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        PartDefinition p_racine = root.addOrReplaceChild("racine", CubeListBuilder.create(), PartPose.offset(0F, 24F, 0F));
        PartDefinition p_socle = p_racine.addOrReplaceChild("socle", CubeListBuilder.create().texOffs(0, 0).addBox(-11F, -14F, -9F, 22F, 14F, 18F, new CubeDeformation(0F)).texOffs(0, 32).addBox(-11.5F, -12F, -9.5F, 23F, 2F, 19F, new CubeDeformation(0F)), PartPose.offset(0F, 0F, 0F));
        PartDefinition p_enclume = p_racine.addOrReplaceChild("enclume", CubeListBuilder.create().texOffs(56, 74).addBox(-7F, -5F, -6F, 14F, 5F, 12F, new CubeDeformation(0F)).texOffs(0, 109).addBox(-5F, -10F, -4F, 10F, 5F, 8F, new CubeDeformation(0F)).texOffs(0, 53).addBox(-12F, -17F, -7F, 24F, 7F, 14F, new CubeDeformation(0F)).texOffs(36, 109).addBox(12F, -16F, -4F, 8F, 5F, 8F, new CubeDeformation(0F)).texOffs(68, 109).addBox(20F, -15F, -2.5F, 5F, 3F, 5F, new CubeDeformation(0F)).texOffs(0, 93).addBox(-17F, -17F, -5F, 5F, 6F, 10F, new CubeDeformation(0F)), PartPose.offset(0F, -14F, 0F));
        PartDefinition p_braise = p_enclume.addOrReplaceChild("braise", CubeListBuilder.create().texOffs(30, 93).addBox(-11F, -1F, -6F, 22F, 1F, 12F, new CubeDeformation(0F)), PartPose.offset(0F, -17F, 0F));
        PartDefinition p_marteau = p_racine.addOrReplaceChild("marteau", CubeListBuilder.create().texOffs(80, 0).addBox(-1.5F, -26F, -1.5F, 3F, 26F, 3F, new CubeDeformation(0F)).texOffs(0, 74).addBox(-9F, -1F, -5F, 18F, 9F, 10F, new CubeDeformation(0F)).texOffs(76, 53).addBox(-2F, -1.5F, -5.5F, 4F, 10F, 11F, new CubeDeformation(0F)), PartPose.offset(0F, -40F, 0F));
        return LayerDefinition.create(mesh, 128, 128);
    }

    /** Dans l'ordre des indices de EnclumeRuniqueAnims. */
    public static AnimationDefinition[] animations() {
        return new AnimationDefinition[]{
        BlockbenchAnimations.parse(new String[]{
                "braise|s|0,1,1,1,c;0.5,1,2.2,1,c;1,1,1,1,c\nmarteau|p|0,0,0,0,c;1,0,0,0,c\nmarteau|r|0,0,0,8,c;0.5,0,0,10,c;1,0,0,8,c"
        }, 1F, true),
        BlockbenchAnimations.parse(new String[]{
                "braise|s|0,1,0.2,1,c;2,1,0.2,1,c\nmarteau|p|0,0,30,0,c;1,0,33,0,c;2,0,30,0,c\nmarteau|r|0,0,0,-20,c;1,0,-180,-24,c;2,0,-360,-20,c"
        }, 2F, true),
        BlockbenchAnimations.parse(new String[]{
                "braise|s|0,1,1,1,l;0.06,1.1,3,1.1,l;0.148,1.0896,2.792,1.0896,l;0.28,1.05,2,1.05,l;0.412,1.0104,1.208,1.0104,l;0.5,1,1,1,l\nenclume|r|0,0,0,0,l;0.06,0,0,6,l;0.098,0,0,5.168,l;0.155,0,0,2,l;0.212,0,0,-1.168,l;0.25,0,0,-2,l;0.3,0,0,-1.792,l;0.375,0,0,-1,l;0.45,0,0,-0.208,l;0.5,0,0,0,l"
        }, 0.5F, false),
        BlockbenchAnimations.parse(new String[]{
                "braise|s|0,1,1,1,l;0.15,1.2,4,1.2,l;0.3,0.001,0.001,0.001,l;0.44,0.001,0.001,0.001,l;0.65,0.001,0.001,0.001,l;0.86,0.001,0.001,0.001,l;1,0.001,0.001,0.001,l\nenclume|p|0,0,0,0,l;0.06,0,0,0,l;0.15,0,0,0,l;0.24,0,0,0,l;0.3,0,0,0,l;0.44,-0.416,-0.624,0,l;0.65,-2,-3,0,l;0.86,-3.584,-5.376,0,l;1,-4,-6,0,l\nenclume|r|0,0,0,0,l;0.06,0,0,0.624,l;0.15,0,0,3,l;0.24,0,0,5.376,l;0.3,0,0,6,l;0.44,-2.08,0,8.912,l;0.65,-10,0,20,l;0.86,-17.92,0,31.088,l;1,-20,0,34,l\nmarteau|p|0,0,0,0,l;0.08,0,0.624,0,l;0.2,0,3,0,l;0.32,0,5.376,0,l;0.4,0,6,0,l;1,-16,-26,0,l\nmarteau|r|0,0,0,0,l;1,0,0,90,l"
        }, 1F, false)
        };
    }
}
