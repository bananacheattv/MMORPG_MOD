package com.mmorpg.entity.donjonmob.horloge;

import com.mmorpg.entity.donjonmob.DungeonMob;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;

/** Socle des mobs du Tour de l'Horloge : sons nommes et delais des attaques (indices d'animation). */
abstract class HorlogeMob extends DungeonMob {
    protected final String key;
    /** Delai restant avant chaque attaque, par indice d'animation. */
    protected final int[] cooldown = new int[8];

    protected HorlogeMob(EntityType<? extends Monster> type, Level level, String key, int[] lengths, int[] strikes) {
        super(type, level, key, lengths, strikes);
        this.key = key;
    }

    protected void play(String name, float volume) {
        sound(HorlogeMobs.snd(key + "." + name), volume, 0.95F + random.nextFloat() * 0.1F);
    }

    @Override
    protected boolean movementLocked() {
        return attack >= 0 || super.movementLocked();
    }

    @Override
    protected void serverTick(ServerLevel level) {
        for (int i = 0; i < cooldown.length; i++) if (cooldown[i] > 0) cooldown[i]--;
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return HorlogeMobs.snd(key + ".ambiance");
    }

    @Override
    public int getAmbientSoundInterval() {
        return 140;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return HorlogeMobs.snd(key + ".cri");
    }

    @Override
    protected SoundEvent getDeathSound() {
        return HorlogeMobs.snd(key + ".mort");
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        playSound(HorlogeMobs.snd(key + ".pas"), 0.55F, 0.9F + random.nextFloat() * 0.2F);
    }
}
