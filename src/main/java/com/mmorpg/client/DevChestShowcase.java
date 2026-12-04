package com.mmorpg.client;

import com.mmorpg.block.chest.DungeonChestBlockEntity;
import com.mmorpg.block.crate.CrateBlock;
import com.mmorpg.block.crate.CrateBlockEntity;
import com.mmorpg.block.crate.CrateTier;
import com.mmorpg.registry.ModBlocks;
import net.minecraft.client.Minecraft;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.block.ChestBlock;

import java.util.ArrayList;
import java.util.List;

/** Vitrine des coffres (-Pshowcase=coffres) : caisses par rarete (fermees puis ouvertes) et coffre de donjon anime. Rendu cote client uniquement. */
final class DevChestShowcase {
    private static int tick, wait;
    private static boolean loadingSeen, shotOpen;
    private static final List<BlockPos> crates = new ArrayList<>();
    private static BlockPos dungeon;

    private DevChestShowcase() {
    }

    static void phase(Minecraft mc, String me, boolean hands) {
        if (com.mmorpg.client.LoadingClient.active()) {
            loadingSeen = true;
            wait = 0;
            return;
        }
        // ecran de choix du personnage (nouveau monde) : jouer avec le premier personnage, puis attendre la fin de la cinematique
        if (tick == 0 && mc.gui.screen() instanceof com.mmorpg.client.screen.CharacterSelectScreen cs) {
            if (++wait == 40) try { var m = cs.getClass().getDeclaredMethod("play"); m.setAccessible(true); m.invoke(cs); } catch (Exception ex) { throw new RuntimeException(ex); }
            return;
        }
        if (tick == 0 && (mc.gui.screen() != null || com.mmorpg.client.cinematic.CinematicClient.active())) { if (com.mmorpg.client.cinematic.CinematicClient.active()) wait = 0; return; }
        if (!loadingSeen && ++wait < 1800) return;
        int t = ++tick;
        var level = mc.level;
        if (level == null || mc.player == null) return;
        if (hands) {
            hands(mc, t);
            return;
        }
        if (t == 5) {
            mc.getWindow().setWindowed(1280, 720);
            mc.player.setYRot(0);
            mc.player.setXRot(18);
        }
        var look = Direction.fromYRot(mc.player.getYRot());
        Direction right = look.getClockWise();
        BlockPos base = mc.player.blockPosition().relative(look, 9);
        if (t == 20) {
            for (int i = 0; i < 7; i++) {
                BlockPos pos = base.relative(right, (i - 3) * 3);
                level.setBlock(pos, ModBlocks.CRATES.get(CrateTier.values()[i]).get().defaultBlockState().setValue(CrateBlock.FACING, look.getOpposite()), 3);
                crates.add(pos);
            }
            dungeon = base.relative(look, -3);
            level.setBlock(dungeon, ModBlocks.DUNGEON_CHEST.get().defaultBlockState().setValue(ChestBlock.FACING, look.getOpposite()), 3);
        }
        if (t == 80) Minecraft.getInstance().gui.hud.toggle();
        if (t == 90) DevShowcase.shot(mc, "caisses_fermees");
        if (t == 100) {
            long now = level.getGameTime();
            List<String> reel = new ArrayList<>();
            for (int i = 0; i < 40; i++) reel.add("mmorpg:piece_or");
            for (BlockPos pos : crates) {
                if (level.getBlockEntity(pos) instanceof CrateBlockEntity be) be.start(reel, 34, now, mc.player.getUUID(), "Test", "");
            }
            if (level.getBlockEntity(dungeon) instanceof DungeonChestBlockEntity be) be.triggerEvent(1, 1);
        }
        if (t == 230) DevShowcase.shot(mc, "caisses_ouverture_debut");
        if (t == 270) DevShowcase.shot(mc, "caisses_ouvertes_etoile");
        if (t == 330) DevShowcase.shot(mc, "caisses_ouvertes_tenue");
        if (t == 340 && level.getBlockEntity(dungeon) instanceof DungeonChestBlockEntity be) be.triggerEvent(1, 0);
        if (t == 350) DevShowcase.shot(mc, "coffre_donjon_fermeture");
        if (t == 450) DevShowcase.shot(mc, "coffre_donjon_ferme");
        // gros plan de chaque caisse : posee a 3 blocs devant le joueur, fermee puis ouverte (couvercle leve)
        if (t == 455) {
            level.setBlock(dungeon, net.minecraft.world.level.block.Blocks.AIR.defaultBlockState(), 3);
            mc.options.fov().set(40);
            Minecraft.getInstance().gui.hud.toggle();          // interface visible : nom de la caisse et roue au-dessus du coffre agrandi
        }
        if (t >= 460 && t < 460 + 7 * 100) {
            int i = (t - 460) / 100, k = (t - 460) % 100;
            CrateTier tier = CrateTier.values()[i];
            BlockPos close = mc.player.blockPosition().relative(look, 5);
            if (k == 0) {
                level.setBlock(close, ModBlocks.CRATES.get(tier).get().defaultBlockState().setValue(CrateBlock.FACING, look.getOpposite()), 3);
                double dx = close.getX() + .5 - mc.player.getX(), dz = close.getZ() + .5 - mc.player.getZ(), dy = close.getY() + 1.1 - mc.player.getEyeY();
                mc.player.setYRot((float) Math.toDegrees(-Math.atan2(dx, dz)));
                mc.player.setXRot((float) Math.toDegrees(-Math.atan2(dy, Math.hypot(dx, dz))));
                shotOpen = false;
            }
            if (k == 1 && level.getBlockEntity(close) instanceof CrateBlockEntity be) be.yaw = 150f;   // vue de trois quarts
            if (k == 30) DevShowcase.shot(mc, "caisse_" + tier.id);          // la section du tronçon est recompilee avant la capture
            if (k == 32 && level.getBlockEntity(close) instanceof CrateBlockEntity be) {
                List<String> reel = new ArrayList<>();
                for (int n = 0; n < 40; n++) reel.add("mmorpg:piece_or");
                be.start(reel, 34, level.getGameTime(), mc.player.getUUID(), "Test", "");
            }
            // couvercle grand ouvert entre ~24 et ~43 ticks de jeu apres le depart (le serveur peut ralentir sous Mesa)
            if (k > 32 && !shotOpen && level.getBlockEntity(close) instanceof CrateBlockEntity be && level.getGameTime() - be.startTick >= 30) {
                DevShowcase.shot(mc, "caisse_" + tier.id + "_ouverte");
                shotOpen = true;
            }
        }
        if (t == 460 + 7 * 100 + 5) DevShowcase.stop(mc);
    }

    /** Mode -Pshowcase=lucky_main : lucky blocks et caisse tenus en main (1re et 3e personne), a cote d'un lucky block pose. */
    private static void hands(Minecraft mc, int t) {
        if (t == 5) {
            mc.getWindow().setWindowed(1280, 720);
            mc.player.setYRot(0);
            mc.player.setXRot(10);
            mc.options.fov().set(70);
            mc.options.mainHand().set(net.minecraft.world.entity.HumanoidArm.LEFT);   // objet en bas a gauche : la minicarte couvre le bas droit
            mc.options.broadcastOptions();
            mc.options.setCameraType(net.minecraft.client.CameraType.FIRST_PERSON);
        }
        if (t == 10 || t == 30 || t == 45) {          // repete : les droits operateur arrivent parfois apres les premieres commandes
            BlockPos pos = mc.player.blockPosition().relative(Direction.SOUTH, 2).relative(Direction.WEST, 2);
            cmd(mc, "setblock " + pos.getX() + " " + pos.getY() + " " + pos.getZ() + " mmorpg:lucky_celeste");
            String[] hot = {"lucky_celeste", "lucky_sylvestre", "lucky_infernal", "lucky_givre", "lucky_neant", "caisse_mythique_bloc", "lucky_block"};
            for (int i = 0; i < hot.length; i++) cmd(mc, "item replace entity @s hotbar." + i + " with mmorpg:" + hot[i]);
            mc.player.getInventory().setSelectedSlot(0);
        }
        if (t == 55) mc.gui.hud.getChat().clearMessages(false);
        if (t == 60) DevShowcase.shot(mc, "lucky_main_1re_personne");
        if (t == 62) mc.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_FRONT);
        if (t == 90) DevShowcase.shot(mc, "lucky_main_3e_personne");
        if (t == 92) mc.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_BACK);
        if (t == 120) DevShowcase.shot(mc, "lucky_main_3e_personne_dos");
        if (t == 122) {
            mc.options.setCameraType(net.minecraft.client.CameraType.FIRST_PERSON);
            mc.player.getInventory().setSelectedSlot(4);
        }
        if (t == 150) DevShowcase.shot(mc, "lucky_neant_main");
        if (t == 152) mc.player.getInventory().setSelectedSlot(5);
        if (t == 180) DevShowcase.shot(mc, "caisse_main_1re_personne");
        if (t == 182) mc.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_FRONT);
        if (t == 210) DevShowcase.shot(mc, "caisse_main_3e_personne");
        if (t == 215) {
            mc.options.mainHand().set(net.minecraft.world.entity.HumanoidArm.RIGHT);
            mc.options.broadcastOptions();
            DevShowcase.stop(mc);
        }
    }

    private static void cmd(Minecraft mc, String command) {
        mc.player.connection.sendCommand(command);
    }
}
