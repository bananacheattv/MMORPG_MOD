package com.mmorpg.client;

import com.mmorpg.MMORPG;
import com.mmorpg.registry.ModEntities;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;

/** Un renderer pour chaque type du registre ModEntities, avec les textures du mod. */
@EventBusSubscriber(modid = MMORPG.MODID, value = Dist.CLIENT)
public final class ClientRenderers {
    private ClientRenderers() {
    }

    @SubscribeEvent
    public static void register(EntityRenderersEvent.RegisterRenderers event) {
        for(int i=0;i<10;i++){final int tier=i;event.registerEntityRenderer(ModEntities.GUILD_GUARDIANS.get(i).get(),c->new com.mmorpg.client.model.YggdrasilRenderer(c,tier));}
        event.registerEntityRenderer(ModEntities.ARENA_DRONE.get(),com.mmorpg.client.model.ArenaDroneRenderer::new);
        event.registerEntityRenderer(ModEntities.ARENA_CRYSTAL.get(),com.mmorpg.client.model.ArenaCrystalRenderer::new);
        event.registerEntityRenderer(ModEntities.MAGIC_PROJECTILE.get(), com.mmorpg.client.fx.MagicProjectileRenderer::new);
        event.registerEntityRenderer(ModEntities.SPELL_PROJECTILE.get(), com.mmorpg.client.fx.SpellProjectileRenderer::new);
        event.registerEntityRenderer(ModEntities.SKILL_FX.get(), com.mmorpg.client.fx.SkillFxRenderer::new);
        event.registerEntityRenderer(ModEntities.PET.get(), com.mmorpg.client.model.pet.PetRenderer::new);     // familiers 3D animes
        ModEntities.MOUNTS.forEach((type, entity) -> event.registerEntityRenderer(entity.get(),
                c -> new com.mmorpg.client.model.mount.MountRenderer(c, type)));     // montures 3D animees
        event.registerEntityRenderer(ModEntities.HUB_GUIDE.get(), com.mmorpg.client.model.imported.HubGuideRenderer::new);
        event.registerEntityRenderer(ModEntities.MASCOT.get(), com.mmorpg.client.model.pet.MascotRenderer::new);
        event.registerEntityRenderer(ModEntities.NPC.get(), com.mmorpg.client.model.imported.AuthoredNpcRenderer::new);
        event.registerEntityRenderer(ModEntities.TRAINING_DUMMY.get(), com.mmorpg.client.model.dummy.DummyRenderer::new);
        event.registerEntityRenderer(ModEntities.CLASS_MASTER.get(), com.mmorpg.client.model.imported.AuthoredMasterRenderer::new);
    }
}
