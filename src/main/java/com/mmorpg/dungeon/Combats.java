package com.mmorpg.dungeon;

import com.mmorpg.dungeon.TrialData.Trial;
import com.mmorpg.network.Net;
import com.mmorpg.network.Payloads;
import com.mmorpg.registry.ModSounds;
import com.mmorpg.world.DungeonBuilder.DungeonType;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

/** Salles de combat : vagues, champion, totems, defense, cercles et embuscades. */
final class Combats {
    private Combats() {
    }

    static Epreuve create(ServerLevel l, Trial t, Blueprint.Spec s, DungeonType type, long seed) {
        return switch (s.k) {
            case "waves" -> new Vagues(l, t, s, type, seed);
            case "elite" -> new Champion(l, t, s, type, seed);
            case "totems" -> new Totems(l, t, s, type, seed);
            case "defense" -> new Defense(l, t, s, type, seed);
            case "cercles" -> new Cercles(l, t, s, type, seed);
            case TrialData.AMBUSH -> new Embuscade(l, t, s, type, seed);
            default -> null;
        };
    }

    /** Nombre de vagues : trois, quatre en mythique. */
    static int waves(int diff) {
        return 3 + (diff >= 2 ? 1 : 0);
    }

    private abstract static class Combat extends Epreuve {
        final List<UUID> mobs = new ArrayList<>();
        int[][] points;
        boolean started;
        int most;
        /** Apres une apparition, un troncon qui vient de se charger ne retrouve pas encore ses monstres. */
        long grace, lastFall;
        private int lastAlive;

        Combat(ServerLevel l, Trial t, Blueprint.Spec s, DungeonType type, long seed) {
            super(l, t, s, type, seed);
        }

        @Override void arm() {
            points = points("spawn");
            started = false;
        }

        @Override void stop() {
            super.stop();
            for (UUID id : new ArrayList<>(mobs)) {
                Entity e = level.getEntity(id);
                if (e != null) level.sendParticles(ParticleTypes.POOF, e.getX(), e.getY() + 1, e.getZ(), 10, 0.3, 0.5, 0.3, 0.02);
            }
            discard(mobs);
        }

        int extra(int players) {
            return Math.max(0, players - 1) * 2;
        }

        void wave(int count, int lvl, int first) {
            for (int i = 0; i < count; i++) spawn(mob(first + i), points[(first + i) % points.length], lvl, mobs);
            most = Math.max(count, mobs.size());
            lastAlive = mobs.size();
            grace = level.getGameTime() + 40;
            lastFall = level.getGameTime();
        }

        /** Compte les vivants ; les derniers se devoilent, ceux qui sortent de la salle y sont ramenes. */
        int alive(long now) {
            if (now < grace) return Math.max(1, mobs.size());
            prune(mobs);
            if (mobs.size() != lastAlive) {
                lastAlive = mobs.size();
                lastFall = now;
            }
            var area = bounds().inflate(5);
            for (UUID id : mobs) {
                Entity e = level.getEntity(id);
                if (e == null) continue;
                if (!area.contains(e.position())) {
                    BlockPos b = at(points[rnd.nextInt(points.length)]);
                    e.teleportTo(b.getX() + 0.5, b.getY(), b.getZ() + 0.5);
                    e.setDeltaMovement(Vec3.ZERO);
                }
                if (now - lastFall > 400 && e instanceof LivingEntity le) le.addEffect(new MobEffectInstance(MobEffects.GLOWING, 60, 0, false, false));
            }
            return mobs.size();
        }

        void announce(String title, String sub, int style, int color, String mark) {
            for (ServerPlayer p : TrialManager.inside(level, t)) Net.toPlayer(p, new Payloads.AreaEntry(title, sub, style, color, mark));
        }

        void horn() {
            sound(at(s.p), ModSounds.HORN.get(), 1.4F, 1F);
            sound(at(s.p), ModSounds.BOOM.get(), 0.9F, 1F);
        }

        ServerPlayer any(List<ServerPlayer> in) {
            return in.isEmpty() ? null : in.getFirst();
        }

        /** Test automatique : terrasse tout ce qui est apparu. */
        void slay(ServerPlayer p) {
            for (UUID id : List.copyOf(mobs)) {
                Entity e = level.getEntity(id);
                if (e != null) e.discard();
            }
            grace = 0;
        }
    }

    // ================================================================== vagues

    private static final class Vagues extends Combat {
        private int wave;
        private long next = -1;

        Vagues(ServerLevel l, Trial t, Blueprint.Spec s, DungeonType type, long seed) {
            super(l, t, s, type, seed);
        }

        @Override void tick(List<ServerPlayer> in, long now) {
            if (!started) {
                if (in.isEmpty()) return;
                started = true;
                send(1, in.size());
                return;
            }
            if (alive(now) > 0) return;
            if (wave >= waves(diff)) {
                win(any(in));
            } else if (next < 0) {
                next = now + 60;
                sayAll("Vague " + wave + " vaincue : reprenez votre souffle…", OK);
            } else if (now >= next && !in.isEmpty()) {
                send(wave + 1, in.size());
            }
        }

        private void send(int n, int players) {
            wave = n;
            next = -1;
            boolean last = n == waves(diff);
            int count = Math.min(16, 3 + n + diff + extra(players));
            wave(count, t.level() + diff + (last ? 2 : 0), n * 3);
            horn();
            announce(last ? "VAGUE FINALE" : "VAGUE " + n, n == 1 ? count + " ennemis · " + waves(diff) + " vagues" : count + " ennemis surgissent !", Payloads.AreaEntry.WAVE, last ? 0xFF4A30 : 0xFFB040, n + "/" + waves(diff));
        }

        @Override String bar() {
            return started ? "Vague " + wave + " / " + waves(diff) + " · Ennemis restants : " + mobs.size() + (next >= 0 ? " · Prochaine vague…" : "") : null;
        }

        @Override float progress() {
            return most == 0 ? 0 : mobs.size() / (float) most;
        }

        @Override void solve(ServerPlayer p) {
            for (int i = 0; i < 20 && !over; i++) {
                next = next < 0 ? -1 : 0;
                tick(List.of(p), level.getGameTime());
                slay(p);
            }
        }
    }

    // ================================================================== champion

    private static final class Champion extends Combat {
        private UUID chief;
        private String name = "Champion";

        Champion(ServerLevel l, Trial t, Blueprint.Spec s, DungeonType type, long seed) {
            super(l, t, s, type, seed);
        }

        @Override void tick(List<ServerPlayer> in, long now) {
            if (!started) {
                if (in.isEmpty()) return;
                started = true;
                Entity e = spawn(type.elite, points[0], t.level() + 5 + diff * 2, mobs);
                if (e instanceof LivingEntity le) {
                    chief = e.getUUID();
                    name = e.getName().getString();
                    var scale = le.getAttribute(Attributes.SCALE);
                    if (scale != null) scale.setBaseValue(scale.getBaseValue() * 1.45);
                    level.sendParticles(ParticleTypes.PORTAL, e.getX(), e.getY() + 2, e.getZ(), 60, 0.8, 1.6, 0.8, 0.6);
                }
                wave(Math.min(10, 2 + diff + extra(in.size())), t.level() + diff, 1);
                sound(at(s.p), ModSounds.GROWL.get(), 1.6F, 0.8F);
                horn();
                announce(name.toUpperCase(java.util.Locale.ROOT), "Terrassez-le pour avancer !", Payloads.AreaEntry.BOSS_ROOM, 0xFF8A30, "Champion du donjon");
                return;
            }
            if (alive(now) == 0) win(any(in));
        }

        @Override String bar() {
            return started ? name + " · Ennemis restants : " + mobs.size() : null;
        }

        @Override float progress() {
            if (chief != null && level.getEntity(chief) instanceof LivingEntity e && e.isAlive()) {
                var d = e.getExistingDataOrNull(com.mmorpg.registry.ModAttachments.MOB);
                return d != null && d.maxHp > 0 ? Math.clamp(d.hp / d.maxHp, 0F, 1F) : e.getHealth() / e.getMaxHealth();
            }
            return most == 0 ? 0 : mobs.size() / (float) most * 0.3F;
        }

        @Override void solve(ServerPlayer p) {
            tick(List.of(p), level.getGameTime());
            slay(p);
            tick(List.of(p), level.getGameTime());
        }
    }

    // ================================================================== totems

    private static final class Totems extends Combat {
        private int[] hp;
        private long next;

        Totems(ServerLevel l, Trial t, Blueprint.Spec s, DungeonType type, long seed) {
            super(l, t, s, type, seed);
        }

        private int max() {
            return 8 + diff * 3;
        }

        @Override void arm() {
            super.arm();
            points = points.length == 0 ? s.pads : points;
            hp = new int[s.pads.length];
            java.util.Arrays.fill(hp, max());
            for (int[] p : s.pads) paint(p, size(), s.s[0]);
        }

        private int left() {
            int n = 0;
            for (int h : hp) if (h > 0) n++;
            return n;
        }

        /** Un monstre surgit au pied d'un totem encore debout. */
        private void call(int n) {
            for (int k = 0; k < n; k++) {
                int i;
                do i = rnd.nextInt(hp.length); while (hp[i] <= 0);
                int[] p = s.pads[i];
                BlockPos c = at(p);
                Vec3 from = center(p, size());
                BlockPos spot = null;
                for (int[] d : new int[][]{{2, 0}, {-2, 0}, {0, 2}, {0, -2}, {2, 2}, {-2, -2}, {3, 0}, {0, 3}}) for (int dy = 0; dy >= -3 && spot == null; dy--) {
                    BlockPos q = c.offset(d[0], dy, d[1]);
                    if (level.isEmptyBlock(q) && level.isEmptyBlock(q.above()) && !level.getBlockState(q.below()).getCollisionShape(level, q.below()).isEmpty()) spot = q;
                }
                if (spot == null) continue;
                spawn(mob(rnd.nextInt(16)), new int[]{spot.getX() - o.getX(), spot.getY() - o.getY() + 1, spot.getZ() - o.getZ()}, t.level() + diff, mobs);
                line(from, Vec3.atCenterOf(spot), 0xC060FF, 0.3);
            }
            most = Math.max(most, mobs.size());
        }

        @Override void tick(List<ServerPlayer> in, long now) {
            if (in.isEmpty()) return;
            if (!started) {
                started = true;
                next = now + 120;
                call(Math.min(4, 2 + diff));
                horn();
                announce(t.title(), hp.length + " totems à briser", Payloads.AreaEntry.WAVE, 0xC060FF, "");
                return;
            }
            prune(mobs);
            if (now % 10 == 0) for (int i = 0; i < hp.length; i++) if (hp[i] > 0) sparkle(center(s.pads[i], size()), 0xC060FF, 5, 0.6);
            if (now >= next) {
                next = now + Math.max(80, 150 - diff * 20 - extra(in.size()) * 8L);
                if (mobs.size() < 7 + extra(in.size())) call(1 + (left() > 2 ? 1 : 0));
            }
        }

        @Override boolean click(ServerPlayer p, BlockPos pos) {
            int k = padAt(s.pads, pos, size());
            if (k < 0) return false;
            if (hp[k] <= 0) return true;
            hp[k]--;
            Vec3 c = center(s.pads[k], size());
            level.sendParticles(new net.minecraft.core.particles.BlockParticleOption(ParticleTypes.BLOCK, Blueprint.state(s.s[0])), c.x, c.y, c.z, 12, 0.4, 0.5, 0.4, 0.05);
            sound(pos, net.minecraft.sounds.SoundEvents.AMETHYST_CLUSTER_HIT, 0.9F, 0.7F + 0.05F * (max() - hp[k]));
            say(p, "Totem : " + "█".repeat(hp[k]) + "░".repeat(max() - hp[k]), 0xE0A0FF);
            if (hp[k] == 0) {
                paint(s.pads[k], size(), "air");
                level.sendParticles(ParticleTypes.EXPLOSION, c.x, c.y, c.z, 3, 0.4, 0.4, 0.4, 0);
                sound(pos, ModSounds.BOOM.get(), 1.4F, 1.1F);
                sayAll("Totem brisé : encore " + left() + ".", OK);
                if (left() == 0) win(p);
            }
            return true;
        }

        @Override String bar() {
            return started ? "Totems debout : " + left() + " / " + hp.length + " · Ennemis : " + mobs.size() : null;
        }

        @Override float progress() {
            int n = 0;
            for (int h : hp) n += h;
            return n / (float) (hp.length * max());
        }

        @Override void solve(ServerPlayer p) {
            tick(List.of(p), level.getGameTime());
            for (int[] a : s.pads) for (int i = 0; i < 40 && !over; i++) click(p, at(a));
        }
    }

    // ================================================================== defense

    private static final class Defense extends Combat {
        private static final int LIFE = 100;
        private int life, elapsed;
        private long next, retry;

        Defense(ServerLevel l, Trial t, Blueprint.Spec s, DungeonType type, long seed) {
            super(l, t, s, type, seed);
        }

        @Override void arm() {
            super.arm();
            life = LIFE;
            elapsed = 0;
            paint(s.p, new int[]{1, 1, 1}, s.s[0]);
        }

        private int total() {
            return num("time", 60) * 4;                                     // en passages de cinq ticks
        }

        @Override boolean click(ServerPlayer p, BlockPos pos) {
            if (!pos.equals(at(s.p))) return false;
            if (!started && level.getGameTime() >= retry) begin();
            return true;
        }

        private void begin() {
            started = true;
            next = 0;
            horn();
            announce(t.title(), "Tenez " + num("time", 60) + " secondes autour du cristal", Payloads.AreaEntry.WAVE, 0x60C0FF, "");
        }

        @Override void tick(List<ServerPlayer> in, long now) {
            Vec3 c = Vec3.atCenterOf(at(s.p));
            if (!started) {
                if (now % 20 == 0 && !in.isEmpty()) {
                    sparkle(c, 0x60C0FF, 12, 0.7);
                    if (now >= retry) sayAll("Touchez le cristal pour lancer le rituel.", INFO);
                }
                return;
            }
            if (in.isEmpty()) return;
            elapsed++;
            prune(mobs);
            if (now >= next) {
                next = now + Math.max(50, 100 - diff * 12);
                if (mobs.size() < 8 + extra(in.size())) wave(2 + (elapsed > total() / 2 ? 1 : 0) + extra(in.size()) / 2, t.level() + diff, rnd.nextInt(24));
            }
            int hurt = 0;
            for (UUID id : mobs) {
                if (!(level.getEntity(id) instanceof Mob m)) continue;
                double d = m.position().distanceTo(c);
                if (d < 3.2) {
                    hurt++;
                    if (now % 10 == 0) line(m.position().add(0, 1, 0), c, 0xFF4040, 0.4);
                } else if (m.getTarget() == null || m.distanceToSqr(m.getTarget()) > 36) {
                    m.getNavigation().moveTo(c.x, c.y, c.z, 1.1);           // sans proie toute proche, il marche sur le cristal
                }
            }
            if (hurt > 0 && now % 10 == 0) {
                life -= hurt * 2;
                sound(at(s.p), net.minecraft.sounds.SoundEvents.AMETHYST_CLUSTER_HIT, 1F, 1.6F);
            }
            if (now % 10 == 0) line(c, c.add(0, 5, 0), life > 40 ? 0x60C0FF : 0xFF6040, 0.4);
            if (life <= 0) {
                discard(mobs);
                error(at(s.p));
                sayAll("Le cristal s'éteint… Touchez-le pour recommencer le rituel.", BAD);
                arm();
                retry = now + 60;
            } else if (elapsed >= total()) {
                win(any(in));
            }
        }

        @Override String bar() {
            return started ? "Rituel : " + Math.max(0, (total() - elapsed) / 4) + " s · Cristal : " + life + " %" : null;
        }

        @Override float progress() {
            return life / (float) LIFE;
        }

        @Override void solve(ServerPlayer p) {
            click(p, at(s.p));
            tick(List.of(p), level.getGameTime());
            elapsed = total();
            tick(List.of(p), level.getGameTime());
        }
    }

    // ================================================================== cercles

    private static final class Cercles extends Combat {
        private int[] charge;
        private long next;

        Cercles(ServerLevel l, Trial t, Blueprint.Spec s, DungeonType type, long seed) {
            super(l, t, s, type, seed);
        }

        @Override void arm() {
            super.arm();
            charge = new int[s.pads.length];
        }

        private int full() {
            return (num("time", 9) + diff) * 4;
        }

        private int done() {
            int n = 0;
            for (int c : charge) if (c >= full()) n++;
            return n;
        }

        @Override void tick(List<ServerPlayer> in, long now) {
            if (in.isEmpty()) return;
            if (!started) {
                started = true;
                next = now + 60;
                horn();
                announce(t.title(), charge.length + " cercles à charger", Payloads.AreaEntry.WAVE, 0xFFD060, "");
            }
            prune(mobs);
            if (now >= next) {
                next = now + Math.max(60, 120 - diff * 15);
                if (mobs.size() < 7 + extra(in.size())) wave(2 + extra(in.size()) / 2, t.level() + diff, rnd.nextInt(24));
            }
            double r = num("r", 3);
            for (int i = 0; i < charge.length; i++) {
                BlockPos b = at(s.pads[i]);
                Vec3 c = new Vec3(b.getX() + 0.5, b.getY() + 0.1, b.getZ() + 0.5);
                boolean ok = charge[i] >= full(), held = false;
                for (ServerPlayer p : in) if (Math.hypot(p.getX() - c.x, p.getZ() - c.z) <= r && Math.abs(p.getY() - c.y) < 3) held = true;
                if (!ok) {
                    if (held) charge[i]++;
                    else if (charge[i] > 0 && now % 10 == 0) charge[i]--;
                    if (charge[i] >= full()) {
                        sound(b, ModSounds.CHIME.get(), 1.4F, 0.8F + done() * 0.15F);
                        sayAll("Cercle chargé : " + done() + " / " + charge.length, OK);
                    }
                }
                if (now % 10 == 0) {
                    int n = 28, lit = ok ? n : charge[i] * n / full();
                    for (int k = 0; k < n; k++) {
                        double a = Math.PI * 2 * k / n;
                        sparkle(c.add(Math.cos(a) * r, 0.05, Math.sin(a) * r), k < lit ? 0x70FF90 : held ? 0xFFE060 : 0xFF9040, 1, 0.02);
                    }
                }
            }
            if (done() == charge.length) win(any(in));
        }

        @Override String bar() {
            if (!started) return null;
            int now = 0;
            for (int c : charge) if (c < full()) now = Math.max(now, c);
            return "Cercles chargés : " + done() + " / " + charge.length + (now > 0 ? " · en cours : " + now * 100 / full() + " %" : "");
        }

        @Override float progress() {
            int n = 0;
            for (int c : charge) n += Math.min(c, full());
            return n / (float) (charge.length * full());
        }

        @Override void solve(ServerPlayer p) {
            for (int[] a : s.pads) {
                BlockPos b = at(a);
                p.setPos(b.getX() + 0.5, b.getY(), b.getZ() + 0.5);
                for (int i = 0; i < full() + 2 && !over; i++) tick(List.of(p), level.getGameTime());
            }
        }
    }

    // ================================================================== embuscade

    private static final class Embuscade extends Combat {
        Embuscade(ServerLevel l, Trial t, Blueprint.Spec s, DungeonType type, long seed) {
            super(l, t, s, type, seed);
        }

        @Override void tick(List<ServerPlayer> in, long now) {
            if (!started) {
                if (in.isEmpty()) return;
                started = true;
                int count = Math.min(9, 2 + diff + extra(in.size()));
                wave(count, t.level() + diff, rnd.nextInt(16));
                sound(at(s.p), ModSounds.GROWL.get(), 1F, 1.1F);
                announce("EMBUSCADE", count + " ennemis surgissent !", Payloads.AreaEntry.WAVE, 0xFF9030, "");
                return;
            }
            if (alive(now) == 0) {
                sayAll("Embuscade repoussée.", OK);
                win(any(in));
            }
        }

        @Override String bar() {
            return started ? "Embuscade · Ennemis restants : " + mobs.size() : null;
        }

        @Override float progress() {
            return most == 0 ? 0 : mobs.size() / (float) most;
        }

        @Override void solve(ServerPlayer p) {
            tick(List.of(p), level.getGameTime());
            slay(p);
            tick(List.of(p), level.getGameTime());
        }
    }
}
