package com.mmorpg.rpg;

/** Effets temporaires appliques par les competences. */
public enum BuffType {
    WAR_CRY("Cri de Guerre", "cri_de_guerre", 0xFFFF8040),
    RAGE("Rage Sanguinaire", "rage_sanguinaire", 0xFFE01818),
    ARCANE_GUARD("Garde Arcanique", "teleportation_arcanique", 0xFFC080FF),
    MANA_SHIELD("Bouclier de Mana", "bouclier_de_mana", 0xFF60A0FF),
    AGILITY("Élan Acrobatique", "saut_arriere", 0xFF80FF80),
    TAUNT("Provocation", "provocation", 0xFFFF6040),
    FORTRESS("Forteresse", "forteresse", 0xFFB0B8C8),
    SACRED_AURA("Aura Sacrée", "aura_sacree", 0xFFFFE080),
    TITAN("Rempart du Titan", "rempart_du_titan", 0xFFFFD040),
    ARMOR_FRACTURE("Armure fracturée · Défense -25 %", "cri_de_guerre", 0xFFFF7850),
    ARCANE_EXHAUSTION("Épuisement arcanique · Drain de mana", "bouclier_de_mana", 0xFFB080FF),
    MORTAL_WOUND("Plaie profonde · Soins -40 %", "rage_sanguinaire", 0xFFEF5070),
    NUCLEUS_FORCE("Force", "nucleus_force", 0xFFE6463C),
    NUCLEUS_FORCE_ECLATANT("Force · Éclatant", "nucleus_force", 0xFFE6463C),
    NUCLEUS_FORCE_COLORE("Force · Coloré", "nucleus_force", 0xFFE6463C),
    NUCLEUS_FORCE_RADIEUX("Force · Radieux", "nucleus_force", 0xFFE6463C),
    NUCLEUS_FORCE_SALEM("Force · Salem", "nucleus_force", 0xFFE6463C),
    NUCLEUS_AGILITE("Agilité", "nucleus_agilite", 0xFF50D264),
    NUCLEUS_AGILITE_ECLATANT("Agilité · Éclatant", "nucleus_agilite", 0xFF50D264),
    NUCLEUS_AGILITE_COLORE("Agilité · Coloré", "nucleus_agilite", 0xFF50D264),
    NUCLEUS_AGILITE_RADIEUX("Agilité · Radieux", "nucleus_agilite", 0xFF50D264),
    NUCLEUS_AGILITE_SALEM("Agilité · Salem", "nucleus_agilite", 0xFF50D264),
    NUCLEUS_VITALITE("Vitalité", "nucleus_vitalite", 0xFFF0AA32),
    NUCLEUS_VITALITE_ECLATANT("Vitalité · Éclatant", "nucleus_vitalite", 0xFFF0AA32),
    NUCLEUS_VITALITE_COLORE("Vitalité · Coloré", "nucleus_vitalite", 0xFFF0AA32),
    NUCLEUS_VITALITE_RADIEUX("Vitalité · Radieux", "nucleus_vitalite", 0xFFF0AA32),
    NUCLEUS_VITALITE_SALEM("Vitalité · Salem", "nucleus_vitalite", 0xFFF0AA32),
    NUCLEUS_INTELLIGENCE("Intelligence", "nucleus_intelligence", 0xFF5096FF),
    NUCLEUS_INTELLIGENCE_ECLATANT("Intelligence · Éclatant", "nucleus_intelligence", 0xFF5096FF),
    NUCLEUS_INTELLIGENCE_COLORE("Intelligence · Coloré", "nucleus_intelligence", 0xFF5096FF),
    NUCLEUS_INTELLIGENCE_RADIEUX("Intelligence · Radieux", "nucleus_intelligence", 0xFF5096FF),
    NUCLEUS_INTELLIGENCE_SALEM("Intelligence · Salem", "nucleus_intelligence", 0xFF5096FF);

    public boolean nucleus(){return name().startsWith("NUCLEUS_");}
    /** Attribut primaire augmenté par un nucléus (null sinon). */
    public Stat nucleusStat(){if(!nucleus())return null;String n=name();return n.startsWith("NUCLEUS_FORCE")?Stat.FORCE:n.startsWith("NUCLEUS_AGILITE")?Stat.AGILITE:n.startsWith("NUCLEUS_VITALITE")?Stat.VITALITE:Stat.INTELLIGENCE;}

    public boolean harmful(){return this==ARMOR_FRACTURE||this==ARCANE_EXHAUSTION||this==MORTAL_WOUND;}
    public String shortLabel(){if(nucleus())return label;return switch(this){
        case WAR_CRY->"Attaque renforcée";case RAGE->"Rage sanguinaire";case ARCANE_GUARD->"Garde arcanique";case MANA_SHIELD->"Bouclier de mana";
        case AGILITY->"Agilité renforcée";case TAUNT->"Provocation active";case FORTRESS->"Défense renforcée";case SACRED_AURA->"Aura de soin";case TITAN->"Protection du Titan";
        default->label;
        case ARMOR_FRACTURE->"Défense réduite";case ARCANE_EXHAUSTION->"Mana drainé";case MORTAL_WOUND->"Soins réduits";
    };}
    public final String label;
    public final String icon;
    public final int color;

    BuffType(String label, String icon, int color) {
        this.label = label;
        this.icon = icon;
        this.color = color;
    }
}
