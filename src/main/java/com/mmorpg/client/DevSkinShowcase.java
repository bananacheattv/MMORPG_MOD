package com.mmorpg.client;

import com.mmorpg.cosmetic.Cosmetic;
import com.mmorpg.network.Payloads;
import net.minecraft.client.CameraType;
import net.minecraft.client.Minecraft;

/**
 * Vitrine -Pshowcase=montures_skins : les cinq montures du lot du 04/12 posees en decor (vue d'ensemble puis gros plans),
 * puis les apparences d'armure et d'arme portees par le joueur (3e personne de face, 1re personne), armure reelle masquee.
 */
final class DevSkinShowcase {
    private static int tick, wait;
    private static boolean loadingSeen;
    private static double x0, y0, z0;
    static final String[] MOUNTS = {"dragon_braise", "bicephale_givre", "griffon_crepuscule", "destrier_caparacon", "coureur_nuees"};

    private DevSkinShowcase() {
    }

    /**
     * Commande executee par le serveur integre (droits complets) : le monde solo neuf n'autorise pas les commandes.
     * Source sans entite (pas de limite de debit anti-triche), @s remplace par le pseudo ; asPlayer pour /monture poser.
     */
    private static void cmd(Minecraft mc, String c) { cmd(mc, c, false); }

    private static void cmd(Minecraft mc, String c, boolean asPlayer) {
        var server = mc.getSingleplayerServer();
        String name = mc.player.getGameProfile().name();
        if (server != null) server.execute(() -> {
            var p = server.getPlayerList().getPlayerByName(name);
            if (p == null) return;
            var src = server.createCommandSourceStack().withPosition(p.position()).withRotation(p.getRotationVector()).withLevel(p.level());
            server.getCommands().performPrefixedCommand(asPlayer ? src.withEntity(p) : src.withSuppressedOutput(), c.replace("@s", name));   // sans messages de chat sur les captures
        });
    }

    private static void equip(Cosmetic.Category cat, String id) {
        ClientNet.send(new Payloads.CosmeticAction(cat.ordinal(), id));
    }

    private static void hud(Minecraft mc, boolean visible) {
        if (mc.gui.hud.isHidden() == visible) mc.gui.hud.toggle();
    }

    /** Tic courant de la vitrine une fois le monde charge (personnage choisi, chargement et cinematique passes), ou -1 en attendant. */
    private static int step(Minecraft mc) {
        if (com.mmorpg.client.LoadingClient.active()) { loadingSeen = true; wait = 0; return -1; }
        if (tick == 0 && mc.gui.screen() instanceof com.mmorpg.client.screen.CharacterSelectScreen cs) {
            if (++wait == 40) try { var m = cs.getClass().getDeclaredMethod("play"); m.setAccessible(true); m.invoke(cs); } catch (Exception ex) { throw new RuntimeException(ex); }
            return -1;
        }
        if (tick == 0 && (mc.gui.screen() != null || com.mmorpg.client.cinematic.CinematicClient.active())) { if (com.mmorpg.client.cinematic.CinematicClient.active()) wait = 0; return -1; }
        if (!loadingSeen && ++wait < 1800) return -1;
        int t = ++tick;
        return mc.level == null || mc.player == null ? -1 : t;
    }

    /**
     * Vitrine -Pshowcase=panoplies_<classe> (tank, guerrier, mage, archer, pvp) : chaque panoplie de la classe portee par le joueur,
     * du niveau 1 au niveau 100, de face puis de dos (3e personne, sans interface).
     */
    static void panoplies(Minecraft mc, String cls) {
        int t = step(mc);
        if (t < 0) return;
        var sets = com.mmorpg.item.ItemDefs.SETS.values().stream()
                .filter(a -> cls.equals("pvp") ? a.id().startsWith("pvp_") : a.cls().name().equalsIgnoreCase(cls) && !a.id().startsWith("pvp_"))
                .sorted(java.util.Comparator.comparing((com.mmorpg.item.ItemDefs.ArmorSet a) -> a.cls().ordinal())
                        .thenComparingInt(com.mmorpg.item.ItemDefs.ArmorSet::level)).toList();
        if (t == 5) {
            mc.getWindow().setWindowed(1280, 720);
            x0 = Math.floor(mc.player.getX()) + .5; y0 = mc.player.getY(); z0 = Math.floor(mc.player.getZ()) + .5;
        }
        if (t == 20) { cmd(mc, "time set noon"); cmd(mc, "weather clear"); }
        if (t == 40) {
            hud(mc, false);
            cmd(mc, String.format(java.util.Locale.ROOT, "tp @s %.1f %.1f %.1f 0 0", x0, y0, z0 - 20));
            cmd(mc, "item replace entity @s hotbar.0 with minecraft:air");
            mc.player.getInventory().setSelectedSlot(0);
            mc.options.setCameraType(CameraType.THIRD_PERSON_FRONT);
            mc.options.fov().set(60);
        }
        for (int i = 0; i < sets.size(); i++) {
            int at = 50 + i * 70;
            String id = sets.get(i).id();
            if (t == at) {
                for (int j = 0; j < 4; j++)
                    cmd(mc, "item replace entity @s armor." + new String[]{"head", "chest", "legs", "feet"}[j] + " with mmorpg:" + id + "_" + com.mmorpg.item.ItemDefs.PIECES[j]);
                mc.options.setCameraType(CameraType.THIRD_PERSON_FRONT);
            }
            if (t == at + 30) DevShowcase.shot(mc, String.format("pano_%d_%s_face", i, id));
            if (t == at + 32) mc.options.setCameraType(CameraType.THIRD_PERSON_BACK);
            if (t == at + 60) DevShowcase.shot(mc, String.format("pano_%d_%s_dos", i, id));
        }
        if (t == 50 + sets.size() * 70 + 5) { mc.options.fov().set(70); DevShowcase.stop(mc); }
    }

    /**
     * Vitrine -Pshowcase=armes_<classe> (guerrier, mage, archer, tank, pvp, tous) : chaque arme tenue en main (3e personne de face, zoom),
     * puis en 1re personne, puis toutes les icones dans l'inventaire.
     */
    static void armes(Minecraft mc, String cls) {
        int t = step(mc);
        if (t < 0) return;
        var armes = com.mmorpg.item.ItemDefs.WEAPONS.stream()
                .filter(w -> cls.equals("tous") || (cls.equals("pvp") ? w.id().startsWith("pvp_") : w.cls().name().equalsIgnoreCase(cls) && !w.id().startsWith("pvp_")))
                .sorted(java.util.Comparator.comparing((com.mmorpg.item.ItemDefs.WeaponDef w) -> w.id().startsWith("pvp_"))
                        .thenComparing(w -> w.cls().ordinal())
                        .thenComparingInt(com.mmorpg.item.ItemDefs.WeaponDef::level)).toList();
        if (t == 5) {
            mc.getWindow().setWindowed(1280, 720);
            x0 = Math.floor(mc.player.getX()) + .5; y0 = mc.player.getY(); z0 = Math.floor(mc.player.getZ()) + .5;
        }
        if (t == 20) { cmd(mc, "time set noon"); cmd(mc, "weather clear"); }
        if (t == 40) {
            hud(mc, false);
            cmd(mc, String.format(java.util.Locale.ROOT, "tp @s %.1f %.1f %.1f 0 0", x0, y0, z0 - 20));
            for (String s : new String[]{"head", "chest", "legs", "feet"}) cmd(mc, "item replace entity @s armor." + s + " with minecraft:air");
            mc.player.getInventory().setSelectedSlot(0);
            mc.options.fov().set(45);
        }
        for (int i = 0; i < armes.size(); i++) {
            int at = 50 + i * 60;
            String id = armes.get(i).id();
            if (t == at) {
                cmd(mc, "item replace entity @s hotbar.0 with mmorpg:" + id);
                mc.options.setCameraType(CameraType.THIRD_PERSON_FRONT);
            }
            if (t == at + 25) DevShowcase.shot(mc, String.format("arme_%02d_%s_main", i, id));
            if (t == at + 27) { mc.options.setCameraType(CameraType.FIRST_PERSON); mc.options.fov().set(70); hud(mc, true); }
            if (t == at + 50) { DevShowcase.shot(mc, String.format("arme_%02d_%s_1p", i, id)); mc.options.fov().set(45); hud(mc, false); }
        }
        int fin = 50 + armes.size() * 60, pages = (armes.size() + 35) / 36;
        for (int pg = 0; pg < pages; pg++) {
            int at = fin + pg * 60;
            if (t == at) {
                mc.gui.setScreen(null);
                mc.options.fov().set(70);
                for (int k = 0; k < 36; k++) {
                    int i = pg * 36 + k;
                    cmd(mc, "item replace entity @s " + (k < 9 ? "hotbar." + k : "inventory." + (k - 9)) + " with "
                            + (i < armes.size() ? "mmorpg:" + armes.get(i).id() : "minecraft:air"));
                }
            }
            if (t == at + 20) { hud(mc, true); mc.gui.setScreen(new net.minecraft.client.gui.screens.inventory.InventoryScreen(mc.player)); }
            if (t == at + 40) DevShowcase.shot(mc, "armes_inventaire_" + pg);
        }
        if (t == fin + pages * 60 + 5) { mc.gui.setScreen(null); DevShowcase.stop(mc); }
    }

    /** Vitrine -Pshowcase=faux : apparence « Faux infernale » sur un baton puis une epee (face, dos, 1re personne, garde-robe). */
    static void faux(Minecraft mc) {
        int t = step(mc);
        if (t < 0) return;
        if (t == 5) {
            mc.getWindow().setWindowed(1280, 720);
            x0 = Math.floor(mc.player.getX()) + .5; y0 = mc.player.getY(); z0 = Math.floor(mc.player.getZ()) + .5;
        }
        if (t == 20) { cmd(mc, "time set noon"); cmd(mc, "weather clear"); cmd(mc, "mmorpg cosmetique " + mc.player.getGameProfile().name() + " tous"); }
        if (t == 40) {
            hud(mc, false);
            cmd(mc, String.format(java.util.Locale.ROOT, "tp @s %.1f %.1f %.1f 0 0", x0, y0, z0 - 20));
            cmd(mc, "item replace entity @s hotbar.0 with mmorpg:baton_apprenti");
            cmd(mc, "item replace entity @s hotbar.1 with mmorpg:epee_recrue");
            mc.player.getInventory().setSelectedSlot(0);
            mc.options.setCameraType(CameraType.THIRD_PERSON_FRONT);
            mc.options.fov().set(50);
        }
        if (t == 50) equip(Cosmetic.Category.ARMES, "faux_infernale");
        if (t == 80) DevShowcase.shot(mc, "faux_0_baton_face");
        if (t == 82) mc.options.setCameraType(CameraType.THIRD_PERSON_BACK);
        if (t == 110) DevShowcase.shot(mc, "faux_1_baton_dos");
        if (t == 112) { mc.options.setCameraType(CameraType.FIRST_PERSON); hud(mc, true); }
        if (t == 130) DevShowcase.shot(mc, "faux_2_1re");
        if (t == 132) { hud(mc, false); mc.options.setCameraType(CameraType.THIRD_PERSON_FRONT); mc.player.getInventory().setSelectedSlot(1); }
        if (t == 160) DevShowcase.shot(mc, "faux_3_epee_face");
        if (t == 162) { mc.options.fov().set(70); mc.gui.setScreen(new com.mmorpg.client.screen.CosmeticsScreen(Cosmetic.FAUX_INFERNALE)); }
        if (t == 185) DevShowcase.shot(mc, "faux_4_garde_robe");
        if (t == 190) { mc.gui.setScreen(null); DevShowcase.stop(mc); }
    }

    static final String[][] LOT3_ARMES = {
            {"lame_devoreuse", "0"}, {"hache_devoreuse", "0"}, {"lance_devoreuse", "0"}, {"faux_devoreuse", "1"}, {"baton_devoreur", "1"}, {"marteau_devoreur", "2"},
            {"lame_des_coeurs", "0"}, {"hache_des_coeurs", "0"}, {"lance_des_coeurs", "0"}, {"baton_des_coeurs", "1"}, {"marteau_des_coeurs", "2"}, {"lame_bifide", "0"}};
    static final String[] LOT3_DOS = {"ailes_voltaiques", "ailes_de_forge", "ailes_devoreuses", "ailes_des_coeurs", "carquois_des_coeurs"};
    static final String[] LOT3_COIFFES = {"capuche_devoreuse", "couronne_des_coeurs"};

    /**
     * Vitrine -Pshowcase=lot3 : les 12 apparences d'arme du lot 3 tenues en main (3e personne de face), les cosmetiques de dos (dos puis face),
     * les coiffes (face), puis le PNJ marchand ambulant (index d'apparence 19).
     */
    static void lot3(Minecraft mc) {
        int t = step(mc);
        if (t < 0) return;
        if (t > 40) { mc.player.setYBodyRot(mc.player.getYRot()); mc.player.yBodyRotO = mc.player.getYRot(); }   // immobile, le corps garde sinon jusqu'a 50 degres d'ecart avec la camera
        if (t == 5) {
            mc.getWindow().setWindowed(1280, 720);
            x0 = Math.floor(mc.player.getX()) + .5; y0 = mc.player.getY(); z0 = Math.floor(mc.player.getZ()) + .5;
        }
        if (t == 20) { cmd(mc, "time set noon"); cmd(mc, "weather clear"); cmd(mc, "mmorpg cosmetique " + mc.player.getGameProfile().name() + " tous"); }
        if (t == 40) {
            hud(mc, false);
            cmd(mc, String.format(java.util.Locale.ROOT, "tp @s %.1f %.1f %.1f 0 0", x0, y0, z0 - 20));
            cmd(mc, "item replace entity @s hotbar.0 with mmorpg:epee_recrue");
            cmd(mc, "item replace entity @s hotbar.1 with mmorpg:baton_apprenti");
            cmd(mc, "item replace entity @s hotbar.2 with mmorpg:marteau_titan");
            cmd(mc, "item replace entity @s hotbar.3 with minecraft:air");
            mc.options.setCameraType(CameraType.THIRD_PERSON_FRONT);
            mc.options.fov().set(50);
        }
        int a = 50;
        for (int i = 0; i < LOT3_ARMES.length; i++) {
            int at = a + i * 30;
            if (t == at) { mc.player.getInventory().setSelectedSlot(Integer.parseInt(LOT3_ARMES[i][1])); equip(Cosmetic.Category.ARMES, LOT3_ARMES[i][0]); }
            if (t == at + 25) DevShowcase.shot(mc, String.format("lot3_arme_%02d_%s", i, LOT3_ARMES[i][0]));
        }
        int d = a + LOT3_ARMES.length * 30;
        if (t == d) { equip(Cosmetic.Category.ARMES, ""); mc.player.getInventory().setSelectedSlot(3); mc.options.fov().set(60); }
        for (int i = 0; i < LOT3_DOS.length; i++) {
            int at = d + 5 + i * 60;
            if (t == at) { equip(Cosmetic.Category.DOS, LOT3_DOS[i]); mc.options.setCameraType(CameraType.THIRD_PERSON_BACK); }
            if (t == at + 28) DevShowcase.shot(mc, String.format("lot3_dos_%02d_%s_dos", i, LOT3_DOS[i]));
            if (t == at + 30) mc.options.setCameraType(CameraType.THIRD_PERSON_FRONT);
            if (t == at + 58) DevShowcase.shot(mc, String.format("lot3_dos_%02d_%s_face", i, LOT3_DOS[i]));
        }
        int c = d + 5 + LOT3_DOS.length * 60;
        if (t == c) { equip(Cosmetic.Category.DOS, ""); mc.options.fov().set(40); }
        for (int i = 0; i < LOT3_COIFFES.length; i++) {
            int at = c + 5 + i * 60;
            if (t == at) { equip(Cosmetic.Category.COIFFE, LOT3_COIFFES[i]); mc.options.setCameraType(CameraType.THIRD_PERSON_FRONT); }
            if (t == at + 28) DevShowcase.shot(mc, String.format("lot3_coiffe_%d_%s_face", i, LOT3_COIFFES[i]));
            if (t == at + 30) mc.options.setCameraType(CameraType.THIRD_PERSON_BACK);
            if (t == at + 58) DevShowcase.shot(mc, String.format("lot3_coiffe_%d_%s_dos", i, LOT3_COIFFES[i]));
        }
        int n = c + 5 + LOT3_COIFFES.length * 60;
        if (t == n) {
            equip(Cosmetic.Category.COIFFE, "");
            mc.options.setCameraType(CameraType.FIRST_PERSON);
            mc.options.fov().set(60);
            cmd(mc, String.format(java.util.Locale.ROOT, "summon mmorpg:pnj %.1f %.1f %.1f {NpcSkin:19,NoAI:1b,Rotation:[180f,0f]}", x0, y0, z0 - 16.5));
            cmd(mc, String.format(java.util.Locale.ROOT, "tp @s %.1f %.1f %.1f 0 8", x0, y0, z0 - 20));
        }
        if (t == n + 40) DevShowcase.shot(mc, "lot3_pnj_marchand_face");
        if (t == n + 42) cmd(mc, String.format(java.util.Locale.ROOT, "tp @s %.1f %.1f %.1f 131 8", x0 + 2.2, y0, z0 - 14.6));
        if (t == n + 80) DevShowcase.shot(mc, "lot3_pnj_marchand_profil");
        if (t == n + 85) { mc.options.fov().set(70); DevShowcase.stop(mc); }
    }

    static final String[] PARASOLS = {"deco_parasol_rouge", "deco_parasol_rose", "deco_parasol_cyan", "deco_parasol_jaune"};

    /** Vitrine -Pshowcase=parasols : les quatre parasols poses au sol (decors), vue d'ensemble, gros plan, puis le joueur debout sous la toile. */
    static void parasols(Minecraft mc) {
        int t = step(mc);
        if (t < 0) return;
        if (t > 40) { mc.player.setYBodyRot(mc.player.getYRot()); mc.player.yBodyRotO = mc.player.getYRot(); }
        if (t == 5) {
            mc.getWindow().setWindowed(1280, 720);
            x0 = Math.floor(mc.player.getX()) + .5; y0 = mc.player.getY() + 50; z0 = Math.floor(mc.player.getZ()) + .5;   // estrade dans le ciel : fond degage
        }
        if (t == 20) {
            cmd(mc, "time set noon"); cmd(mc, "weather clear");
            cmd(mc, String.format(java.util.Locale.ROOT, "fill %d %d %d %d %d %d minecraft:grass_block", (int) x0 - 14, (int) y0 - 1, (int) z0 - 22, (int) x0 + 14, (int) y0 - 1, (int) z0 + 2));
            cmd(mc, String.format(java.util.Locale.ROOT, "fill %d %d %d %d %d %d minecraft:air", (int) x0 - 14, (int) y0, (int) z0 - 22, (int) x0 + 14, (int) y0 + 6, (int) z0 + 2));
        }
        if (t == 25) cmd(mc, String.format(java.util.Locale.ROOT, "tp @s %.1f %.1f %.1f 180 0", x0, y0, z0));
        if (t == 40) {
            var server = mc.getSingleplayerServer();
            String name = mc.player.getGameProfile().name();
            server.execute(() -> {
                var p = server.getPlayerList().getPlayerByName(name);
                var sl = (net.minecraft.server.level.ServerLevel) p.level();
                var o = net.minecraft.core.BlockPos.containing(x0, y0, z0 - 12);
                for (int i = 0; i < PARASOLS.length; i++)
                    sl.setBlock(o.offset((i - 1) * 4 - 2, 0, 0), com.mmorpg.registry.DecorBlocks.state(PARASOLS[i])
                            .setValue(com.mmorpg.block.DecorModelBlock.FACING, net.minecraft.core.Direction.SOUTH), 3);
            });
        }
        if (t == 45) { hud(mc, false); mc.options.setCameraType(CameraType.FIRST_PERSON); mc.options.fov().set(70); cmd(mc, String.format(java.util.Locale.ROOT, "tp @s %.1f %.1f %.1f 180 2", x0, y0 + 1, z0)); }
        if (t == 90) DevShowcase.shot(mc, "parasols_ensemble");
        if (t == 92) cmd(mc, String.format(java.util.Locale.ROOT, "tp @s %.1f %.1f %.1f 150 -6", x0 - 3, y0 + .5, z0 - 7.5));
        if (t == 130) DevShowcase.shot(mc, "parasols_gros_plan");
        if (t == 132) { mc.options.setCameraType(CameraType.THIRD_PERSON_FRONT); cmd(mc, String.format(java.util.Locale.ROOT, "tp @s %.1f %.1f %.1f 0 0", x0 - 6 + .9, y0, z0 - 12 + 1.2)); }
        if (t == 170) DevShowcase.shot(mc, "parasols_sous_la_toile");
        if (t == 172) { mc.options.setCameraType(CameraType.FIRST_PERSON); cmd(mc, String.format(java.util.Locale.ROOT, "tp @s %.1f %.1f %.1f 0 -70", x0 - 6 + .9, y0, z0 - 12 + 1.2)); }
        if (t == 200) DevShowcase.shot(mc, "parasols_dessous");
        if (t == 205) DevShowcase.stop(mc);
    }

    /**
     * Vitrine -Pshowcase=skins_toutes : une apparence d'arme sur chaque famille d'arme (epee, baton, marteau, arc, y compris arc tendu
     * en 3e et 1re personne), puis une apparence d'armure sur des armures de classes differentes.
     */
    static void skinsToutes(Minecraft mc) {
        int t = step(mc);
        if (t < 0) return;
        if (t > 40) { mc.player.setYBodyRot(mc.player.getYRot()); mc.player.yBodyRotO = mc.player.getYRot(); }
        if (t == 5) {
            mc.getWindow().setWindowed(1280, 720);
            x0 = Math.floor(mc.player.getX()) + .5; y0 = mc.player.getY(); z0 = Math.floor(mc.player.getZ()) + .5;
        }
        if (t == 20) { cmd(mc, "time set noon"); cmd(mc, "weather clear"); cmd(mc, "mmorpg cosmetique " + mc.player.getGameProfile().name() + " tous"); }
        if (t == 30) cmd(mc, "mmorpg classe " + mc.player.getGameProfile().name() + " archer");   // l'arc ne se tend que pour sa classe
        if (t > 32 && mc.gui.screen() != null) mc.gui.setScreen(null);                                        // offre de quete du tutoriel
        String[] armes = {"epee_recrue", "baton_apprenti", "marteau_titan", "arc_chasseur"};
        if (t == 40) {
            hud(mc, false);
            cmd(mc, String.format(java.util.Locale.ROOT, "tp @s %.1f %.1f %.1f 0 0", x0, y0, z0 - 20));
            for (int i = 0; i < armes.length; i++) cmd(mc, "item replace entity @s hotbar." + i + " with mmorpg:" + armes[i]);
            cmd(mc, "item replace entity @s inventory.0 with minecraft:arrow 64");
            mc.options.setCameraType(CameraType.THIRD_PERSON_FRONT);
            mc.options.fov().set(45);
        }
        if (t == 50) equip(Cosmetic.Category.ARMES, "lame_devoreuse");
        for (int i = 0; i < armes.length; i++) {
            int at = 55 + i * 30;
            if (t == at) mc.player.getInventory().setSelectedSlot(i);
            if (t == at + 25) DevShowcase.shot(mc, String.format("toutes_%d_%s", i, armes[i]));
        }
        int b = 55 + armes.length * 30;                 // arc tendu (la vraie pile tire, seul le modele change)
        if (t == b) { mc.player.getInventory().setSelectedSlot(3); mc.options.keyUse.setDown(true); }
        if (t == b + 20) DevShowcase.shot(mc, "toutes_5_arc_tendu_3e");
        if (t == b + 22) { mc.options.setCameraType(CameraType.FIRST_PERSON); hud(mc, true); }   // sans HUD la main n'est pas dessinee
        if (t == b + 35) DevShowcase.shot(mc, "toutes_6_arc_tendu_1re");
        if (t == b + 36) equip(Cosmetic.Category.ARMES, "");
        if (t == b + 44) DevShowcase.shot(mc, "toutes_7_arc_tendu_1re_sans_apparence");
        if (t == b + 46) { mc.options.keyUse.setDown(false); hud(mc, false); mc.options.setCameraType(CameraType.THIRD_PERSON_FRONT); mc.player.getInventory().setSelectedSlot(5); equip(Cosmetic.Category.ARMES, ""); }
        // apparence d'armure sur des armures de classes differentes
        var sets = com.mmorpg.item.ItemDefs.SETS.values().stream().filter(a -> !a.id().startsWith("pvp_"))
                .collect(java.util.stream.Collectors.toMap(a -> a.cls(), a -> a.id(), (x, y) -> x, java.util.LinkedHashMap::new)).values().stream().toList();
        int a = b + 55;
        for (int i = 0; i < sets.size(); i++) {
            int at = a + 5 + i * 45;
            if (t == at) {
                equip(Cosmetic.Category.ARMURES, "");
                for (int j = 0; j < 4; j++)
                    cmd(mc, "item replace entity @s armor." + new String[]{"head", "chest", "legs", "feet"}[j] + " with mmorpg:" + sets.get(i) + "_" + com.mmorpg.item.ItemDefs.PIECES[j]);
            }
            if (t == at + 18) DevShowcase.shot(mc, String.format("toutes_armure_%d_%s_vraie", i, sets.get(i)));
            if (t == at + 20) equip(Cosmetic.Category.ARMURES, "armure_paladin_solaire");
            if (t == at + 40) DevShowcase.shot(mc, String.format("toutes_armure_%d_%s_apparence", i, sets.get(i)));
        }
        if (t == a + 5 + sets.size() * 45 + 5) { mc.options.fov().set(70); DevShowcase.stop(mc); }
    }

    static final String[] LOT4_MONTURES = {"cerf_sylvestre", "felin_vide", "scorpion_dunes", "araignee_cavernes", "lezard_lave", "raptor_sables",
            "hippogriffe", "griffon_crepuscule", "destrier_caparacon", "chevre_celeste", "coureur_nuees"};
    static final String[][] LOT4_COSMETIQUES = {{"masque_oni", "VISAGE"}, {"masque_docteur_peste", "VISAGE"}, {"lunettes_steampunk", "VISAGE"}, {"loup_lune_noire", "VISAGE"},
            {"cornes_infernales", "COIFFE"}, {"couronne_roi_dragon", "COIFFE"}, {"cape_vampire", "DOS"}, {"ailes_astrales", "DOS"}, {"ailes_aurore", "DOS"},
            {"hibou_epaule", "EPAULES"}, {"renard_spectral_epaule", "EPAULES"}};

    /**
     * Vitrine -Pshowcase=lot4 (26/12) : les onze montures retravaillees posees sur une estrade (vue d'ensemble, gros plans de trois quarts),
     * puis montees par le joueur (siege et cavalier), puis les cosmetiques refaits et nouveaux portes (face et dos).
     */
    static void lot4(Minecraft mc, boolean montesSeulement) {
        int t = step(mc);
        if (t < 0) return;
        if (t == 5) {
            mc.getWindow().setWindowed(1280, 720);
            x0 = Math.floor(mc.player.getX()) + .5; y0 = mc.player.getY(); z0 = Math.floor(mc.player.getZ()) + .5;
        }
        if (t == 20) { cmd(mc, "time set noon"); cmd(mc, "weather clear"); cmd(mc, "mmorpg cosmetique " + mc.player.getGameProfile().name() + " tous"); }
        double px = x0, py = y0 + 50, pz = z0;
        int n = LOT4_MONTURES.length;
        if (t == 30) cmd(mc, String.format(java.util.Locale.ROOT, "fill %d %d %d %d %d %d minecraft:grass_block", (int) px - 30, (int) py - 1, (int) pz - 14, (int) px + 30, (int) py - 1, (int) pz + 30));
        if (t == 32) cmd(mc, String.format(java.util.Locale.ROOT, "fill %d %d %d %d %d %d minecraft:air", (int) px - 30, (int) py, (int) pz - 14, (int) px + 30, (int) py + 12, (int) pz + 30));
        for (int i = 0; i < n && !montesSeulement; i++) {
            int at = 40 + i * 6;
            double mx = px + (i % 6 - 2.5) * 9, mz = pz + (i < 6 ? 6 : 20);
            if (t == at) cmd(mc, String.format(java.util.Locale.ROOT, "tp @s %.1f %.1f %.1f 150 0", mx, py, mz));
            if (t == at + 3) cmd(mc, "monture poser " + LOT4_MONTURES[i], true);
        }
        int a = 40 + n * 6 + 10;
        if (t == a && !montesSeulement) { cmd(mc, String.format(java.util.Locale.ROOT, "tp @s %.1f %.1f %.1f 0 12", px, py + 4, pz - 12)); hud(mc, false); mc.options.fov().set(70); }
        if (t == a + 30 && !montesSeulement) DevShowcase.shot(mc, "lot4_montures_ensemble");
        for (int i = 0; i < n && !montesSeulement; i++) {
            int at = a + 35 + i * 40;
            double mx = px + (i % 6 - 2.5) * 9, mz = pz + (i < 6 ? 6 : 20);
            if (t == at) { mc.options.fov().set(55); cmd(mc, String.format(java.util.Locale.ROOT, "tp @s %.1f %.1f %.1f 15 -8", mx + 2.6, py, mz - 9.7)); }
            if (t == at + 30) DevShowcase.shot(mc, String.format("lot4_monture_%02d_%s", i, LOT4_MONTURES[i]));
        }
        // montees par le joueur, a l'ecart de l'estrade (place libre), camera de face a la troisieme personne
        int r = montesSeulement ? 50 : a + 35 + n * 40 + 10;
        if (montesSeulement && t == 45) cmd(mc, String.format(java.util.Locale.ROOT, "tp @s %.1f %.1f %.1f 0 0", px, py, pz - 10)); if (montesSeulement && t == 45) hud(mc, false);
        for (int i = 0; i < n; i++) {
            int at = r + i * 60;
            String id = LOT4_MONTURES[i];
            if (t == at) {
                var server = mc.getSingleplayerServer();
                String name = mc.player.getGameProfile().name();
                if (server != null) server.execute(() -> {
                    var p = server.getPlayerList().getPlayerByName(name);
                    if (p == null) return;
                    com.mmorpg.server.MountManager.despawn(p);
                    p.teleportTo(px, py, pz - 10);
                    p.setYRot(200); p.setYHeadRot(200);
                    var d = com.mmorpg.server.RpgPlayers.get(p);
                    d.mounts.add(id); d.nextMountTick = 0;
                    if (!d.playerClass.isPlayable()) d.playerClass = com.mmorpg.rpg.PlayerClass.GUERRIER;
                    if (p.isPassenger()) p.stopRiding();
                    boolean ok = com.mmorpg.server.MountManager.summon(p, id);
                    com.mmorpg.MMORPG.LOGGER.info("[LOT4] monture {} montee : {}", id, ok && p.isPassenger());
                });
                mc.options.setCameraType(CameraType.THIRD_PERSON_FRONT);
                mc.options.fov().set(70);
            }
            if (t > at && t < at + 45 && mc.gui.screen() != null) mc.gui.setScreen(null);   // offre de quete du tutoriel
            if (t == at + 45) DevShowcase.shot(mc, String.format("lot4_monte_%02d_%s", i, id));
        }
        int c = r + n * 60 + 5;
        if (montesSeulement && t == c + 5) { DevShowcase.stop(mc); return; }
        if (montesSeulement) return;
        if (t == c) {
            var server = mc.getSingleplayerServer();
            String name = mc.player.getGameProfile().name();
            if (server != null) server.execute(() -> { var p = server.getPlayerList().getPlayerByName(name); if (p != null) com.mmorpg.server.MountManager.despawn(p); });
            cmd(mc, String.format(java.util.Locale.ROOT, "tp @s %.1f %.1f %.1f 0 0", x0, y0, z0 - 20));
            cmd(mc, "item replace entity @s hotbar.0 with minecraft:air");
            mc.player.getInventory().setSelectedSlot(0);
        }
        if (t > c) { mc.player.setYBodyRot(mc.player.getYRot()); mc.player.yBodyRotO = mc.player.getYRot(); }
        for (int i = 0; i < LOT4_COSMETIQUES.length; i++) {
            int at = c + 10 + i * 60;
            var cat = Cosmetic.Category.valueOf(LOT4_COSMETIQUES[i][1]);
            boolean tete = cat == Cosmetic.Category.VISAGE || cat == Cosmetic.Category.COIFFE;
            if (t == at) { equip(cat, LOT4_COSMETIQUES[i][0]); mc.options.setCameraType(CameraType.THIRD_PERSON_FRONT); mc.options.fov().set(tete ? 30 : 50); }
            if (t == at + 28) DevShowcase.shot(mc, String.format("lot4_cosm_%02d_%s_face", i, LOT4_COSMETIQUES[i][0]));
            if (t == at + 30) mc.options.setCameraType(CameraType.THIRD_PERSON_BACK);
            if (t == at + 58) { DevShowcase.shot(mc, String.format("lot4_cosm_%02d_%s_dos", i, LOT4_COSMETIQUES[i][0])); equip(cat, ""); }
        }
        if (t == c + 10 + LOT4_COSMETIQUES.length * 60 + 10) { mc.options.fov().set(70); DevShowcase.stop(mc); }
    }

    /** skinsOnly (-Pshowcase=skins) : saute les montures, seulement les apparences d'armure et d'arme. */
    static void phase(Minecraft mc, boolean skinsOnly) {
        int t = step(mc);
        if (t < 0) return;
        if (t == 5) {
            mc.getWindow().setWindowed(1280, 720);
            x0 = Math.floor(mc.player.getX()) + .5; y0 = mc.player.getY(); z0 = Math.floor(mc.player.getZ()) + .5;
        }
        if (t == 20) {
            cmd(mc, "time set noon");
            cmd(mc, "weather clear");
            cmd(mc, "mmorpg cosmetique " + mc.player.getGameProfile().name() + " tous");
        }
        // estrade d'herbe dans le ciel au-dessus du hub (tronçons deja charges, fond degage) ; montures en rang, 8 blocs d'ecart, tournees de trois quarts
        double px = x0, py = y0 + 50, pz = z0;
        if (!skinsOnly) {
        if (t == 45) cmd(mc, String.format(java.util.Locale.ROOT, "tp @s %.1f %.1f %.1f 0 0", px, py, pz));
        if (t == 30) cmd(mc, String.format(java.util.Locale.ROOT, "fill %d %d %d %d %d %d minecraft:grass_block", (int) px - 24, (int) py - 1, (int) pz - 10, (int) px + 24, (int) py - 1, (int) pz + 24));
        for (int i = 0; i < MOUNTS.length; i++) {
            int at = 55 + i * 6;
            if (t == at) cmd(mc, String.format(java.util.Locale.ROOT, "tp @s %.1f %.1f %.1f 150 0", px + (i - 2) * 8, py, pz + 12));
            if (t == at + 3) cmd(mc, "monture poser " + MOUNTS[i], true);
        }
        if (t == 90) { cmd(mc, String.format(java.util.Locale.ROOT, "tp @s %.1f %.1f %.1f 0 6", px, py + 1, pz - 6)); hud(mc, false); }
        if (t == 120) DevShowcase.shot(mc, "montures_lot_ensemble");
        for (int i = 0; i < MOUNTS.length; i++) {
            int at = 125 + i * 40;
            // a 10 blocs, a 45 degres de l'axe de la monture (tournee vers 150) : vue de trois quarts avant
            if (t == at) { mc.options.fov().set(50); cmd(mc, String.format(java.util.Locale.ROOT, "tp @s %.1f %.1f %.1f 15 -8", px + (i - 2) * 8 + 2.6, py, pz + 12 - 9.7)); }
            if (t == at + 30) DevShowcase.shot(mc, "monture_" + MOUNTS[i]);
        }
        }
        // apparences : armure reelle portee (doit etre masquee), apparence d'armure + d'arme
        int s = skinsOnly ? 50 : 340;
        if (skinsOnly && t == s - 2) hud(mc, false);
        if (t == s) {
            cmd(mc, String.format(java.util.Locale.ROOT, "tp @s %.1f %.1f %.1f 0 0", x0, y0, z0 - 20));
            for (String[] a : new String[][]{{"head", "casque"}, {"chest", "plastron"}, {"legs", "jambieres"}, {"feet", "bottes"}})
                cmd(mc, "item replace entity @s armor." + a[0] + " with mmorpg:acier_soldat_" + a[1]);
            cmd(mc, "item replace entity @s hotbar.0 with mmorpg:epee_recrue");
            cmd(mc, "item replace entity @s hotbar.1 with mmorpg:baton_apprenti");
            cmd(mc, "item replace entity @s hotbar.2 with mmorpg:masse_garde");
            mc.player.getInventory().setSelectedSlot(0);
            mc.options.setCameraType(CameraType.THIRD_PERSON_FRONT);
            mc.options.fov().set(50);                // gros plan sur le personnage
        }
        if (t == s + 30) DevShowcase.shot(mc, "skin_0_armure_reelle");
        if (t == s + 32) { equip(Cosmetic.Category.ARMURES, "armure_paladin_solaire"); equip(Cosmetic.Category.ARMES, "lame_braise"); }
        if (t == s + 60) DevShowcase.shot(mc, "skin_1_paladin_lame");
        if (t == s + 62) { mc.options.setCameraType(CameraType.FIRST_PERSON); hud(mc, true); }   // la main n'est dessinee qu'avec l'interface
        if (t == s + 80) DevShowcase.shot(mc, "skin_2_lame_1re");
        if (t == s + 82) { hud(mc, false); mc.options.setCameraType(CameraType.THIRD_PERSON_FRONT); equip(Cosmetic.Category.ARMURES, "armure_braise"); equip(Cosmetic.Category.ARMES, "marteau_solaire"); mc.player.getInventory().setSelectedSlot(2); }
        if (t == s + 110) DevShowcase.shot(mc, "skin_3_braise_marteau");
        if (t == s + 112) { equip(Cosmetic.Category.ARMURES, "armure_givre"); equip(Cosmetic.Category.ARMES, "baton_givre"); mc.player.getInventory().setSelectedSlot(1); }
        if (t == s + 140) DevShowcase.shot(mc, "skin_4_givre_baton");
        if (t == s + 142) mc.options.setCameraType(CameraType.THIRD_PERSON_BACK);
        if (t == s + 170) DevShowcase.shot(mc, "skin_5_givre_dos");
        if (t == s + 172) { mc.options.setCameraType(CameraType.FIRST_PERSON); hud(mc, true); }
        if (t == s + 190) DevShowcase.shot(mc, "skin_6_baton_1re");
        if (t == s + 192) { mc.options.fov().set(70); mc.gui.setScreen(new com.mmorpg.client.screen.CosmeticsScreen(Cosmetic.LAME_BRAISE)); }
        if (t == s + 215) DevShowcase.shot(mc, "skin_7_garde_robe_arme");
        if (t == s + 217) mc.gui.setScreen(new com.mmorpg.client.screen.CosmeticsScreen(Cosmetic.ARMURE_PALADIN_SOLAIRE));
        if (t == s + 240) DevShowcase.shot(mc, "skin_8_garde_robe_armure");
        // Paladin solaire de dos puis de face, sans interface
        if (t == s + 242) {
            mc.gui.setScreen(null); hud(mc, false); mc.options.fov().set(50);
            equip(Cosmetic.Category.ARMURES, "armure_paladin_solaire"); equip(Cosmetic.Category.ARMES, "lame_braise");
            mc.player.getInventory().setSelectedSlot(0);
            mc.options.setCameraType(CameraType.THIRD_PERSON_BACK);
        }
        if (t == s + 270) DevShowcase.shot(mc, "skin_9_paladin_dos");
        if (t == s + 272) mc.options.setCameraType(CameraType.THIRD_PERSON_FRONT);
        if (t == s + 295) DevShowcase.shot(mc, "skin_10_paladin_face");
        if (t == s + 300) { mc.options.fov().set(70); DevShowcase.stop(mc); }
    }
}
