package com.mmorpg.skill;

import com.mmorpg.MMORPG;
import com.mmorpg.server.Scheduler;
import net.minecraft.core.registries.Registries;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

import java.util.LinkedHashMap;
import java.util.Map;

/**
 * Sons des competences du joueur (enregistrements reels CC0 montes par tools/mob_sfx/competences.py, fichiers dans
 * assets/mmorpg/sounds/competence/). Chaque competence a sa partition : des sons poses au tick pres sur son animation
 * (elan, coup, impact, retombee), joues a la position du lanceur.
 */
public final class SkillSounds {
    public static final DeferredRegister<SoundEvent> SOUNDS = DeferredRegister.create(Registries.SOUND_EVENT, MMORPG.MODID);

    private static final Map<String, DeferredHolder<SoundEvent, SoundEvent>> EVENTS = new LinkedHashMap<>();

    static {
        for (String n : SkillSoundScore.NAMES) {
            String id = "competence." + n;
            EVENTS.put(n, SOUNDS.register(id, () -> SoundEvent.createVariableRangeEvent(MMORPG.id(id))));
        }
    }

    private SkillSounds() {
    }

    public static void register(IEventBus bus) {
        SOUNDS.register(bus);
    }

    /** Joue la partition de la competence, au tick pres, a la position du lanceur (qui peut s'etre deplace). */
    public static void play(ServerPlayer p, String skill) {
        if (!(p.level() instanceof ServerLevel level)) return;
        for (SkillSoundScore.Cue c : SkillSoundScore.score(skill)) {
            if (c.tick() <= 0) at(level, p.position().add(0, 1, 0), c.name(), c.volume(), c.pitch());
            else Scheduler.later(level, c.tick(), () -> {
                if (p.isAlive()) at(level, p.position().add(0, 1, 0), c.name(), c.volume(), c.pitch());
            });
        }
    }

    /** Joue un son de competence a une position (leger ecart de hauteur pour eviter la repetition mecanique). */
    public static void at(ServerLevel level, Vec3 pos, String name, float volume, float pitch) {
        DeferredHolder<SoundEvent, SoundEvent> h = EVENTS.get(name);
        if (h == null) return;
        float jitter = 0.97f + level.getRandom().nextFloat() * 0.06f;
        level.playSound(null, pos.x, pos.y, pos.z, h.get(), SoundSource.PLAYERS, volume, pitch * jitter);
    }
}
