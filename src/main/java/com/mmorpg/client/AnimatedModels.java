package com.mmorpg.client;

import com.mmorpg.MMORPG;
import com.mmorpg.client.model.armor.ArmorModels;
import com.mmorpg.client.model.structure.AutelInvocationModel;
import com.mmorpg.client.model.structure.ForgeArcaniqueModel;
import com.mmorpg.client.model.structure.StructureRenderer;
import com.mmorpg.client.model.structure.TeleporteurModel;
import com.mmorpg.registry.ModBlocks;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.neoforge.client.extensions.common.RegisterClientExtensionsEvent;

/**
 * Modeles 3D issus de Blockbench (art/) : structures multiblocs, mannequins, familiers et armures. Enregistre les LayerDefinition et
 * l'extension client des armures.
 */
@EventBusSubscriber(modid = MMORPG.MODID, value = Dist.CLIENT)
public final class AnimatedModels {
    private AnimatedModels() {
    }

    @SubscribeEvent
    public static void registerLayers(EntityRenderersEvent.RegisterLayerDefinitions event) {
        event.registerLayerDefinition(AutelInvocationModel.LAYER, AutelInvocationModel::createBodyLayer);
        event.registerLayerDefinition(TeleporteurModel.LAYER, TeleporteurModel::createBodyLayer);
        event.registerLayerDefinition(ForgeArcaniqueModel.LAYER, ForgeArcaniqueModel::createBodyLayer);
        event.registerLayerDefinition(com.mmorpg.client.model.structure.PresseCompressionModel.LAYER, com.mmorpg.client.model.structure.PresseCompressionModel::createBodyLayer);
        event.registerLayerDefinition(com.mmorpg.client.model.structure.BanqueAeloriaModel.LAYER, com.mmorpg.client.model.structure.BanqueAeloriaModel::createBodyLayer);
        event.registerLayerDefinition(com.mmorpg.client.model.structure.HdvAeloriaModel.LAYER, com.mmorpg.client.model.structure.HdvAeloriaModel::createBodyLayer);
        event.registerLayerDefinition(com.mmorpg.client.model.structure.QuetesHebdoModel.LAYER, com.mmorpg.client.model.structure.QuetesHebdoModel::createBodyLayer);
        event.registerLayerDefinition(com.mmorpg.client.model.structure.BoiteAuxLettresModel.LAYER, com.mmorpg.client.model.structure.BoiteAuxLettresModel::createBodyLayer);
        // mannequins d'entrainement (art/mannequin_blockbench)
        event.registerLayerDefinition(com.mmorpg.client.model.dummy.MannequinStandardModel.LAYER, com.mmorpg.client.model.dummy.MannequinStandardModel::createBodyLayer);
        event.registerLayerDefinition(com.mmorpg.client.model.dummy.MannequinBlindeModel.LAYER, com.mmorpg.client.model.dummy.MannequinBlindeModel::createBodyLayer);
        event.registerLayerDefinition(com.mmorpg.client.model.dummy.MannequinMagiqueModel.LAYER, com.mmorpg.client.model.dummy.MannequinMagiqueModel::createBodyLayer);
        // familiers (art/familiers_blockbench)
        event.registerLayerDefinition(com.mmorpg.client.model.pet.FeuFolletModel.LAYER, com.mmorpg.client.model.pet.FeuFolletModel::createBodyLayer);
        event.registerLayerDefinition(com.mmorpg.client.model.pet.BebeSlimeModel.LAYER, com.mmorpg.client.model.pet.BebeSlimeModel::createBodyLayer);
        event.registerLayerDefinition(com.mmorpg.client.model.pet.ChouetteSageModel.LAYER, com.mmorpg.client.model.pet.ChouetteSageModel::createBodyLayer);
        event.registerLayerDefinition(com.mmorpg.client.model.pet.LoupSpectralModel.LAYER, com.mmorpg.client.model.pet.LoupSpectralModel::createBodyLayer);
        event.registerLayerDefinition(com.mmorpg.client.model.pet.GolemPocheModel.LAYER, com.mmorpg.client.model.pet.GolemPocheModel::createBodyLayer);
        event.registerLayerDefinition(com.mmorpg.client.model.pet.FeeLumineuseModel.LAYER, com.mmorpg.client.model.pet.FeeLumineuseModel::createBodyLayer);
        event.registerLayerDefinition(com.mmorpg.client.model.pet.PhenixDoreModel.LAYER, com.mmorpg.client.model.pet.PhenixDoreModel::createBodyLayer);
        event.registerLayerDefinition(com.mmorpg.client.model.pet.DragonnetNeantModel.LAYER, com.mmorpg.client.model.pet.DragonnetNeantModel::createBodyLayer);
        ArmorModels.registerLayers(event);
    }

    /** Structures multiblocs (autel, teleporteur, forge) : modele 3D dessine par le bloc fonctionnel. */
    @SubscribeEvent
    public static void registerBlockEntityRenderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerBlockEntityRenderer(ModBlocks.STRUCTURE.get(), StructureRenderer::new);
        event.registerBlockEntityRenderer(ModBlocks.CRATE.get(), com.mmorpg.client.model.crate.CrateRenderer::new);
        event.registerBlockEntityRenderer(ModBlocks.DUNGEON_CHEST_ENTITY.get(), com.mmorpg.client.model.chest.DungeonChestRenderer::new);
        event.registerBlockEntityRenderer(com.mmorpg.registry.DecorBlocks.MODEL_ENTITY.get(), com.mmorpg.client.model.decor.DecorModelRenderer::new);
        event.registerBlockEntityRenderer(ModBlocks.RANKING_BOARD.get(), com.mmorpg.client.model.ranking.RankingBoardRenderer::new);
    }

    @SubscribeEvent
    public static void registerExtensions(RegisterClientExtensionsEvent event) {
        ArmorModels.registerExtensions(event);
    }
}
