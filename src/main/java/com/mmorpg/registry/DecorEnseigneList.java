package com.mmorpg.registry;

import java.util.List;

/** Genere par tools/gen_enseignes.py : enseignes 3D du spawn (cle, forge, etable, banque, poste, auberge). */
public final class DecorEnseigneList {
    private DecorEnseigneList() {
    }

    public static final List<DecorCitadelList.Entry> ALL = List.of(
            new DecorCitadelList.Entry("deco_enseigne_cle", 2, 0, 4, 14, 16, 12, 12),
            new DecorCitadelList.Entry("deco_enseigne_forge", 1, 0, 3, 15, 16, 13, 10),
            new DecorCitadelList.Entry("deco_enseigne_etable", 1, 0, 3, 15, 16, 13, 8),
            new DecorCitadelList.Entry("deco_enseigne_banque", 1, 0, 3, 15, 16, 13, 10),
            new DecorCitadelList.Entry("deco_enseigne_poste", 1, 0, 4, 15, 16, 12, 8),
            new DecorCitadelList.Entry("deco_enseigne_auberge", 2, 0, 2, 14, 16, 14, 8));
}
