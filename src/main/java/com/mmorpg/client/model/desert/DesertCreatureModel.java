package com.mmorpg.client.model.desert;

import net.minecraft.client.animation.AnimationDefinition;
import net.minecraft.client.animation.KeyframeAnimation;
import net.minecraft.client.model.EntityModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import org.jspecify.annotations.Nullable;

/**
 * Modele anime commun de la famille des squelettes du desert. Animations : 0 = repos, 1 = deplacement (melange selon le
 * {@link Move mode}), puis les attaques jouees par-dessus, l'avant-derniere = degats, la derniere = mort (pilotee par
 * deathTime, figee a la fin).
 */
public class DesertCreatureModel extends EntityModel<DesertCreatureRenderState> {
    /** Comment l'animation 1 est melangee au repos. */
    public enum Move { WALK, ALERT, ALWAYS }

    private static final float DEG = (float) (Math.PI / 180.0);
    private final KeyframeAnimation[] anims;
    private final int[] lengthTicks;
    private final Move move;
    private final @Nullable ModelPart head;
    private final float headFollow;

    public DesertCreatureModel(ModelPart root, AnimationDefinition[] defs, int[] lengthTicks, Move move, String headPart, float headFollow) {
        super(root, RenderTypes::entityCutout);
        this.anims = new KeyframeAnimation[defs.length];
        for (int i = 0; i < defs.length; i++) anims[i] = defs[i].bake(root);
        this.lengthTicks = lengthTicks;
        this.move = move;
        this.head = root.createPartLookup().apply(headPart);
        this.headFollow = headFollow;
    }

    @Override
    public void setupAnim(DesertCreatureRenderState s) {
        super.setupAnim(s);
        int death = anims.length - 1;
        if (s.deathTime > 0.0F) {
            anims[death].apply((long) Math.min(s.deathTime * 50.0F, lengthTicks[death] * 50.0F - 1.0F), 1.0F);
            return;
        }
        boolean busy = false;
        for (int i = 2; i < death; i++) busy |= s.anims[i].isStarted();
        float damp = busy ? 0.3F : 1.0F;
        float w = switch (move) {
            case WALK -> Math.min(1.0F, s.walkAnimationSpeed * 2.2F);
            case ALERT -> s.alert ? 1.0F : 0.0F;
            case ALWAYS -> 1.0F;
        };
        if (w < 0.99F) anims[0].apply((long) (s.ageInTicks * 50.0F), (1.0F - w) * damp);
        if (w > 0.01F) {
            long t = move == Move.WALK ? (long) (s.walkAnimationPos * 50.0F * 0.9F) : (long) (s.ageInTicks * 50.0F);
            anims[1].apply(t, w * damp);
        }
        if (!busy && head != null && headFollow > 0.0F) {
            head.yRot += s.yRot * DEG * 0.5F * headFollow;
            head.xRot += s.xRot * DEG * 0.4F * headFollow;
        }
        for (int i = 2; i < death; i++) anims[i].apply(s.anims[i], s.ageInTicks);
    }
}
