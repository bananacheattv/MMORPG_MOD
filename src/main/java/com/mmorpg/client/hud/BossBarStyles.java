package com.mmorpg.client.hud;

import com.mmorpg.MMORPG;
import net.minecraft.client.Minecraft;
import net.minecraft.resources.Identifier;

import java.util.HashMap;
import java.util.Map;

/**
 * Habillage de la barre de vie de chaque boss : cadre peint (portrait compris) et remplissage de la barre, generes par
 * art/hud/barres_boss.py dans textures/gui/boss_bar/&lt;cle&gt;_cadre.png et &lt;cle&gt;_barre.png, plus les couleurs du titre,
 * de l'epithete, de la trainee de degats et de l'accent (protection, annonces). Un boss sans habillage prend celui par defaut.
 */
public final class BossBarStyles {
    /**
     * @param title   couleur du nom
     * @param epithet couleur de l'epithete et des textes secondaires
     * @param ghost   couleur de la trainee de degats (la vie perdue s'efface derriere la barre)
     * @param accent  couleur des annonces d'attaque, de la protection et des marques de phase
     * @param glow    lueur du cadre quand la vie est basse ou a chaque changement de phase
     */
    public record Style(String key, Identifier frame, Identifier fill, int title, int epithet, int ghost, int accent, int glow) {
    }

    private static final Map<String, Style> STYLES = new HashMap<>();
    private static final Map<Identifier, Boolean> PRESENT = new HashMap<>();
    public static final Style DEFAULT = make("defaut", 0xFFFFD27A, 0xFFE8C9A0, 0xFFFFE6B0, 0xFFFF8A50, 0xFFFF5030);

    static {
        // boss des donjons (un habillage par boss)
        put("geodrax", 0xFFE7C4FF, 0xFFC7A6E8, 0xFFF6E6FF, 0xFFC98CFF, 0xFFB25CFF);
        put("morvran", 0xFFC8FFF6, 0xFFA8D8D0, 0xFFE8FFFA, 0xFF5CDCDA, 0xFF21AAB0);
        put("mycorhize", 0xFFDCFF9A, 0xFFB4D890, 0xFFF0FFD8, 0xFF7EC832, 0xFF9050C0);
        put("ronceraine", 0xFFFFC0C8, 0xFFE0A0A8, 0xFFFFF0D0, 0xFFC83652, 0xFF5AA444);
        put("vesperal", 0xFFE6CCFF, 0xFFCDB8E0, 0xFFFFF0C8, 0xFFF4C858, 0xFFA466EE);
        put("fornax", 0xFFFFC890, 0xFFE0B894, 0xFFFFE8C0, 0xFFFF7A1C, 0xFFFFAE3C);
        put("ysolde", 0xFFC8FFF8, 0xFFE0B8CC, 0xFFFFF0F6, 0xFFAE447E, 0xFF72D6D6);
        put("jadeon", 0xFFC8FFDE, 0xFFFFD66E, 0xFFF0FFF4, 0xFF2A9A5E, 0xFF6CEBA6);
        put("alchimere", 0xFFE6FFAA, 0xFFDFBB5A, 0xFFF4FFE0, 0xFF5C9418, 0xFF9EE034);
        put("thalassar", 0xFFA8FCFF, 0xFFE8C060, 0xFFECFFFF, 0xFF0A5060, 0xFF52E2EE);
        put("palimpseste", 0xFFB8C4FF, 0xFFE8C060, 0xFFF0F2FF, 0xFF241A50, 0xFF7080FF);
        put("invictus", 0xFFFFE6A0, 0xFFE8C060, 0xFFFFF8E8, 0xFF5A1410, 0xFFFFD860);
        put("cadran", 0xFFFFE0A0, 0xFFE8BA5A, 0xFFFFF6E6, 0xFF4A2410, 0xFFFFA03C);
        put("cyclone", 0xFFC8E8FF, 0xFF78BEFF, 0xFFF4FAFF, 0xFF102040, 0xFF78BEFF);
        put("silence", 0xFF9EEADF, 0xFF3CC8BC, 0xFFD6FFF8, 0xFF082422, 0xFF3CC8BC);
        // boss de famille gardes pour leur donjon
        put("gobelin_chef_de_guerre", 0xFFB8E070, 0xFFD8C890, 0xFFF0F0B0, 0xFFE0B040, 0xFF90D040);
        put("pharaos", 0xFFFFD86A, 0xFFE8D2A0, 0xFFFFF0C0, 0xFF5AD0E0, 0xFFE0B040);
        put("volcarion", 0xFFFFB060, 0xFFF0C090, 0xFFFFE0A0, 0xFFFF7020, 0xFFFF5010);
        put("borealis", 0xFFC8F0FF, 0xFFB0D8F0, 0xFFF0FAFF, 0xFF7FD8FF, 0xFF60C0FF);
        put("nihilarque", 0xFFE6B8FF, 0xFFC8A0E8, 0xFFF6DCFF, 0xFFD88CFF, 0xFFB04EE6);
        put("matriastre", 0xFFC8F060, 0xFFD0E0A0, 0xFFF0FFC0, 0xFFA8E83A, 0xFF80D030);
    }

    private BossBarStyles() {
    }

    private static Style make(String key, int title, int epithet, int ghost, int accent, int glow) {
        return new Style(key, MMORPG.id("textures/gui/boss_bar/" + key + "_cadre.png"), MMORPG.id("textures/gui/boss_bar/" + key + "_barre.png"),
                title, epithet, ghost, accent, glow);
    }

    private static void put(String key, int title, int epithet, int ghost, int accent, int glow) {
        STYLES.put(key, make(key, title, epithet, ghost, accent, glow));
    }

    /** Habillage d'un boss ; si son cadre peint n'existe pas (pas encore genere), ses couleurs sur le cadre par defaut. */
    public static Style of(String mobKey) {
        Style s = STYLES.get(mobKey);
        if (s == null) return DEFAULT;
        if (!present(s.frame())) return new Style(s.key(), DEFAULT.frame(), present(s.fill()) ? s.fill() : DEFAULT.fill(), s.title(), s.epithet(),
                s.ghost(), s.accent(), s.glow());
        return s;
    }

    private static boolean present(Identifier id) {
        return PRESENT.computeIfAbsent(id, i -> Minecraft.getInstance().getResourceManager().getResource(i).isPresent());
    }
}
