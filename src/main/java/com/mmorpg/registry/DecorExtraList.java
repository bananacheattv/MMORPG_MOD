package com.mmorpg.registry;

import java.util.List;

/**
 * Decors 3D ecrits a la main (art/refonte_3d/outils/construire_cosmetiques.py, modeles/decors_lot3.py) : meme moteur que les decors
 * de la citadelle. Parasols : collision sur le mat seulement (data/mmorpg/decor_shapes.json), on passe sous la toile.
 */
public final class DecorExtraList {
    private DecorExtraList() {
    }

    public static final List<DecorCitadelList.Entry> ALL = List.of(
            new DecorCitadelList.Entry("deco_parasol_rouge", 6, 0, 6, 10, 16, 10, 0),
            new DecorCitadelList.Entry("deco_parasol_rose", 6, 0, 6, 10, 16, 10, 0),
            new DecorCitadelList.Entry("deco_parasol_cyan", 6, 0, 6, 10, 16, 10, 0),
            new DecorCitadelList.Entry("deco_parasol_jaune", 6, 0, 6, 10, 16, 10, 0));
}
