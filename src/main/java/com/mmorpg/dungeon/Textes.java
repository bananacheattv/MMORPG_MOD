package com.mmorpg.dungeon;

import net.minecraft.commands.CommandSourceStack;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Display;
import net.minecraft.world.phys.AABB;
import org.jspecify.annotations.Nullable;

import java.util.Locale;

/** Textes flottants des donjons (paroles des statues, questions du sphinx...), etiquetes pour etre retires avec leur epreuve. */
final class Textes {
    static final String TAG = "aeloria_donjon";

    private Textes() {
    }

    static void put(ServerLevel level, String owner, double x, double y, double z, String text, int color, float scale) {
        String snbt = String.format(Locale.ROOT, "{text:{text:\"%s\",font:\"mmorpg:aeloria\",color:\"#%06X\"},billboard:\"center\",view_range:0.6f,background:1610612736,shadow:true,line_width:190,"
                        + "Tags:[\"%s\",\"%s\"],transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[%.2ff,%.2ff,%.2ff]}}",
                text.replace("\\", "").replace("\"", "\\\""), color & 0xFFFFFF, TAG, owner, scale, scale, scale);
        CommandSourceStack src = level.getServer().createCommandSourceStack().withLevel(level).withSuppressedOutput();
        level.getServer().getCommands().performPrefixedCommand(src, String.format(Locale.ROOT, "summon minecraft:text_display %.2f %.2f %.2f %s", x, y, z, snbt));
    }

    /** Retire les textes d'une epreuve ({@code owner}), ou tous ceux des donjons dans la zone. */
    static void clear(ServerLevel level, AABB area, @Nullable String owner) {
        for (var e : level.getEntitiesOfClass(Display.TextDisplay.class, area, d -> d.entityTags().contains(TAG) && (owner == null || d.entityTags().contains(owner)))) e.discard();
    }
}
