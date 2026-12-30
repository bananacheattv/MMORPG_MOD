// Genere automatiquement par art/boss_donjons/generer.py tuyau_orgue - ne pas modifier a la main (relancer le script).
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

/** Modele et animations de Tuyau d'orgue (format Modded Entity de Blockbench, art/boss_donjons/tuyau_orgue/tuyau_orgue). */
public final class TuyauOrgueModel {
    public static final ModelLayerLocation LAYER = new ModelLayerLocation(MMORPG.id("tuyau_orgue"), "main");

    private TuyauOrgueModel() {
    }

    public static LayerDefinition createBodyLayer() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        PartDefinition p_racine = root.addOrReplaceChild("racine", CubeListBuilder.create(), PartPose.offset(0F, 24F, 0F));
        PartDefinition p_socle = p_racine.addOrReplaceChild("socle", CubeListBuilder.create().texOffs(0, 72).addBox(-10F, -3F, -10F, 20F, 3F, 20F, new CubeDeformation(0F)).texOffs(64, 0).addBox(-8F, -11F, -8F, 16F, 8F, 16F, new CubeDeformation(0F)).texOffs(0, 109).addBox(-4F, -11F, -10F, 8F, 7F, 4F, new CubeDeformation(0F)), PartPose.offset(0F, 0F, 0F));
        p_socle.addOrReplaceChild("socle_tibia_0_r", CubeListBuilder.create().texOffs(0, 120).addBox(-9F, -1F, -0.5F, 18F, 2F, 2F, new CubeDeformation(0F)), PartPose.offsetAndRotation(0F, -7F, -9F, 0F, 0F, 0.3491F));
        p_socle.addOrReplaceChild("socle_tibia_1_r", CubeListBuilder.create().texOffs(0, 120).addBox(-9F, -1F, -0.5F, 18F, 2F, 2F, new CubeDeformation(0F)), PartPose.offsetAndRotation(0F, -7F, -9F, 0F, 0F, -0.3491F));
        PartDefinition p_tuyau = p_racine.addOrReplaceChild("tuyau", CubeListBuilder.create().texOffs(80, 72).addBox(-6F, -6F, -6F, 12F, 6F, 12F, new CubeDeformation(0F)).texOffs(0, 0).addBox(-5F, -68F, -5F, 10F, 62F, 10F, new CubeDeformation(0F)).texOffs(72, 95).addBox(-5.5F, -41F, -5.5F, 11F, 2F, 11F, new CubeDeformation(0.1F)).texOffs(0, 95).addBox(-6F, -70F, -6F, 12F, 2F, 12F, new CubeDeformation(0F)).texOffs(74, 109).addBox(-4F, -21F, -5.5F, 8F, 6F, 1F, new CubeDeformation(0F)).texOffs(40, 0).addBox(-11F, -38F, -3F, 6F, 38F, 6F, new CubeDeformation(0F)).texOffs(24, 109).addBox(-11.5F, -40F, -3.5F, 7F, 2F, 7F, new CubeDeformation(0F)).texOffs(92, 109).addBox(-10F, -43F, -2F, 4F, 3F, 4F, new CubeDeformation(0F)).texOffs(40, 0).mirror().addBox(5F, -38F, -3F, 6F, 38F, 6F, new CubeDeformation(0F)).mirror(false).texOffs(24, 109).addBox(4.5F, -40F, -3.5F, 7F, 2F, 7F, new CubeDeformation(0F)).texOffs(92, 109).addBox(6F, -43F, -2F, 4F, 3F, 4F, new CubeDeformation(0F)), PartPose.offset(0F, -11F, 0F));
        PartDefinition p_volet = p_tuyau.addOrReplaceChild("volet", CubeListBuilder.create().texOffs(52, 109).addBox(-5F, -8F, -1F, 10F, 8F, 1F, new CubeDeformation(0F)), PartPose.offset(0F, -23F, -6F));
        PartDefinition p_flamme = p_tuyau.addOrReplaceChild("flamme", CubeListBuilder.create().texOffs(48, 95).addBox(-3F, -8F, -3F, 6F, 8F, 6F, new CubeDeformation(0F)).texOffs(108, 109).addBox(-1.5F, -12F, -1.5F, 3F, 4F, 3F, new CubeDeformation(0F)), PartPose.offset(0F, -70F, 0F));
        return LayerDefinition.create(mesh, 128, 128);
    }

    /** Dans l'ordre des indices de TuyauOrgueAnims. */
    public static AnimationDefinition[] animations() {
        return new AnimationDefinition[]{
        BlockbenchAnimations.parse(new String[]{
                "flamme|s|0,1,1,1,c;0.25,1.15,1.3,1.15,c;0.5,1,1,1,c;0.75,1.1,1.2,1.1,c;1,1,1,1,c\ntuyau|s|0,1,1,1,c;0.25,1.03,1,1.03,c;0.5,1,1,1,c;0.75,1.03,1,1.03,c;1,1,1,1,c\nvolet|p|0,0,9,0,c;1,0,9,0,c"
        }, 1F, true),
        BlockbenchAnimations.parse(new String[]{
                "flamme|s|0,0.4,0.3,0.4,c;1,0.45,0.36,0.45,c;2,0.4,0.3,0.4,c\nvolet|p|0,0,0,0,c;2,0,0,0,c"
        }, 2F, true),
        BlockbenchAnimations.parse(new String[]{
                "flamme|s|0,1,1,1,l;0.06,1.6,1.6,1.6,l;0.148,1.5376,1.5376,1.5376,l;0.28,1.3,1.3,1.3,l;0.412,1.0624,1.0624,1.0624,l;0.5,1,1,1,l\ntuyau|r|0,0,0,0,l;0.06,-8,0,10,l;0.098,-6.856,0,8.544,l;0.155,-2.5,0,3,l;0.212,1.856,0,-2.544,l;0.25,3,0,-4,l;0.3,2.688,0,-3.584,l;0.375,1.5,0,-2,l;0.45,0.312,0,-0.416,l;0.5,0,0,0,l"
        }, 0.5F, false),
        BlockbenchAnimations.parse(new String[]{
                "flamme|s|0,1,1,1,l;0.2,2.2,2.2,2.2,l;0.32,0.001,0.001,0.001,l;0.456,0.001,0.001,0.001,l;0.66,0.001,0.001,0.001,l;0.864,0.001,0.001,0.001,l;1,0.001,0.001,0.001,l\ntuyau|p|0,0,0,0,l;0.06,0,0,0,l;0.15,0,0,0,l;0.24,0,0,0,l;0.3,0,0,0,l;0.44,0,-0.832,0,l;0.65,0,-4,0,l;0.86,0,-7.168,0,l;1,0,-8,0,l\ntuyau|r|0,0,0,0,l;0.06,0,0,0.832,l;0.15,0,0,4,l;0.24,0,0,7.168,l;0.3,0,0,8,l;0.44,-5.2,0,10.288,l;0.65,-25,0,19,l;0.86,-44.8,0,27.712,l;1,-50,0,30,l"
        }, 1F, false)
        };
    }
}
