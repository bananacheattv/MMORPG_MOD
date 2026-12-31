package com.mmorpg.config;

import java.util.Map;

/**
 * Configurations des mobs exclusifs des donjons (cinq par donjon) : jamais en open world (apparition naturelle coupee),
 * niveau impose par le donjon (MobSpawner.spawnForCommand), stats selon leur role, butin des anciens materiaux de monstres
 * (quetes de collecte).
 */
public final class DungeonMobConfigs {
    /** Roles : multiplicateurs de vie, d'attaque et de defense. */
    public enum Role {
        BRUTE(1.35, 1.1, 1.4), RAPIDE(0.8, 1.0, 0.8), DISTANCE(0.75, 0.9, 0.7), LANCEUR(0.85, 0.95, 0.8), SPECIAL(0.9, 1.0, 1.0);

        final double hp, atk, def;

        Role(double hp, double atk, double def) {
            this.hp = hp;
            this.atk = atk;
            this.def = def;
        }
    }

    private DungeonMobConfigs() {
    }

    private static MobConfig mob(Map<String, MobConfig> m, String key, String name, int level, Role role, double speed) {
        MobConfig c = new MobConfig();
        c.displayName = name;
        c.family = "donjon";
        c.minLevel = level;
        c.maxLevel = level + 5;
        c.baseHealth = 90 * role.hp;
        c.healthPerLevel = 18 * role.hp;
        c.baseAttack = 8 * role.atk;
        c.attackPerLevel = 2 * role.atk;
        c.defensePerLevel = 1.0 * role.def;
        c.speed = speed;
        c.xpMultiplier = 1.4;
        c.spawn.enabled = false;                                // exclusif aux donjons : jamais en open world
        c.dropsVersion = DefaultMobs.DROPS_VERSION;
        c.spawnVersion = DefaultMobs.SPAWN_VERSION;
        c.speedVersion = DefaultMobs.SPEED_VERSION;
        m.put(key, c);
        return c;
    }

    private static void drop(MobConfig c, String item, double chance, int min, int max) {
        c.drops.add(new MobConfig.Drop(item.contains(":") ? item : "mmorpg:" + item, chance, min, max));
    }

    /** Les trente monstres de famille (vagues, champions, renforts de boss) : sans fiche, ils n'ont ni vie ni defense RPG. */
    private static void families(Map<String, MobConfig> m) {
        famille(m, 5, "ferraille_gobeline", "oreille_gobelin",
                "gobelin_cogneur", "Gobelin Cogneur", Role.BRUTE, "gobelin_surineur", "Gobelin Surineur", Role.RAPIDE,
                "gobelin_archer", "Gobelin Archer", Role.DISTANCE, "gobelin_chaman", "Gobelin Chaman", Role.LANCEUR,
                "gobelin_artificier", "Gobelin Artificier", Role.DISTANCE);
        famille(m, 20, "mucus_acide", "glande_venin",
                "pallastre", "Pallastre", Role.BRUTE, "ailestre", "Ailestre", Role.RAPIDE, "bourdastre", "Bourdastre", Role.SPECIAL,
                "scolastre", "Scolastre", Role.LANCEUR, "veneflore", "Vénéflore", Role.DISTANCE);
        famille(m, 30, "os_maudit", "poussiere_ame",
                "chacalos", "Chacalos", Role.RAPIDE, "sablarcos", "Sablarcos", Role.DISTANCE, "scorpios", "Scorpios", Role.SPECIAL,
                "embaumos", "Embaumos", Role.BRUTE, "vautros", "Vautros", Role.RAPIDE);
        famille(m, 40, "noyau_flamme", "cendre_ardente",
                "djinnar", "Djinnar", Role.LANCEUR, "magmasaure", "Magmasaure", Role.BRUTE, "corbrase", "Corbrase", Role.RAPIDE,
                "serpyre", "Serpyre", Role.SPECIAL, "molossard", "Molossard", Role.RAPIDE);
        famille(m, 65, "eclat_givre", "noyau_glace",
                "cervigel", "Cervigel", Role.RAPIDE, "yetigel", "Yétigel", Role.BRUTE, "oursigel", "Oursigel", Role.BRUTE,
                "hermigel", "Hermigel", Role.SPECIAL, "harfangel", "Harfangel", Role.DISTANCE);
        famille(m, 70, "essence_neant", "plaque_neant",
                "dracith", "Dracith", Role.SPECIAL, "necrith", "Necrith", Role.LANCEUR, "golith", "Golith", Role.BRUTE,
                "javelith", "Javelith", Role.DISTANCE, "fendith", "Fendith", Role.RAPIDE);
    }

    /** {@code list} : triplets cle, nom, role. */
    private static void famille(Map<String, MobConfig> m, int level, String common, String rare, Object... list) {
        for (int i = 0; i < list.length; i += 3) {
            Role role = (Role) list[i + 2];
            MobConfig c = mob(m, (String) list[i], (String) list[i + 1], level, role, role == Role.RAPIDE ? 0.3 : role == Role.BRUTE ? 0.22 : 0.25);
            drop(c, common, 0.5, 1, 2);
            drop(c, rare, 0.15, 1, 1);
            drop(c, "piece_or", 0.8, 2, 8);
        }
    }

    public static void add(Map<String, MobConfig> m) {
        families(m);
        // ---- Mine d'Amethyste (niveau 5)
        MobConfig pic = mob(m, "picassier", "Picassier", 5, Role.BRUTE, 0.22);
        drop(pic, "gemme_brute", 0.5, 1, 2);
        drop(pic, "cristal_arcanique", 0.12, 1, 1);
        drop(pic, "piece_or", 0.8, 2, 6);

        MobConfig cri = mob(m, "cristalope", "Cristalope", 5, Role.RAPIDE, 0.3);
        drop(cri, "gemme_brute", 0.45, 1, 2);
        drop(cri, "cristal_arcanique", 0.1, 1, 1);
        drop(cri, "piece_or", 0.8, 1, 5);

        MobConfig dru = mob(m, "drusier", "Drusier", 5, Role.DISTANCE, 0.28);
        drop(dru, "gemme_brute", 0.4, 1, 2);
        drop(dru, "cristal_arcanique", 0.15, 1, 1);
        drop(dru, "piece_or", 0.8, 1, 5);

        MobConfig lan = mob(m, "lanterneux", "Lanterneux", 5, Role.SPECIAL, 0.25);
        drop(lan, "cristal_arcanique", 0.2, 1, 1);
        drop(lan, "piece_or", 0.8, 1, 5);

        MobConfig chv = mob(m, "chauvelame", "Chauvelame", 5, Role.RAPIDE, 0.35);
        drop(chv, "gemme_brute", 0.3, 1, 1);
        drop(chv, "cristal_arcanique", 0.15, 1, 1);
        drop(chv, "piece_or", 0.8, 1, 4);

        // ---- Crypte Gobeline (niveau 10)
        MobConfig mou = mob(m, "mousserain", "Mousserain", 10, Role.BRUTE, 0.2);
        drop(mou, "fragment_ossuaire", 0.45, 1, 2);
        drop(mou, "pierre_amelioration", 0.08, 1, 1);
        drop(mou, "piece_or", 0.85, 2, 7);

        MobConfig rat = mob(m, "ratelier", "Ratelier", 10, Role.RAPIDE, 0.32);
        drop(rat, "os_maudit", 0.35, 1, 2);
        drop(rat, "piece_or", 0.8, 1, 5);

        MobConfig cha = mob(m, "chandeleur", "Chandeleur", 10, Role.LANCEUR, 0.25);
        drop(cha, "os_maudit", 0.3, 1, 2);
        drop(cha, "piece_or", 0.85, 2, 6);

        MobConfig mal = mob(m, "malletier", "Malletier", 10, Role.SPECIAL, 0.2);
        drop(mal, "piece_or", 1.0, 4, 12);
        drop(mal, "pierre_amelioration", 0.1, 1, 1);

        MobConfig fos = mob(m, "fossoyeur", "Fossoyeur", 10, Role.BRUTE, 0.2);
        drop(fos, "os_maudit", 0.4, 1, 2);
        drop(fos, "fragment_ossuaire", 0.3, 1, 1);
        drop(fos, "piece_or", 0.85, 2, 6);

        // Galion des Brumes (niveau 15)
        MobConfig noy = mob(m, "noyeur", "Noyeur", 15, Role.BRUTE, 0.25);
        drop(noy, "algues_enchevetrees", 0.4, 1, 2);
        drop(noy, "piece_or", 0.85, 2, 7);
        drop(noy, "pierre_amelioration", 0.06, 1, 1);

        MobConfig cra = mob(m, "crabesque", "Crabesque", 15, Role.SPECIAL, 0.2);
        drop(cra, "piece_or", 0.9, 2, 8);
        drop(cra, "corail_ancien", 0.12, 1, 1);

        MobConfig mor = mob(m, "mortier", "Mortier", 15, Role.LANCEUR, 0.2);
        drop(mor, "piece_or", 0.85, 2, 7);
        drop(mor, "pierre_amelioration", 0.07, 1, 1);

        MobConfig goe = mob(m, "goelande", "Goélande", 15, Role.RAPIDE, 0.25);
        drop(goe, "piece_or", 0.85, 2, 6);
        drop(goe, "algues_enchevetrees", 0.25, 1, 1);

        MobConfig bru = mob(m, "brumelin", "Brumelin", 15, Role.SPECIAL, 0.2);
        drop(bru, "piece_or", 0.85, 2, 7);
        drop(bru, "pierre_amelioration", 0.07, 1, 1);

        // ---- Grotte Mycelienne (niveau 20)
        MobConfig spg = mob(m, "sporgeon", "Sporgeon", 20, Role.BRUTE, 0.24);
        drop(spg, "mucus_acide", 0.35, 1, 2);
        drop(spg, "piece_or", 0.85, 3, 8);
        drop(spg, "pierre_amelioration", 0.08, 1, 1);

        MobConfig tru = mob(m, "truffard", "Truffard", 20, Role.RAPIDE, 0.3);
        drop(tru, "cuir_renforce", 0.3, 1, 1);
        drop(tru, "piece_or", 0.85, 2, 7);
        drop(tru, "pierre_amelioration", 0.06, 1, 1);

        MobConfig spl = mob(m, "sporelin", "Sporelin", 20, Role.SPECIAL, 0.25);
        drop(spl, "mucus_acide", 0.3, 1, 2);
        drop(spl, "piece_or", 0.8, 2, 6);
        drop(spl, "pierre_amelioration", 0.06, 1, 1);

        MobConfig fil = mob(m, "filandre", "Filandre", 20, Role.RAPIDE, 0.31);
        drop(fil, "venin_marais", 0.35, 1, 2);
        drop(fil, "piece_or", 0.85, 2, 7);
        drop(fil, "pierre_amelioration", 0.07, 1, 1);

        MobConfig mll = mob(m, "morillon", "Morillon", 20, Role.LANCEUR, 0.27);
        drop(mll, "mucus_acide", 0.35, 1, 2);
        drop(mll, "piece_or", 0.9, 3, 8);
        drop(mll, "pierre_amelioration", 0.08, 1, 1);

        // ---- Jardins Suspendus (niveau 25)
        MobConfig top = mob(m, "topiaire", "Topiaire", 25, Role.BRUTE, 0.24);
        drop(top, "ecorce_ancienne", 0.35, 1, 2);
        drop(top, "piece_or", 0.9, 3, 9);
        drop(top, "pierre_amelioration", 0.09, 1, 1);

        MobConfig rcl = mob(m, "ronceline", "Ronceline", 25, Role.RAPIDE, 0.31);
        drop(rcl, "defense_ronce", 0.35, 1, 2);
        drop(rcl, "piece_or", 0.85, 3, 8);
        drop(rcl, "pierre_amelioration", 0.08, 1, 1);

        MobConfig lbl = mob(m, "libellame", "Libellame", 25, Role.RAPIDE, 0.25);
        drop(lbl, "piece_or", 0.85, 3, 8);
        drop(lbl, "pierre_amelioration", 0.08, 1, 1);

        MobConfig mtf = mob(m, "mantaflore", "Mantaflore", 25, Role.BRUTE, 0.2);
        drop(mtf, "piece_or", 0.9, 3, 9);
        drop(mtf, "pierre_amelioration", 0.09, 1, 1);
        MobConfig fnt = mob(m, "fontainier", "Fontainier", 25, Role.BRUTE, 0.15);
        drop(fnt, "piece_or", 0.95, 4, 11);
        drop(fnt, "pierre_amelioration", 0.12, 1, 1);

        // ---- Tombeau des Sables (niveau 30)
        MobConfig scb = mob(m, "scarabor", "Scarabor", 30, Role.BRUTE, 0.3);
        drop(scb, "scarabee_or", 0.3, 1, 1);
        drop(scb, "piece_or", 0.9, 3, 9);
        drop(scb, "pierre_amelioration", 0.09, 1, 1);
        MobConfig sph = mob(m, "sphinxet", "Sphinxet", 30, Role.RAPIDE, 0.32);
        drop(sph, "or_ouvrage", 0.25, 1, 1);
        drop(sph, "piece_or", 0.9, 3, 8);
        drop(sph, "pierre_amelioration", 0.08, 1, 1);
        MobConfig ush = mob(m, "ushabti", "Ushabti", 30, Role.BRUTE, 0.25);
        drop(ush, "bandelette_ancienne", 0.3, 1, 2);
        drop(ush, "piece_or", 0.9, 3, 8);
        drop(ush, "pierre_amelioration", 0.09, 1, 1);
        MobConfig ura = mob(m, "uraeus", "Uraeus", 30, Role.DISTANCE, 0.28);
        drop(ura, "or_ouvrage", 0.25, 1, 1);
        drop(ura, "piece_or", 0.9, 3, 8);
        drop(ura, "pierre_amelioration", 0.08, 1, 1);
        MobConfig hrk = mob(m, "horakhet", "Horakhet", 30, Role.RAPIDE, 0.25);
        drop(hrk, "or_ouvrage", 0.25, 1, 1);
        drop(hrk, "piece_or", 0.9, 3, 8);
        drop(hrk, "pierre_amelioration", 0.08, 1, 1);

        // ---- Catacombes (niveau 35)
        MobConfig cht = mob(m, "chantre", "Chantre", 35, Role.LANCEUR, 0.28);
        drop(cht, "poussiere_ame", 0.35, 1, 2);
        drop(cht, "piece_or", 0.9, 3, 9);
        drop(cht, "pierre_amelioration", 0.09, 1, 1);
        MobConfig grg = mob(m, "gargouillard", "Gargouillard", 35, Role.BRUTE, 0.3);
        drop(grg, "os_maudit", 0.25, 1, 2);
        drop(grg, "piece_or", 0.9, 3, 9);
        drop(grg, "pierre_amelioration", 0.1, 1, 1);
        MobConfig flg = mob(m, "flagellant", "Flagellant", 35, Role.BRUTE, 0.3);
        drop(flg, "os_maudit", 0.25, 1, 2);
        drop(flg, "piece_or", 0.9, 3, 9);
        drop(flg, "pierre_amelioration", 0.1, 1, 1);
        MobConfig osc = mob(m, "ossecolosse", "Ossecolosse", 35, Role.BRUTE, 0.25);
        drop(osc, "os_maudit", 0.4, 1, 3);
        drop(osc, "poussiere_ame", 0.2, 1, 1);
        drop(osc, "piece_or", 0.9, 4, 10);
        drop(osc, "pierre_amelioration", 0.12, 1, 1);
        MobConfig ecs = mob(m, "encensier", "Encensier", 35, Role.LANCEUR, 0.25);
        drop(ecs, "poussiere_ame", 0.4, 1, 2);
        drop(ecs, "piece_or", 0.9, 4, 10);
        drop(ecs, "pierre_amelioration", 0.11, 1, 1);

        // ---- Forge des Profondeurs (niveau 40)
        MobConfig enc = mob(m, "enclumier", "Enclumier", 40, Role.BRUTE, 0.23);
        drop(enc, "piece_or", 0.9, 4, 11);
        drop(enc, "pierre_amelioration", 0.12, 1, 1);
        MobConfig sou = mob(m, "soufflet", "Soufflet", 40, Role.LANCEUR, 0.29);
        drop(sou, "piece_or", 0.9, 4, 11);
        drop(sou, "pierre_amelioration", 0.11, 1, 1);
        MobConfig riv = mob(m, "rivetier", "Rivetier", 40, Role.DISTANCE, 0.27);
        drop(riv, "piece_or", 0.9, 4, 11);
        drop(riv, "pierre_amelioration", 0.11, 1, 1);
        MobConfig fon = mob(m, "fondeur", "Fondeur", 40, Role.BRUTE, 0.22);
        drop(fon, "piece_or", 0.9, 4, 11);
        drop(fon, "pierre_amelioration", 0.12, 1, 1);
        MobConfig rgd = mob(m, "runegarde", "Runegarde", 40, Role.LANCEUR, 0.25);
        drop(rgd, "piece_or", 0.9, 5, 12);
        drop(rgd, "pierre_amelioration", 0.13, 1, 1);

        // ---- Manoir des Soupirs (niveau 45)
        MobConfig vsr = mob(m, "valseur", "Valseurs", 45, Role.RAPIDE, 0.31);
        drop(vsr, "poussiere_ame", 0.3, 1, 2);
        drop(vsr, "piece_or", 0.9, 5, 12);
        drop(vsr, "pierre_amelioration", 0.11, 1, 1);
        MobConfig lst = mob(m, "lustrelle", "Lustrelle", 45, Role.DISTANCE, 0.28);
        drop(lst, "poussiere_ame", 0.3, 1, 2);
        drop(lst, "piece_or", 0.9, 5, 12);
        drop(lst, "pierre_amelioration", 0.11, 1, 1);
        MobConfig mjd = mob(m, "majordome", "Majordome", 45, Role.LANCEUR, 0.27);
        drop(mjd, "poussiere_ame", 0.3, 1, 2);
        drop(mjd, "piece_or", 0.9, 5, 12);
        drop(mjd, "pierre_amelioration", 0.11, 1, 1);
        MobConfig cdv = mob(m, "cadrevif", "Cadrevif", 45, Role.LANCEUR, 0.23);
        drop(cdv, "poussiere_ame", 0.3, 1, 2);
        drop(cdv, "piece_or", 0.9, 5, 13);
        drop(cdv, "pierre_amelioration", 0.12, 1, 1);
        MobConfig hmv = mob(m, "heaumevide", "Heaumevide", 45, Role.BRUTE, 0.24);
        drop(hmv, "poussiere_ame", 0.3, 1, 2);
        drop(hmv, "piece_or", 0.9, 5, 13);
        drop(hmv, "pierre_amelioration", 0.13, 1, 1);

        // ---- Temple de Jade (niveau 50)
        MobConfig lnj = mob(m, "lionjade", "Lionjade", 50, Role.BRUTE, 0.24);
        drop(lnj, "piece_or", 0.9, 6, 14);
        drop(lnj, "pierre_amelioration", 0.13, 1, 1);
        MobConfig vlp = mob(m, "vulpenne", "Vulpenne", 50, Role.RAPIDE, 0.34);
        drop(vlp, "piece_or", 0.9, 6, 14);
        drop(vlp, "pierre_amelioration", 0.11, 1, 1);
        MobConfig crp = mob(m, "carpelong", "Carpelong", 50, Role.DISTANCE, 0.28);
        drop(crp, "piece_or", 0.9, 6, 14);
        drop(crp, "pierre_amelioration", 0.11, 1, 1);
        MobConfig jdm = mob(m, "jademoine", "Jademoine", 50, Role.LANCEUR, 0.26);
        drop(jdm, "piece_or", 0.9, 6, 14);
        drop(jdm, "pierre_amelioration", 0.12, 1, 1);
        MobConfig lmp = mob(m, "lampion", "Lampion", 50, Role.DISTANCE, 0.27);
        drop(lmp, "piece_or", 0.9, 6, 14);
        drop(lmp, "pierre_amelioration", 0.11, 1, 1);

        // ---- Laboratoire Corrompu (niveau 55)
        MobConfig hmc = mob(m, "homoncule", "Homoncule", 55, Role.RAPIDE, 0.36);
        drop(hmc, "piece_or", 0.9, 7, 15);
        drop(hmc, "pierre_amelioration", 0.11, 1, 1);
        MobConfig cvd = mob(m, "cuvard", "Cuvard", 55, Role.BRUTE, 0.22);
        drop(cvd, "piece_or", 0.9, 7, 15);
        drop(cvd, "pierre_amelioration", 0.13, 1, 1);
        MobConfig alb = mob(m, "alambique", "Alambique", 55, Role.LANCEUR, 0.25);
        drop(alb, "piece_or", 0.9, 7, 15);
        drop(alb, "pierre_amelioration", 0.12, 1, 1);
        MobConfig chm = mob(m, "chimerat", "Chimérat", 55, Role.RAPIDE, 0.33);
        drop(chm, "piece_or", 0.9, 7, 15);
        drop(chm, "pierre_amelioration", 0.11, 1, 1);
        MobConfig glt = mob(m, "gelatide", "Gélatide", 55, Role.DISTANCE, 0.23);
        drop(glt, "piece_or", 0.9, 7, 15);
        drop(glt, "pierre_amelioration", 0.11, 1, 1);
        // ---- Forteresse Infernale (niveau 60)
        MobConfig dbt = mob(m, "diablotin", "Diablotin", 60, Role.RAPIDE, 0.36);
        drop(dbt, "piece_or", 0.9, 8, 17);
        drop(dbt, "pierre_amelioration", 0.12, 1, 1);
        MobConfig gel = mob(m, "geolier", "Geôlier", 60, Role.BRUTE, 0.23);
        drop(gel, "piece_or", 0.9, 8, 17);
        drop(gel, "pierre_amelioration", 0.12, 1, 1);
        MobConfig bls = mob(m, "balistar", "Balistar", 60, Role.LANCEUR, 0.22);
        drop(bls, "piece_or", 0.9, 8, 17);
        drop(bls, "pierre_amelioration", 0.12, 1, 1);
        MobConfig cdr = mob(m, "cendrier", "Cendrier", 60, Role.DISTANCE, 0.25);
        drop(cdr, "piece_or", 0.9, 8, 17);
        drop(cdr, "pierre_amelioration", 0.12, 1, 1);
        MobConfig tbr = mob(m, "taurebrase", "Taurebrase", 60, Role.BRUTE, 0.27);
        drop(tbr, "piece_or", 0.9, 8, 17);
        drop(tbr, "pierre_amelioration", 0.12, 1, 1);
        // ---- Temple Englouti (niveau 65)
        MobConfig mrn = mob(m, "murenoir", "Murénoir", 65, Role.RAPIDE, 0.34);
        drop(mrn, "piece_or", 0.9, 9, 18);
        drop(mrn, "pierre_amelioration", 0.12, 1, 1);
        MobConfig trd = mob(m, "tritonide", "Tritonide", 65, Role.LANCEUR, 0.27);
        drop(trd, "piece_or", 0.9, 9, 18);
        drop(trd, "pierre_amelioration", 0.12, 1, 1);
        MobConfig mds = mob(m, "medusel", "Médusel", 65, Role.DISTANCE, 0.25);
        drop(mds, "piece_or", 0.9, 9, 18);
        drop(mds, "pierre_amelioration", 0.12, 1, 1);
        MobConfig ntl = mob(m, "nautilame", "Nautilame", 65, Role.BRUTE, 0.25);
        drop(ntl, "piece_or", 0.9, 9, 18);
        drop(ntl, "pierre_amelioration", 0.12, 1, 1);
        MobConfig aby = mob(m, "abyssin", "Abyssin", 65, Role.BRUTE, 0.22);
        drop(aby, "piece_or", 0.9, 9, 18);
        drop(aby, "pierre_amelioration", 0.12, 1, 1);
        // ---- Bibliotheque Arcanique (niveau 70)
        MobConfig bm0 = mob(m, "grimoirin", "Grimoirin", 70, Role.DISTANCE, 0.26);
        drop(bm0, "piece_or", 0.9, 10, 20);
        drop(bm0, "pierre_amelioration", 0.12, 1, 1);
        MobConfig bm1 = mob(m, "encrelin", "Encrelin", 70, Role.LANCEUR, 0.26);
        drop(bm1, "piece_or", 0.9, 10, 20);
        drop(bm1, "pierre_amelioration", 0.12, 1, 1);
        MobConfig bm2 = mob(m, "relieur", "Relieur", 70, Role.BRUTE, 0.22);
        drop(bm2, "piece_or", 0.9, 10, 20);
        drop(bm2, "pierre_amelioration", 0.12, 1, 1);
        MobConfig bm3 = mob(m, "plumacier", "Plumacier", 70, Role.RAPIDE, 0.34);
        drop(bm3, "piece_or", 0.9, 10, 20);
        drop(bm3, "pierre_amelioration", 0.12, 1, 1);
        MobConfig bm4 = mob(m, "astrolabe", "Astrolabe", 70, Role.DISTANCE, 0.23);
        drop(bm4, "piece_or", 0.9, 10, 20);
        drop(bm4, "pierre_amelioration", 0.12, 1, 1);
        // ---- Temple des Tempetes (niveau 90)
        MobConfig tt0 = mob(m, "foudrelin", "Foudrelin", 90, Role.RAPIDE, 0.34);
        drop(tt0, "piece_or", 0.9, 14, 28);
        drop(tt0, "pierre_amelioration", 0.12, 1, 1);
        MobConfig tt1 = mob(m, "cumulon", "Cumulon", 90, Role.LANCEUR, 0.25);
        drop(tt1, "piece_or", 0.9, 14, 28);
        drop(tt1, "pierre_amelioration", 0.12, 1, 1);
        MobConfig tt2 = mob(m, "tonnerrolithe", "Tonnerrolithe", 90, Role.BRUTE, 0.21);
        drop(tt2, "piece_or", 0.9, 14, 28);
        drop(tt2, "pierre_amelioration", 0.12, 1, 1);
        MobConfig tt3 = mob(m, "griffoudre", "Griffoudre", 90, Role.RAPIDE, 0.27);
        drop(tt3, "piece_or", 0.9, 14, 28);
        drop(tt3, "pierre_amelioration", 0.12, 1, 1);
        MobConfig tt4 = mob(m, "tempestaire", "Tempestaire", 90, Role.LANCEUR, 0.23);
        drop(tt4, "piece_or", 0.9, 14, 28);
        drop(tt4, "pierre_amelioration", 0.12, 1, 1);
        // ---- Citadelle du Neant (niveau 100)
        MobConfig cn0 = mob(m, "purpurgarde", "Purpurgarde", 100, Role.BRUTE, 0.23);
        drop(cn0, "piece_or", 0.9, 16, 32);
        drop(cn0, "pierre_amelioration", 0.12, 1, 1);
        MobConfig cn1 = mob(m, "chorusier", "Chorusier", 100, Role.LANCEUR, 0.25);
        drop(cn1, "piece_or", 0.9, 16, 32);
        drop(cn1, "pierre_amelioration", 0.12, 1, 1);
        MobConfig cn2 = mob(m, "abymite", "Abymite", 100, Role.DISTANCE, 0.3);
        drop(cn2, "piece_or", 0.9, 16, 32);
        drop(cn2, "pierre_amelioration", 0.12, 1, 1);
        MobConfig cn3 = mob(m, "oracline", "Oracline", 100, Role.LANCEUR, 0.23);
        drop(cn3, "piece_or", 0.9, 16, 32);
        drop(cn3, "pierre_amelioration", 0.12, 1, 1);
        MobConfig cn4 = mob(m, "vidaraigne", "Vidaraigne", 100, Role.RAPIDE, 0.32);
        drop(cn4, "piece_or", 0.9, 16, 32);
        drop(cn4, "pierre_amelioration", 0.12, 1, 1);
        // ---- Cite du Silence (niveau 95)
        MobConfig cs0 = mob(m, "ecouteur", "Écouteur", 95, Role.BRUTE, 0.23);
        drop(cs0, "piece_or", 0.9, 15, 30);
        drop(cs0, "pierre_amelioration", 0.12, 1, 1);
        MobConfig cs1 = mob(m, "chuchoteur", "Chuchoteur", 95, Role.DISTANCE, 0.26);
        drop(cs1, "piece_or", 0.9, 15, 30);
        drop(cs1, "pierre_amelioration", 0.12, 1, 1);
        MobConfig cs2 = mob(m, "ameporteur", "Âmeporteur", 95, Role.LANCEUR, 0.23);
        drop(cs2, "piece_or", 0.9, 15, 30);
        drop(cs2, "pierre_amelioration", 0.12, 1, 1);
        MobConfig cs3 = mob(m, "tisselaine", "Tisselaine", 95, Role.RAPIDE, 0.31);
        drop(cs3, "piece_or", 0.9, 15, 30);
        drop(cs3, "pierre_amelioration", 0.12, 1, 1);
        MobConfig cs4 = mob(m, "taciturne", "Taciturne", 95, Role.BRUTE, 0.25);
        drop(cs4, "piece_or", 0.9, 15, 30);
        drop(cs4, "pierre_amelioration", 0.12, 1, 1);
        // ---- Tour de l'Horloge (niveau 85)
        MobConfig th0 = mob(m, "rouagier", "Rouagier", 85, Role.BRUTE, 0.25);
        drop(th0, "piece_or", 0.9, 13, 26);
        drop(th0, "pierre_amelioration", 0.12, 1, 1);
        MobConfig th1 = mob(m, "pendulier", "Pendulier", 85, Role.BRUTE, 0.23);
        drop(th1, "piece_or", 0.9, 13, 26);
        drop(th1, "pierre_amelioration", 0.12, 1, 1);
        MobConfig th2 = mob(m, "coucoulame", "Coucoulame", 85, Role.RAPIDE, 0.25);
        drop(th2, "piece_or", 0.9, 13, 26);
        drop(th2, "pierre_amelioration", 0.12, 1, 1);
        MobConfig th3 = mob(m, "remontoir", "Remontoir", 85, Role.DISTANCE, 0.24);
        drop(th3, "piece_or", 0.9, 13, 26);
        drop(th3, "pierre_amelioration", 0.12, 1, 1);
        MobConfig th4 = mob(m, "chronophage", "Chronophage", 85, Role.LANCEUR, 0.23);
        drop(th4, "piece_or", 0.9, 13, 26);
        drop(th4, "pierre_amelioration", 0.12, 1, 1);
        // ---- Sanctuaire Glace (niveau 80)
        MobConfig sg0 = mob(m, "givrelame", "Givrelame", 80, Role.BRUTE, 0.25);
        drop(sg0, "piece_or", 0.9, 12, 24);
        drop(sg0, "pierre_amelioration", 0.12, 1, 1);
        MobConfig sg1 = mob(m, "aurorine", "Aurorine", 80, Role.DISTANCE, 0.25);
        drop(sg1, "piece_or", 0.9, 12, 24);
        drop(sg1, "pierre_amelioration", 0.12, 1, 1);
        MobConfig sg2 = mob(m, "vitrailline", "Vitrailline", 80, Role.LANCEUR, 0.24);
        drop(sg2, "piece_or", 0.9, 12, 24);
        drop(sg2, "pierre_amelioration", 0.12, 1, 1);
        MobConfig sg3 = mob(m, "cryolithe", "Cryolithe", 80, Role.RAPIDE, 0.32);
        drop(sg3, "piece_or", 0.9, 12, 24);
        drop(sg3, "pierre_amelioration", 0.12, 1, 1);
        MobConfig sg4 = mob(m, "glasonneur", "Glasonneur", 80, Role.BRUTE, 0.21);
        drop(sg4, "piece_or", 0.9, 12, 24);
        drop(sg4, "pierre_amelioration", 0.12, 1, 1);
        // ---- Colisee des Champions (niveau 75)
        MobConfig cm0 = mob(m, "retiaire", "Rétiaire", 75, Role.LANCEUR, 0.29);
        drop(cm0, "piece_or", 0.9, 11, 22);
        drop(cm0, "pierre_amelioration", 0.12, 1, 1);
        MobConfig cm1 = mob(m, "myrmillon", "Myrmillon", 75, Role.BRUTE, 0.22);
        drop(cm1, "piece_or", 0.9, 11, 22);
        drop(cm1, "pierre_amelioration", 0.12, 1, 1);
        MobConfig cm2 = mob(m, "fauvarene", "Fauvarène", 75, Role.RAPIDE, 0.33);
        drop(cm2, "piece_or", 0.9, 11, 22);
        drop(cm2, "pierre_amelioration", 0.12, 1, 1);
        MobConfig cm3 = mob(m, "sagittaure", "Sagittaure", 75, Role.DISTANCE, 0.3);
        drop(cm3, "piece_or", 0.9, 11, 22);
        drop(cm3, "pierre_amelioration", 0.12, 1, 1);
        MobConfig cm4 = mob(m, "aquilin", "Aquilin", 75, Role.DISTANCE, 0.25);
        drop(cm4, "piece_or", 0.9, 11, 22);
        drop(cm4, "pierre_amelioration", 0.12, 1, 1);
    }
}
