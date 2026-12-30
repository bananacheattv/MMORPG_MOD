// Genere automatiquement par art/boss_donjons/generer.py bulle_abysse - ne pas modifier a la main (relancer le script).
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

/** Modele et animations de Bulle d’abysse (format Modded Entity de Blockbench, art/boss_donjons/bulle_abysse/bulle_abysse). */
public final class BulleAbysseModel {
    public static final ModelLayerLocation LAYER = new ModelLayerLocation(MMORPG.id("bulle_abysse"), "main");

    private BulleAbysseModel() {
    }

    public static LayerDefinition createBodyLayer() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        PartDefinition p_racine = root.addOrReplaceChild("racine", CubeListBuilder.create(), PartPose.offset(0F, 24F, 0F));
        PartDefinition p_bulle = p_racine.addOrReplaceChild("bulle", CubeListBuilder.create().texOffs(0, 132).addBox(-13F, -9F, -9F, 26F, 18F, 18F, new CubeDeformation(0F)).texOffs(0, 88).addBox(-9F, -13F, -9F, 18F, 26F, 18F, new CubeDeformation(0F)).texOffs(0, 0).addBox(-9F, -9F, -13F, 18F, 18F, 26F, new CubeDeformation(0F)).texOffs(0, 44).addBox(-11F, -11F, -11F, 22F, 22F, 22F, new CubeDeformation(0F)).texOffs(0, 197).addBox(-5F, -5F, -5F, 10F, 10F, 10F, new CubeDeformation(0F)).texOffs(40, 197).addBox(3F, -11.5F, -12.5F, 5F, 3F, 1F, new CubeDeformation(0F)), PartPose.offset(0F, -22F, 0F));
        PartDefinition p_anneaux = p_bulle.addOrReplaceChild("anneaux", CubeListBuilder.create(), PartPose.offset(0F, 0F, 0F));
        p_anneaux.addOrReplaceChild("anneaux_anneau_0_0_r", CubeListBuilder.create().texOffs(52, 197).addBox(-16F, -0.5F, -16F, 32F, 1F, 2F, new CubeDeformation(0F)), PartPose.offsetAndRotation(0F, 0F, 0F, -0.384F, 0F, 0.2094F));
        p_anneaux.addOrReplaceChild("anneaux_anneau_0_1_r", CubeListBuilder.create().texOffs(0, 217).addBox(-16F, -0.5F, 14F, 32F, 1F, 2F, new CubeDeformation(0F)), PartPose.offsetAndRotation(0F, 0F, 0F, -0.384F, 0F, 0.2094F));
        p_anneaux.addOrReplaceChild("anneaux_anneau_0_2_r", CubeListBuilder.create().texOffs(0, 168).addBox(14F, -0.5F, -14F, 2F, 1F, 28F, new CubeDeformation(0F)), PartPose.offsetAndRotation(0F, 0F, 0F, -0.384F, 0F, 0.2094F));
        p_anneaux.addOrReplaceChild("anneaux_anneau_0_3_r", CubeListBuilder.create().texOffs(60, 168).addBox(-16F, -0.5F, -14F, 2F, 1F, 28F, new CubeDeformation(0F)), PartPose.offsetAndRotation(0F, 0F, 0F, -0.384F, 0F, 0.2094F));
        p_anneaux.addOrReplaceChild("anneaux_anneau_1_0_r", CubeListBuilder.create().texOffs(52, 197).addBox(-16F, -0.5F, -16F, 32F, 1F, 2F, new CubeDeformation(0F)), PartPose.offsetAndRotation(0F, 0F, 0F, 0.3142F, -0.7854F, -0.384F));
        p_anneaux.addOrReplaceChild("anneaux_anneau_1_1_r", CubeListBuilder.create().texOffs(0, 217).addBox(-16F, -0.5F, 14F, 32F, 1F, 2F, new CubeDeformation(0F)), PartPose.offsetAndRotation(0F, 0F, 0F, 0.3142F, -0.7854F, -0.384F));
        p_anneaux.addOrReplaceChild("anneaux_anneau_1_2_r", CubeListBuilder.create().texOffs(0, 168).addBox(14F, -0.5F, -14F, 2F, 1F, 28F, new CubeDeformation(0F)), PartPose.offsetAndRotation(0F, 0F, 0F, 0.3142F, -0.7854F, -0.384F));
        p_anneaux.addOrReplaceChild("anneaux_anneau_1_3_r", CubeListBuilder.create().texOffs(60, 168).addBox(-16F, -0.5F, -14F, 2F, 1F, 28F, new CubeDeformation(0F)), PartPose.offsetAndRotation(0F, 0F, 0F, 0.3142F, -0.7854F, -0.384F));
        return LayerDefinition.create(mesh, 128, 256);
    }

    /** Dans l'ordre des indices de BulleAbysseAnims. */
    public static AnimationDefinition[] animations() {
        return new AnimationDefinition[]{
        BlockbenchAnimations.parse(new String[]{
                "anneaux|r|0,0,0,0,c;1,0,360,0,l;2,0,720,0,l\nbulle|r|0,0,0,0,c;1,0,-180,0,l;2,0,-360,0,l\nbulle|s|0,1,1,1,c;0.5,1.06,0.95,1.06,c;1,1,1,1,c;1.5,0.95,1.06,0.95,c;2,1,1,1,c"
        }, 2F, true),
        BlockbenchAnimations.parse(new String[]{
                "bulle|s|0,0.1,0.1,0.1,l;0.07,0.2144,0.2144,0.2144,l;0.175,0.65,0.65,0.65,l;0.28,1.0856,1.0856,1.0856,l;0.35,1.2,1.2,1.2,l;0.4,1.1792,1.1792,1.1792,l;0.475,1.1,1.1,1.1,l;0.55,1.0208,1.0208,1.0208,l;0.6,1,1,1,l"
        }, 0.6F, false),
        BlockbenchAnimations.parse(new String[]{
                "bulle|s|0,1,1,1,l;0.05,1.3,0.75,1.3,l;0.08,1.2532,0.7968,1.2532,l;0.125,1.075,0.975,1.075,l;0.17,0.8968,1.1532,0.8968,l;0.2,0.85,1.2,0.85,l;0.24,0.8656,1.1792,0.8656,l;0.3,0.925,1.1,0.925,l;0.36,0.9844,1.0208,0.9844,l;0.4,1,1,1,l"
        }, 0.4F, false),
        BlockbenchAnimations.parse(new String[]{
                "bulle|s|0,1,1,1,l;0.12,1.5,1.5,1.5,l;0.18,0.001,0.001,0.001,l;0.264,0.001,0.001,0.001,l;0.39,0.001,0.001,0.001,l;0.516,0.001,0.001,0.001,l;0.6,0.001,0.001,0.001,l"
        }, 0.6F, false)
        };
    }
}
