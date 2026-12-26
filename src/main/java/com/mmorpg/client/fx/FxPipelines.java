package com.mmorpg.client.fx;

import com.mmorpg.MMORPG;
import com.mojang.renderpearl.api.pipeline.BlendFunction;
import com.mojang.renderpearl.api.pipeline.ColorTargetState;
import com.mojang.renderpearl.api.pipeline.CompareOp;
import com.mojang.renderpearl.api.pipeline.DepthStencilState;
import com.mojang.renderpearl.api.pipeline.RenderPipeline;
import net.minecraft.client.renderer.RenderPipelines;
import net.minecraft.client.renderer.rendertype.RenderSetup;
import net.minecraft.client.renderer.rendertype.RenderType;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Util;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.RegisterRenderPipelinesEvent;

import java.util.function.Function;

/**
 * Pipeline de rendu vraiment additif pour les effets lumineux (le pipeline « eyes » de Minecraft est en melange translucide :
 * une lueur y assombrit ce qu'elle recouvre). Meme shader que « eyes » (texture x couleur, sans eclairage), melange ONE + ONE,
 * test de profondeur sans ecriture : les lueurs s'additionnent entre elles et au decor.
 */
@EventBusSubscriber(modid = MMORPG.MODID, value = Dist.CLIENT)
public final class FxPipelines {
    public static final RenderPipeline ADDITIVE = RenderPipeline.builder(RenderPipelines.ENTITY_NO_LIGHTMAP_SNIPPET, RenderPipelines.EYES_SNIPPET)
            .withLocation(MMORPG.id("pipeline/fx_additive"))
            .withColorTargetState(new ColorTargetState(BlendFunction.ADDITIVE))
            .withDepthStencilState(new DepthStencilState(CompareOp.GREATER_THAN_OR_EQUAL, false))
            .build();

    private static final Function<Identifier, RenderType> TYPES = Util.memoize(
            texture -> RenderType.create("mmorpg_fx_additive", RenderSetup.builder(ADDITIVE).withTexture("Sampler0", texture).sortOnUpload().createRenderSetup()));

    private FxPipelines() {
    }

    public static RenderType additive(Identifier texture) {
        return TYPES.apply(texture);
    }

    @SubscribeEvent
    public static void register(RegisterRenderPipelinesEvent event) {
        event.registerPipeline(ADDITIVE);
    }
}
