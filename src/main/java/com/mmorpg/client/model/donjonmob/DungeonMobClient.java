package com.mmorpg.client.model.donjonmob;

import com.mmorpg.MMORPG;
import com.mmorpg.entity.donjonmob.DungeonMobRegistry;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;

/** Enregistrements client des mobs de donjon : tirs et zones communs, puis chaque donjon (rendus, couches, peintres d'effets). */
@EventBusSubscriber(modid = MMORPG.MODID, value = Dist.CLIENT)
public final class DungeonMobClient {
    private DungeonMobClient() {
    }

    @SubscribeEvent
    public static void renderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(DungeonMobRegistry.HAZARD.get(), MobHazardRenderer::new);
        event.registerEntityRenderer(DungeonMobRegistry.SHOT.get(), MobShotRenderer::new);
        com.mmorpg.client.model.donjonmob.mine.MineMobsClient.renderers(event);
        com.mmorpg.client.model.donjonmob.crypte.CrypteMobsClient.renderers(event);
        com.mmorpg.client.model.donjonmob.galion.GalionMobsClient.renderers(event);
        com.mmorpg.client.model.donjonmob.grotte.GrotteMobsClient.renderers(event);
        com.mmorpg.client.model.donjonmob.jardins.JardinsMobsClient.renderers(event);
        com.mmorpg.client.model.donjonmob.tombeau.TombeauMobsClient.renderers(event);
        com.mmorpg.client.model.donjonmob.catacombes.CatacombesMobsClient.renderers(event);
        com.mmorpg.client.model.donjonmob.forge.ForgeMobsClient.renderers(event);
        com.mmorpg.client.model.donjonmob.manoir.ManoirMobsClient.renderers(event);
        com.mmorpg.client.model.donjonmob.jade.JadeMobsClient.renderers(event);
        com.mmorpg.client.model.donjonmob.labo.LaboMobsClient.renderers(event);
        com.mmorpg.client.model.donjonmob.forteresse.ForteresseMobsClient.renderers(event);
        com.mmorpg.client.model.donjonmob.englouti.EngloutiMobsClient.renderers(event);
        com.mmorpg.client.model.donjonmob.biblio.BiblioMobsClient.renderers(event);
        com.mmorpg.client.model.donjonmob.colisee.ColiseeMobsClient.renderers(event);
        com.mmorpg.client.model.donjonmob.sanctuaire.SanctuaireMobsClient.renderers(event);
        com.mmorpg.client.model.donjonmob.horloge.HorlogeMobsClient.renderers(event);
        com.mmorpg.client.model.donjonmob.tempetes.TempetesMobsClient.renderers(event);
        com.mmorpg.client.model.donjonmob.silence.SilenceMobsClient.renderers(event);
        com.mmorpg.client.model.donjonmob.citadelle.CitadelleMobsClient.renderers(event);
    }

    @SubscribeEvent
    public static void layers(EntityRenderersEvent.RegisterLayerDefinitions event) {
        com.mmorpg.client.model.donjonmob.mine.MineMobsClient.layers(event);
        com.mmorpg.client.model.donjonmob.crypte.CrypteMobsClient.layers(event);
        com.mmorpg.client.model.donjonmob.galion.GalionMobsClient.layers(event);
        com.mmorpg.client.model.donjonmob.grotte.GrotteMobsClient.layers(event);
        com.mmorpg.client.model.donjonmob.jardins.JardinsMobsClient.layers(event);
        com.mmorpg.client.model.donjonmob.tombeau.TombeauMobsClient.layers(event);
        com.mmorpg.client.model.donjonmob.catacombes.CatacombesMobsClient.layers(event);
        com.mmorpg.client.model.donjonmob.forge.ForgeMobsClient.layers(event);
        com.mmorpg.client.model.donjonmob.manoir.ManoirMobsClient.layers(event);
        com.mmorpg.client.model.donjonmob.jade.JadeMobsClient.layers(event);
        com.mmorpg.client.model.donjonmob.labo.LaboMobsClient.layers(event);
        com.mmorpg.client.model.donjonmob.forteresse.ForteresseMobsClient.layers(event);
        com.mmorpg.client.model.donjonmob.englouti.EngloutiMobsClient.layers(event);
        com.mmorpg.client.model.donjonmob.biblio.BiblioMobsClient.layers(event);
        com.mmorpg.client.model.donjonmob.colisee.ColiseeMobsClient.layers(event);
        com.mmorpg.client.model.donjonmob.sanctuaire.SanctuaireMobsClient.layers(event);
        com.mmorpg.client.model.donjonmob.horloge.HorlogeMobsClient.layers(event);
        com.mmorpg.client.model.donjonmob.tempetes.TempetesMobsClient.layers(event);
        com.mmorpg.client.model.donjonmob.silence.SilenceMobsClient.layers(event);
        com.mmorpg.client.model.donjonmob.citadelle.CitadelleMobsClient.layers(event);
    }
}
