package com.mmorpg.cosmetic;

import com.mmorpg.item.RpgBowItem;
import com.mmorpg.item.RpgWeaponItem;
import net.minecraft.world.item.ItemStack;

/**
 * Apparences d'arme (cosmetiques de la categorie Armes) : chaque apparence s'applique a toutes les armes.
 * Le modele 3D est celui de l'objet "skin_&lt;id&gt;" (assets/mmorpg/models/item, genere par
 * art/refonte_3d/outils/construire_skins_armes.py) ; seules l'image en main et la vue a la premiere personne changent.
 */
public final class WeaponSkins {
    private WeaponSkins() {
    }

    /** Vrai si l'apparence remplace le modele de cette arme : toute apparence d'arme s'applique a toutes les armes (epees, haches,
     * batons, marteaux, arcs). Seul le modele dessine change : la pile tenue (statistiques, animations, tir) reste la vraie. */
    public static boolean appliesTo(Cosmetic c, ItemStack stack) {
        return c != null && c.category == Cosmetic.Category.ARMES && !stack.isEmpty()
                && (stack.getItem() instanceof RpgWeaponItem || stack.getItem() instanceof RpgBowItem);
    }

    public static String itemId(Cosmetic c) {
        return "skin_" + c.id;
    }

    /** Armes couvertes, en clair (fiche du cosmetique). */
    public static String label(Cosmetic c) {
        return c != null && c.category == Cosmetic.Category.ARMES ? "Toutes les armes (arcs compris)" : "";
    }
}
