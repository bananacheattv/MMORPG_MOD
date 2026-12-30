// Genere automatiquement par art/boss_donjons/generer.py miroir_hante - ne pas modifier a la main (relancer le script).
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

/** Modele et animations de Miroir hanté (format Modded Entity de Blockbench, art/boss_donjons/miroir_hante/miroir_hante). */
public final class MiroirHanteModel {
    public static final ModelLayerLocation LAYER = new ModelLayerLocation(MMORPG.id("miroir_hante"), "main");

    private MiroirHanteModel() {
    }

    public static LayerDefinition createBodyLayer() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        PartDefinition p_racine = root.addOrReplaceChild("racine", CubeListBuilder.create(), PartPose.offset(0F, 24F, 0F));
        PartDefinition p_cadre = p_racine.addOrReplaceChild("cadre", CubeListBuilder.create().texOffs(56, 47).addBox(-11F, -3F, -7F, 4F, 3F, 14F, new CubeDeformation(0F)).texOffs(104, 93).addBox(-11.5F, -2F, -8F, 5F, 2F, 2F, new CubeDeformation(0F)).texOffs(0, 0).addBox(-12.5F, -47F, -1.5F, 3F, 44F, 3F, new CubeDeformation(0F)).texOffs(0, 84).addBox(-13.5F, -49F, -2F, 5F, 5F, 4F, new CubeDeformation(0F)).texOffs(56, 47).addBox(7F, -3F, -7F, 4F, 3F, 14F, new CubeDeformation(0F)).texOffs(104, 93).addBox(6.5F, -2F, -8F, 5F, 2F, 2F, new CubeDeformation(0F)).texOffs(0, 0).addBox(9.5F, -47F, -1.5F, 3F, 44F, 3F, new CubeDeformation(0F)).texOffs(0, 84).addBox(8.5F, -49F, -2F, 5F, 5F, 4F, new CubeDeformation(0F)).texOffs(62, 0).addBox(7F, -46F, -2F, 3F, 40F, 4F, new CubeDeformation(0F)).texOffs(76, 0).addBox(-10F, -46F, -2F, 3F, 40F, 4F, new CubeDeformation(0F)).texOffs(54, 84).addBox(-10F, -7F, -2F, 20F, 3F, 4F, new CubeDeformation(0F)).texOffs(0, 93).addBox(-10F, -48F, -2F, 20F, 3F, 4F, new CubeDeformation(0F)).texOffs(18, 84).addBox(-7F, -52F, -2F, 14F, 4F, 4F, new CubeDeformation(0F)).texOffs(92, 47).addBox(-3F, -57F, -2F, 6F, 5F, 4F, new CubeDeformation(0F)).texOffs(118, 93).addBox(-1F, -59F, -1F, 2F, 2F, 2F, new CubeDeformation(0F)), PartPose.offset(0F, 0F, 0F));
        PartDefinition p_glace = p_cadre.addOrReplaceChild("glace", CubeListBuilder.create().texOffs(90, 0).addBox(-7F, -19F, -1F, 14F, 38F, 2F, new CubeDeformation(0F)), PartPose.offset(0F, -26F, 0F));
        PartDefinition p_reflet = p_glace.addOrReplaceChild("reflet", CubeListBuilder.create().texOffs(30, 47).addBox(-6F, -17F, -0.4F, 12F, 34F, 1F, new CubeDeformation(0F)).texOffs(0, 47).addBox(-7F, -18F, -0.1F, 14F, 36F, 1F, new CubeDeformation(-0.45F)), PartPose.offset(0F, 0F, -1.2F));
        PartDefinition p_voile = p_racine.addOrReplaceChild("voile", CubeListBuilder.create().texOffs(12, 0).addBox(-12F, 0F, -4F, 24F, 44F, 1F, new CubeDeformation(0F)).texOffs(48, 93).addBox(-13F, -1F, -4.5F, 26F, 2F, 2F, new CubeDeformation(0F)), PartPose.offset(0F, -50F, 0F));
        return LayerDefinition.create(mesh, 128, 128);
    }

    /** Dans l'ordre des indices de MiroirHanteAnims. */
    public static AnimationDefinition[] animations() {
        return new AnimationDefinition[]{
        BlockbenchAnimations.parse(new String[]{
                "reflet|p|0,0,0,0,c;0.8,0,1,0,c;1.6,0,0,0,c\nreflet|s|0,1,1,1,c;0.8,1.06,1.03,1,c;1.6,1,1,1,c\nvoile|s|0,1,0.08,1,c;1.6,1,0.08,1,c"
        }, 1.6F, true),
        BlockbenchAnimations.parse(new String[]{
                "reflet|s|0,0.01,0.01,0.01,c;2,0.01,0.01,0.01,c\nvoile|r|0,-2,0,0,c;1,2,0,0,c;2,-2,0,0,c\nvoile|s|0,1,1,1,c;2,1,1,1,c"
        }, 2F, true),
        BlockbenchAnimations.parse(new String[]{
                "cadre|r|0,0,0,0,l;0.06,0,0,4,l;0.098,0,0,3.376,l;0.155,0,0,1,l;0.212,0,0,-1.376,l;0.25,0,0,-2,l;0.3,0,0,-1.792,l;0.375,0,0,-1,l;0.45,0,0,-0.208,l;0.5,0,0,0,l\nreflet|s|0,1,1,1,l;0.06,1.3,1.1,1,l;0.148,1.2688,1.0896,1,l;0.28,1.15,1.05,1,l;0.412,1.0312,1.0104,1,l;0.5,1,1,1,l\nvoile|s|0,1,0.08,1,l;0.1,1,0.08,1,l;0.25,1,0.08,1,l;0.4,1,0.08,1,l;0.5,1,0.08,1,l"
        }, 0.5F, false),
        BlockbenchAnimations.parse(new String[]{
                "cadre|r|0,0,0,0,l;0.08,0,0,0.416,l;0.2,0,0,2,l;0.32,0,0,3.584,l;0.4,0,0,4,l;0.52,2.496,0,5.248,l;0.7,12,0,10,l;0.88,21.504,0,14.752,l;1,24,0,16,l\nglace|s|0,1,1,1,l;0.06,1,1,1,l;0.15,1,1,1,l;0.24,1,1,1,l;0.3,1,1,1,l;0.4,1.1,1.05,3,l;0.5,0.01,0.01,0.01,l;0.6,0.01,0.01,0.01,l;0.75,0.01,0.01,0.01,l;0.9,0.01,0.01,0.01,l;1,0.01,0.01,0.01,l\nreflet|s|0,1,1,1,l;0.15,1.4,1.2,1,l;0.3,0.01,0.01,0.01,l;0.44,0.01,0.01,0.01,l;0.65,0.01,0.01,0.01,l;0.86,0.01,0.01,0.01,l;1,0.01,0.01,0.01,l\nvoile|s|0,1,0.08,1,l;0.2,1,0.08,1,l;0.5,1,0.08,1,l;0.8,1,0.08,1,l;1,1,0.08,1,l"
        }, 1F, false)
        };
    }
}
