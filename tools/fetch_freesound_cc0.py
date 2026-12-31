# -*- coding: utf-8 -*-
"""Banque de vraies prises de son CC0 (Freesound) pour les sons des monstres.

Pour chaque groupe : recherche Freesound filtree sur la licence Creative Commons 0 (pertinence), licence relue sur chaque
resultat (« License: Creative Commons 0 »), puis telechargement de l'apercu haute qualite (mp3 128 kb/s) dans
tools/_sfx_cache/freesound/<groupe>/<id>.mp3 (dossier ignore par git). Seules les prises utilisees par les recettes
(tools/mob_sfx/*.py) sont creditees dans CREDITS_SONS.md. Les prises sont triees a l'oreille automatique
(tools/mob_sfx/ear.py) avant montage.

    python tools/fetch_freesound_cc0.py              # tous les groupes
    python tools/fetch_freesound_cc0.py acide_ gob_  # seulement les groupes qui commencent par ces prefixes
    python tools/fetch_freesound_cc0.py --credits    # recrire seulement les credits
"""
import glob
import html
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, 'tools', '_sfx_cache', 'freesound')
CREDITS = os.path.join(ROOT, 'CREDITS_SONS.md')
UA = {'User-Agent': 'Mozilla/5.0 (sfx-fetch)'}

# groupe -> (requete, nombre de prises, duree max en s)
QUERIES = {
    # ---- 1re passe Pallastre (conservee pour les credits)
    'pallastre_spit': ('spit', 8, 6), 'pallastre_spit_mouth': ('spitting mouth', 6, 6), 'pallastre_slime': ('slime squelch', 8, 6),
    'pallastre_goo': ('goo splat', 8, 6), 'pallastre_sizzle': ('sizzle', 8, 30), 'pallastre_frying': ('frying pan sizzle', 4, 40),
    'pallastre_mud': ('mud bubbles', 6, 40), 'pallastre_gurgle': ('gurgle throat', 8, 10), 'pallastre_gargle': ('gargle', 6, 10),
    'pallastre_growl': ('creature growl wet', 8, 10), 'pallastre_groan': ('monster groan', 8, 10), 'pallastre_hiss': ('steam hiss', 6, 20),
    'pallastre_snore': ('snore', 6, 20),
    # ---- famille acide
    'acide_bumblebee': ('bumblebee', 10, 40), 'acide_bee': ('bee buzzing close', 8, 40), 'acide_hornet': ('hornet', 8, 40),
    'acide_wasp': ('wasp', 6, 40), 'acide_beehive': ('beehive', 4, 60), 'acide_fly_window': ('fly buzzing', 6, 40),
    'acide_stab': ('knife stab flesh', 8, 8), 'acide_punch': ('punch body impact', 8, 6), 'acide_honey': ('honey', 6, 20),
    'acide_sticky': ('sticky goo', 6, 20), 'acide_squelch': ('squelch', 10, 10), 'acide_moth': ('moth wings', 6, 30),
    'acide_bird_wings': ('bird wings flapping', 10, 20), 'acide_pigeon': ('pigeon flying wings', 8, 20),
    'acide_paper_flutter': ('paper flutter', 6, 15), 'acide_fabric_flap': ('fabric flap', 6, 15), 'acide_sand_pour': ('sand pour', 6, 20),
    'acide_glass_shards': ('glass shards', 8, 10), 'acide_glass_tinkle': ('glass tinkle', 6, 10), 'acide_swoop': ('swoosh fast', 8, 6),
    'acide_cicada': ('cicada', 6, 30), 'acide_cricket': ('cricket chirp', 6, 30), 'acide_katydid': ('katydid', 4, 30),
    'acide_celery': ('celery snap', 8, 10), 'acide_cabbage': ('cabbage', 6, 15), 'acide_vegetable': ('vegetable squish', 6, 15),
    'acide_leaves': ('leaves rustle', 8, 20), 'acide_plant_creak': ('creak stem', 6, 15), 'acide_seed_pop': ('seed pod pop', 6, 10),
    'acide_puff': ('air puff', 6, 6), 'acide_roots': ('roots tearing', 6, 15), 'acide_wood_crack': ('wood crack', 8, 10),
    'acide_ground_crack': ('ground crack', 6, 15), 'acide_hiss_throat': ('creature hiss', 8, 10), 'acide_crab': ('crab walking', 6, 20),
    'acide_claws': ('claws scratching', 6, 15), 'acide_shell_crack': ('crab shell crack', 6, 10), 'acide_beetle': ('beetle clicking', 6, 20),
    'acide_cockroach': ('hissing cockroach', 6, 20), 'acide_snake_hiss': ('snake hiss', 8, 10), 'acide_digging': ('digging dirt', 8, 20),
    'acide_rumble': ('earth rumble', 6, 20), 'acide_bite': ('bite crunch', 8, 6), 'acide_lion': ('lion roar', 8, 15),
    'acide_tiger': ('tiger growl', 6, 15), 'acide_bear': ('bear roar', 6, 15), 'acide_walrus': ('walrus', 4, 20),
    'acide_swan_wings': ('large wings flapping', 6, 20), 'acide_sword_swing': ('sword swing', 8, 5), 'acide_scrape': ('bone scrape', 6, 10),
    'acide_heavy_impact': ('heavy impact ground', 8, 8), 'acide_body_fall': ('body fall', 6, 6), 'acide_egg_crack': ('egg crack', 6, 8),
    'acide_eagle': ('eagle scream', 6, 10), 'acide_hawk': ('hawk screech', 6, 10),
    # ---- famille du desert
    'desert_jackal': ('jackal', 8, 30), 'desert_coyote': ('coyote howl', 8, 30), 'desert_coyote_yip': ('coyote yip', 6, 30),
    'desert_dog_growl': ('dog growl', 8, 15), 'desert_dog_snarl': ('dog snarl', 8, 15), 'desert_dog_bark': ('dog bark aggressive', 6, 15),
    'desert_bones': ('bones rattle', 10, 15), 'desert_skeleton': ('skeleton', 8, 15), 'desert_bone_crack': ('bone crack', 8, 8),
    'desert_sand_steps': ('footsteps sand', 8, 30), 'desert_bow': ('bow string release', 8, 8), 'desert_arrow': ('arrow whoosh', 8, 6),
    'desert_arrow_hit': ('arrow impact wood', 8, 6), 'desert_bow_creak': ('bow draw creak', 6, 8), 'desert_rasp': ('raspy breath', 6, 15),
    'desert_scorpion': ('scorpion', 4, 15), 'desert_claw_snap': ('claw snap', 6, 8), 'desert_vulture': ('vulture', 8, 30),
    'desert_raven': ('raven croak', 6, 20), 'desert_big_wings': ('wings flap', 8, 15), 'desert_feathers': ('feathers', 6, 15),
    'desert_sandstorm': ('sandstorm', 6, 60), 'desert_cloth_tear': ('cloth tear', 6, 8), 'desert_fabric': ('fabric rustle', 6, 15),
    'desert_chant': ('monk chanting', 6, 30), 'desert_throat_sing': ('throat singing', 4, 30), 'desert_pottery': ('pottery break', 8, 8),
    'desert_zombie': ('zombie groan', 8, 15), 'desert_sword_slash': ('sword slash', 8, 5), 'desert_gong': ('gong', 6, 20),
    'desert_sand_pour': ('sand falling', 6, 30), 'desert_mud_suck': ('mud suction', 6, 15), 'desert_stone_crack': ('stone crack', 6, 10),
    # ---- famille des gobelins
    'gob_goblin': ('goblin', 12, 10), 'gob_monkey': ('monkey screech', 8, 15), 'gob_chimp': ('chimpanzee', 6, 20),
    'gob_pig': ('pig grunt', 6, 15), 'gob_hyena': ('hyena laugh', 4, 20), 'gob_imp_laugh': ('creature laugh', 6, 10),
    'gob_club': ('wooden club hit', 6, 6), 'gob_heavy_whoosh': ('heavy whoosh', 6, 5), 'gob_ground_slam': ('ground slam', 6, 8),
    'gob_debris': ('rock debris', 6, 10), 'gob_knife_throw': ('knife throw', 6, 6), 'gob_knife_wood': ('knife stab wood', 6, 6),
    'gob_knife_slash': ('knife slash', 8, 5), 'gob_smoke': ('smoke bomb', 6, 10), 'gob_dagger_draw': ('dagger draw', 6, 5),
    'gob_ice_crack': ('ice crack', 6, 10), 'gob_spark': ('electric spark', 8, 10), 'gob_thunder': ('thunder close', 6, 30),
    'gob_lightning': ('lightning strike', 6, 20), 'gob_arc': ('electric arc', 6, 15), 'gob_explosion': ('explosion', 8, 10),
    'gob_firecracker': ('firecracker', 8, 10), 'gob_fuse': ('fuse burning', 6, 20), 'gob_bottle_break': ('glass bottle break', 8, 8),
    'gob_gas_hiss': ('gas leak hiss', 4, 20),
    # ---- 3e passe : complements famille acide (mille-pattes, reine)
    'acide2_centipede': ('centipede', 6, 20), 'acide2_insect_hiss': ('insect hiss', 6, 15), 'acide2_crab_click': ('crab claws', 6, 15),
    'acide2_beetle_click': ('beetle clicking', 6, 15), 'acide2_skitter': ('insect walking', 6, 15), 'acide2_nails': ('fingernails tapping', 6, 15),
    'acide2_nut_crack': ('nut crack', 6, 8), 'acide2_earthquake': ('earthquake', 6, 25), 'acide2_dirt_hit': ('dirt impact', 6, 8),
    'acide2_alligator': ('alligator hiss', 6, 15), 'acide2_camel': ('camel growl', 6, 15), 'acide2_walrus': ('walrus', 4, 20),
    'acide2_big_wings': ('large wings flapping', 6, 15), 'acide2_blade_swoosh': ('blade swoosh', 6, 5), 'acide2_body_fall': ('body fall', 6, 6),
    'acide2_egg_squish': ('egg squish', 6, 8), 'acide2_heavy_impact': ('heavy impact ground', 6, 8),
    # ---- 3e passe : complements famille desert
    'desert2_bow_shot': ('bow shot', 8, 6), 'desert2_bow_draw': ('bow draw', 6, 8), 'desert2_arrow_fly': ('arrow flyby', 6, 6),
    'desert2_arrow_thud': ('arrow hit', 8, 5), 'desert2_wood_creak': ('wood creak', 6, 10), 'desert2_breath_rasp': ('raspy breathing', 6, 15),
    'desert2_monster_breath': ('monster breathing', 6, 15), 'desert2_wind_howl': ('wind howling', 6, 30), 'desert2_sand_wind': ('desert wind', 6, 30),
    'desert2_claws': ('claws clicking', 6, 10), 'desert2_eagle': ('eagle screech', 6, 15), 'desert2_hawk': ('hawk screech', 6, 15),
    'desert2_wing_flap': ('wing flap', 8, 6), 'desert2_cloth_whoosh': ('cloth whoosh', 6, 5), 'desert2_ceramic': ('ceramic break', 6, 6),
    'desert2_whisper': ('whisper', 6, 10), 'desert2_groan': ('groan', 8, 8), 'desert2_stone_slide': ('stone slide', 6, 10),
    'desert2_stone_grind': ('stone grinding', 6, 15), 'desert2_rock_impact': ('rock impact', 6, 8), 'desert2_sword_clash': ('sword clash', 6, 5),
    'desert2_metal_scrape': ('metal scrape', 6, 8), 'desert2_fire_whoosh': ('fire whoosh', 6, 6), 'desert2_bone_snap': ('bone snap', 6, 5),
    'desert3_death_whistle': ('death whistle', 6, 10), 'desert3_sand_slide': ('sand avalanche', 6, 20), 'desert3_camel': ('camel', 6, 15),
    'desert3_lion_growl': ('lion growl', 6, 10), 'desert3_thunder_crack': ('thunder crack', 6, 10), 'desert3_gong_hit': ('gong hit', 6, 15),
    'desert3_sand_steps': ('footsteps sand', 8, 15), 'desert3_fire_burst': ('fire burst', 6, 6), 'desert3_death_rattle': ('death rattle', 6, 10),
    # chef de guerre gobelin
    'gob2_war_horn': ('war horn', 6, 15), 'gob2_shofar': ('shofar', 6, 15), 'gob2_axe_chop': ('axe chop wood', 6, 6),
    'gob2_axe_swing': ('axe swing', 6, 6), 'gob2_catapult': ('catapult', 6, 10), 'gob2_whistle_fall': ('firework whistle', 6, 8),
    'gob2_war_cry': ('war cry', 6, 8), 'gob2_ogre': ('ogre', 6, 8), 'gob2_army_shout': ('army shout', 6, 10),
    'gob3_run_dirt': ('running footsteps dirt', 6, 10), 'gob3_chainmail': ('chainmail', 6, 8),
    'gob3_heavy_steps': ('heavy footsteps', 6, 10), 'gob3_metal_drop': ('metal drop ground', 6, 6),
    'gob3_flesh_hit': ('flesh hit', 6, 4), 'gob3_man_roar': ('man roar', 6, 6),
    # famille de feu
    'feu3_torch': ('torch fire', 6, 10), 'feu3_flamethrower': ('flamethrower', 6, 10), 'feu3_campfire': ('campfire crackling', 6, 30),
    'feu3_gas_burner': ('gas burner', 6, 15), 'feu3_ignite': ('fire ignite', 6, 6), 'feu3_lava': ('lava', 6, 20),
    'feu3_evil_laugh': ('evil laugh deep', 6, 8), 'feu3_crocodile': ('crocodile', 6, 10), 'feu3_lizard': ('lizard hiss', 6, 10),
    'feu3_crow': ('crow caw', 8, 10), 'feu3_rattlesnake': ('rattlesnake', 6, 10), 'feu3_big_dog': ('big dog bark', 6, 6),
    'feu3_dog_whine': ('dog whine', 6, 6), 'feu3_rock_slide': ('rockslide', 6, 15), 'feu3_boulder': ('boulder impact', 6, 8),
    'feu3_volcano': ('volcano', 6, 30),
    'feu4_whip': ('whip crack', 6, 4), 'feu4_bite': ('bite snap', 6, 4), 'feu4_paws': ('dog running paws', 6, 10),
    'feu4_fireball': ('fireball', 6, 6), 'feu4_steam': ('steam hiss', 6, 8), 'feu4_chest': ('chest thump', 6, 6),
    'feu4_giant_steps': ('giant footsteps', 6, 10), 'feu4_molotov': ('molotov', 6, 8),
    # famille des glaces
    'glace3_elk': ('elk bugle', 6, 10), 'glace3_deer': ('deer call', 6, 10), 'glace3_hooves': ('hooves', 6, 10),
    'glace3_antlers': ('antlers', 6, 8), 'glace3_gorilla': ('gorilla', 6, 10), 'glace3_bear': ('bear growl', 6, 10),
    'glace3_ferret': ('ferret', 6, 10), 'glace3_owl': ('owl hoot', 6, 10), 'glace3_barn_owl': ('barn owl', 6, 10),
    'glace3_elephant': ('elephant trumpet', 6, 10), 'glace3_elephant_rumble': ('elephant rumble', 6, 15),
    'glace3_ice_break': ('ice breaking', 6, 10), 'glace3_icicle': ('icicle', 6, 8), 'glace3_snow_steps': ('footsteps snow', 8, 15),
    'glace3_snow_crunch': ('snow crunch', 6, 10), 'glace3_snow_dig': ('digging snow', 6, 10), 'glace3_blizzard': ('blizzard', 6, 30),
    'glace4_stag': ('red deer stag', 6, 15), 'glace4_reindeer': ('reindeer', 6, 10), 'glace4_moose': ('moose', 6, 10),
    'glace4_polar_bear': ('polar bear', 6, 10), 'glace4_bear_roar': ('bear roar', 6, 8), 'glace4_gorilla_roar': ('gorilla roar', 6, 8),
    'glace4_chest_beat': ('gorilla chest beat', 6, 8), 'glace4_weasel': ('weasel', 6, 10), 'glace4_otter': ('otter', 6, 10),
    'glace4_ferret_dook': ('ferret dooking', 6, 10), 'glace4_great_owl': ('great horned owl', 6, 10), 'glace4_hawk': ('hawk screech', 6, 6),
    'glace4_elephant_roar': ('elephant roar', 6, 10), 'glace4_ice_shatter': ('ice shatter', 6, 6), 'glace4_lake_ice': ('frozen lake ice', 6, 20),
    'glace4_snowball': ('snowball', 6, 4), 'glace4_avalanche': ('avalanche', 6, 15), 'glace4_wind_howl': ('wind howling', 6, 20),
    'glace4_snow_shovel': ('snow shovel', 6, 8), 'glace4_horse_snow': ('horse snow', 6, 15),
    'glace5_squirrel': ('squirrel chatter', 6, 10), 'glace5_rat': ('rat squeak', 6, 6), 'glace5_mink': ('mink', 6, 10),
    'glace5_guinea_pig': ('guinea pig', 6, 8), 'glace5_cat_hiss': ('cat hiss', 6, 4), 'glace5_owl_screech': ('owl screech', 6, 8),
    'glace5_deer_grunt': ('deer grunt', 6, 8), 'glace5_horse_snort': ('horse snort', 6, 5), 'glace5_elephant': ('elephant', 8, 12),
    # famille de l'End
    'end3_whale': ('whale', 6, 20), 'end3_crystal': ('crystal glass', 6, 8), 'end3_wine_glass': ('wine glass rub', 6, 10),
    'end3_metal_resonance': ('metal resonance', 6, 15), 'end3_spear': ('spear throw', 6, 6), 'end3_sword_swing': ('sword swing', 8, 5),
    'end3_suction': ('air suction', 6, 6), 'end3_glass_shatter': ('glass shatter', 6, 6), 'end3_whoosh_deep': ('deep whoosh', 6, 6),
    # Geodrax (boss de la Mine d'Amethyste) : bete de roche a dos de geode qui chante
    'geo_singing_bowl': ('singing bowl', 6, 30), 'geo_wine_glass': ('wine glass rub', 5, 25), 'geo_crystal_hit': ('crystal hit', 6, 10),
    'geo_glass_break': ('glass break', 6, 8), 'geo_rock_impact': ('rock impact', 6, 8), 'geo_rockslide': ('rockslide', 5, 20),
    'geo_cave_rumble': ('cave rumble', 5, 30), 'geo_stone_grind': ('stone grinding', 5, 15), 'geo_bear_roar': ('bear roar', 6, 15),
    'geo_lion_roar': ('lion roar', 6, 15), 'geo_hippo': ('hippo', 4, 20), 'geo_heavy_steps': ('heavy footsteps', 5, 15),
    'geo_boulder_roll': ('boulder rolling', 5, 20), 'geo_whoosh_heavy': ('heavy whoosh', 6, 5), 'geo_debris': ('rock debris falling', 5, 12),
    'geo_rock_drop': ('large rock drop', 5, 10),
    # ---- Morvran, le Capitaine Noyé (Galion des Brumes)
    'gal_ship_creak': ('ship creaking', 5, 30), 'gal_wood_creak': ('wood creak', 5, 15), 'gal_chain': ('chain rattle', 6, 10),
    'gal_chain_drag': ('chain drag', 5, 15), 'gal_anchor': ('anchor chain', 5, 20), 'gal_metal_clang': ('heavy metal impact', 6, 8),
    'gal_cannon': ('cannon fire', 6, 10), 'gal_explosion': ('explosion distant', 5, 10), 'gal_splash': ('water splash big', 6, 8),
    'gal_wave': ('wave crash', 6, 15), 'gal_underwater': ('underwater', 4, 30), 'gal_bell': ('ship bell', 5, 15),
    'gal_ghost': ('ghost moan', 6, 15), 'gal_wind_howl': ('wind howl', 5, 30), 'gal_monster_growl': ('monster growl deep', 6, 10),
    'gal_zombie': ('zombie groan', 6, 10), 'gal_footsteps_wet': ('footsteps wet', 5, 15), 'gal_boots': ('heavy boots footsteps wood', 5, 15),
    'gal_whoosh': ('whoosh', 6, 5), 'gal_bubbles': ('bubbles', 5, 15), 'gal_gurgle': ('gurgle', 5, 10), 'gal_foghorn': ('foghorn', 4, 20),
    'gal_drip': ('water dripping cave', 4, 20),
    'gal_ocean': ('ocean waves crashing', 5, 25), 'gal_cannon_real': ('cannon shot', 6, 10), 'gal_man_growl': ('man growl', 5, 10),
    'gal_water_pour': ('water pouring bucket', 4, 10), 'gal_sword_whoosh': ('sword whoosh', 5, 5),
    # ---- Mycorhize, le Cœur du Mycélium (Grotte Mycélienne)
    'myc_squelch': ('squelch', 6, 6), 'myc_mud_steps': ('mud footsteps', 5, 15), 'myc_dirt': ('dirt impact', 6, 6),
    'myc_earth_crumble': ('earth crumble', 5, 10), 'myc_wood_crack': ('wood crack branch', 6, 6), 'myc_tree_creak': ('tree creak', 5, 15),
    'myc_heartbeat': ('heartbeat', 5, 20), 'myc_hiss': ('air hiss release', 6, 6), 'myc_bellows': ('bellows', 4, 10),
    'myc_wet_pop': ('wet pop', 6, 4), 'myc_walrus': ('walrus', 4, 15), 'myc_elephant': ('elephant rumble', 4, 15),
    'myc_groan': ('creature groan', 6, 8), 'myc_rumble': ('earth rumble', 5, 20), 'myc_swamp': ('swamp bubbles', 4, 20),
    'myc_flesh': ('flesh tear', 5, 5), 'myc_pumpkin': ('pumpkin smash', 4, 5), 'myc_roots': ('roots pulling', 5, 10),
    'myc_spray': ('spray powder', 4, 6),
    # ---- Ronceraine, la Reine des Ronces (Jardins Suspendus)
    'ron_whip': ('whip crack', 6, 4), 'ron_bush': ('bush rustle', 6, 10), 'ron_leaves': ('leaves rustle', 6, 10),
    'ron_bees': ('bees buzzing', 5, 20), 'ron_hive': ('beehive', 4, 20), 'ron_pod': ('seed pod', 5, 6),
    'ron_branch': ('branch snap', 6, 5), 'ron_rope': ('rope creak stretch', 5, 8), 'ron_cat_hiss': ('cat hiss', 5, 5),
    'ron_scream': ('female scream', 5, 6), 'ron_wind_trees': ('wind through trees', 4, 25), 'ron_flutter': ('cloth flutter', 5, 6),
    'ron_tear': ('plant tearing', 5, 6), 'ron_celery': ('celery snap', 5, 4), 'ron_grass_steps': ('footsteps grass', 5, 15),
    'ron_whisper': ('whisper', 5, 10), 'ron_birds': ('birds garden', 4, 25), 'ron_gust': ('wind gust', 5, 8),
    'ron_pop': ('cork pop', 5, 3), 'ron_rip': ('tearing grass', 5, 6), 'ron_fem_growl': ('female creature growl', 5, 6),
    'ron_rope2': ('rope tension', 4, 6), 'ron_lettuce': ('lettuce', 5, 4),
    'ves_organ': ('pipe organ chord', 6, 15), 'ves_organ_low': ('organ low note', 5, 20), 'ves_bell': ('church bell toll', 6, 12),
    'ves_bell_big': ('large bell single strike', 5, 12), 'ves_chain': ('chain rattle', 6, 6), 'ves_thurible': ('chain swing', 5, 8),
    'ves_whoosh': ('whoosh swing', 6, 3), 'ves_choir': ('ghost choir', 5, 20), 'ves_moan': ('ghost moan', 6, 10),
    'ves_bones': ('bones rattle', 6, 5), 'ves_skeleton': ('bone crack', 5, 4), 'ves_crypt': ('crypt ambience', 4, 30),
    'ves_stone': ('stone impact heavy', 6, 4), 'ves_whisper': ('creepy whispers', 5, 10), 'ves_groan': ('old man groan', 5, 5),
    'ves_pipe': ('metal pipe impact', 6, 4), 'ves_glass': ('glass shatter', 5, 4), 'ves_fire': ('torch fire whoosh', 5, 6),
    'ves_steps': ('footsteps stone slow', 5, 15), 'ves_breath': ('raspy breath exhale', 5, 5), 'ves_wind': ('wind howling cave', 4, 20),
    'ves_incense': ('incense burning', 4, 10), 'ves_monk': ('monk chant low', 4, 20),
    # prises choisies a la main (nombre = prises gardees, pour ne pas relancer la recherche)
    'for_anvil': ('hammer anvil', 6, 20), 'for_smith': ('blacksmith forge', 5, 60), 'for_clang': ('heavy metal clang', 6, 6),
    'for_bellows': ('bellows', 5, 20), 'for_furnace': ('furnace roar', 5, 30), 'for_blast': ('blast furnace', 4, 60),
    'for_lava': ('lava bubbling', 4, 30), 'for_pour': ('molten metal pour', 4, 30), 'for_grinder': ('grinder sparks', 5, 15),
    'for_steam': ('steam hiss', 6, 10), 'for_creak': ('metal creak', 6, 10), 'for_grind': ('metal grinding', 6, 10),
    'for_steps': ('heavy metal footsteps', 5, 15), 'for_door': ('iron door slam', 5, 6), 'for_drop': ('metal drop heavy', 6, 5),
    'for_rumble': ('earthquake rumble', 4, 20), 'for_whoosh': ('heavy whoosh', 6, 3), 'for_fire': ('fire whoosh', 6, 6),
    'for_engine': ('steam engine', 4, 30), 'for_chain': ('heavy chain', 5, 8), 'for_debris': ('rock debris fall', 5, 6),
    'for_hiss_lava': ('hot metal water quench', 5, 10),
    'ves_orgue': ('pipe organ', 8, 100), 'ves_glas': ('church bell toll', 7, 100), 'ves_crypte': ('underground cathedral', 1, 100),
    'ves_organ2': ('church organ', 6, 30), 'ves_organ3': ('organ chord', 6, 30), 'ves_bell2': ('church bell', 6, 30),
    'ves_bell3': ('bell toll', 6, 30), 'ves_cathedral': ('cathedral ambience', 4, 60), 'ves_torch': ('torch fire', 5, 20),
    'ves_cavewind': ('cave wind', 4, 40), 'ves_breath2': ('breath', 5, 6), 'ves_stone2': ('stone hit', 6, 5),
    'ves_steps2': ('footsteps stone', 5, 20), 'ves_groan2': ('zombie groan', 5, 6), 'ves_choir2': ('choir', 5, 30),
    # Ysolde, la Comtesse des Soupirs (Manoir des Soupirs)
    'yso_sigh': ('woman sigh', 6, 6), 'yso_sigh2': ('female sigh breath', 5, 6), 'yso_laugh': ('woman evil laugh', 6, 8),
    'yso_laugh2': ('female laugh creepy', 5, 8), 'yso_fan': ('hand fan', 6, 4), 'yso_silk': ('fabric swish', 6, 3),
    'yso_dress': ('dress rustle', 5, 8), 'yso_chandelier': ('chandelier crash', 5, 8), 'yso_glass': ('glass shatter', 6, 5),
    'yso_crystal': ('crystal chime', 5, 6), 'yso_curtain': ('curtain', 6, 6), 'yso_scream': ('woman scream', 6, 5),
    'yso_moan': ('female ghost moan', 5, 10), 'yso_gasp': ('woman gasp', 6, 3), 'yso_heels': ('high heels wooden floor', 5, 15),
    'yso_whisper': ('ghost whispers', 5, 15), 'yso_wind': ('haunted wind', 4, 20), 'yso_musicbox': ('music box', 5, 30),
    'yso_whoosh': ('ghost whoosh', 6, 4), 'yso_ballroom': ('ballroom ambience', 3, 60),
    'mdj_jade_fox': ('fox', 8, 8), 'mdj_jade_paper': ('paper rustle', 5, 6), 'mdj_jade_fish': ('fish splash water', 5, 6),
    'mdj_jade_fire': ('fire ignite whoosh', 5, 6), 'mdj_jade_flop': ('fish flopping', 5, 8),
    'jad_gong': ('gong hit', 6, 12), 'jad_bowl': ('singing bowl', 5, 15), 'jad_chimes': ('wind chimes', 5, 10),
    'jad_stone': ('stone grinding', 6, 6), 'jad_crack': ('stone crack', 6, 4), 'jad_ceramic': ('ceramic break', 6, 4),
    'jad_dragon': ('dragon roar', 6, 6), 'jad_growl': ('monster growl deep', 5, 5), 'jad_whoosh': ('whoosh', 6, 3),
    'jad_drum': ('taiko drum', 5, 6), 'jad_chant': ('throat singing', 5, 15), 'jad_om': ('male chant om', 5, 12),
    'jad_laugh': ('deep male laugh', 6, 6), 'jad_grunt': ('man grunt', 6, 3), 'jad_bell': ('temple bell', 5, 10),
    'jad_rock': ('rock impact', 6, 4), 'jad_shatter': ('stone shatter', 5, 5), 'jad_wind': ('wind mountain', 4, 20),
    'jad_bamboo': ('bamboo', 6, 4), 'jad_coins': ('coins drop', 5, 4),
    'alc_bubble': ('bubbling liquid', 6, 8), 'alc_boil': ('boiling pot', 5, 15), 'alc_glass': ('glass bottle break', 6, 4),
    'alc_splash': ('liquid splash', 6, 3), 'alc_hiss': ('acid hiss', 6, 5), 'alc_steam': ('steam release', 6, 6),
    'alc_sizzle': ('sizzle', 6, 6), 'alc_goo': ('slime squelch', 6, 3), 'alc_gurgle': ('gurgle', 6, 4),
    'alc_metal': ('metal clank', 6, 3), 'alc_hydraulic': ('hydraulic piston', 6, 4), 'alc_servo': ('servo motor', 5, 4),
    'alc_creature': ('creature scream', 6, 4), 'alc_monster': ('monster roar wet', 6, 5), 'alc_cackle': ('witch cackle', 6, 5),
    'alc_explosion': ('small explosion', 6, 4), 'alc_geyser': ('water geyser', 5, 8), 'alc_pour': ('pouring liquid', 5, 6),
    'alc_wave': ('water wave crash', 5, 6), 'alc_lab': ('laboratory ambience', 4, 20), 'alc_crack': ('glass crack', 6, 4),
    'tha_roar': ('sea monster roar', 6, 6), 'tha_hiss': ('snake hiss', 6, 4), 'tha_bite': ('jaw snap bite', 6, 3),
    'tha_whale': ('whale song', 5, 20), 'tha_walrus': ('walrus', 5, 8), 'tha_splash': ('big water splash', 6, 5),
    'tha_dive': ('diving into water', 6, 5), 'tha_whirl': ('whirlpool drain', 5, 10), 'tha_spout': ('water jet spray', 6, 6),
    'tha_bubble': ('bubble pop', 6, 3), 'tha_underwater': ('underwater ambience', 4, 30), 'tha_rock': ('rock crash', 6, 4),
    'tha_wave': ('big wave crash', 5, 8), 'tha_slap': ('water slap', 6, 3), 'tha_drip': ('cave water drip', 5, 15),
    'tha_gulp': ('gulp', 6, 3), 'tha_creature': ('creature growl wet', 6, 5),
    'pal_book_slam': ('book slam shut', 6, 3), 'pal_book_drop': ('book drop floor', 6, 3), 'pal_page_flip': ('page turn', 6, 3),
    'pal_pages': ('flipping pages', 6, 6), 'pal_paper_tear': ('paper tear rip', 6, 3), 'pal_paper_whoosh': ('paper whoosh', 6, 3),
    'pal_whisper': ('whispering voices', 5, 15), 'pal_quill': ('quill writing', 5, 10), 'pal_ink': ('liquid splat', 6, 3),
    'pal_books_fall': ('books falling', 6, 6), 'pal_shelf': ('bookshelf wood creak', 6, 6), 'pal_chain': ('chains rattle', 6, 5),
    'pal_candle': ('candle blow', 6, 4), 'pal_tick': ('clock tick', 6, 6), 'pal_growl': ('monster growl', 6, 5),
    'pal_library': ('library ambience', 4, 30), 'pal_wind': ('wind gust', 6, 6), 'pal_leather': ('leather creak', 6, 4),
    # ---- boss Invictus (colisee de marbre)
    'inv_crowd': ('crowd cheer stadium', 6, 12), 'inv_boo': ('crowd booing', 6, 12), 'inv_horn': ('war horn', 6, 12),
    'inv_slash': ('sword slash', 6, 3), 'inv_unsheath': ('sword unsheathe', 5, 3), 'inv_shield': ('shield bash', 6, 3),
    'inv_spear': ('spear impact', 6, 3), 'inv_arrow': ('arrow impact wood', 6, 3), 'inv_sand': ('sand pour', 6, 6),
    'inv_gate': ('iron gate open', 6, 8), 'inv_stone_crack': ('stone crack', 6, 4), 'inv_grind': ('stone grinding', 6, 6),
    'inv_warcry': ('man battle cry', 6, 4), 'inv_roar_man': ('man roar angry', 6, 4), 'inv_gravel_steps': ('gravel footsteps', 5, 10),
    'inv_arena': ('stadium crowd', 4, 30), 'inv_shield2': ('wooden shield', 6, 4), 'inv_thud': ('wood impact thud', 6, 3),
    'inv_javelin': ('javelin', 6, 4), 'inv_scream': ('male scream', 6, 4), 'inv_roar2': ('man growl', 6, 4), 'inv_lion': ('lion roar', 6, 6),
    'inv_chant': ('crowd chanting', 5, 20), 'inv_cheer': ('applause cheering', 6, 10),
    'cad_tick': ('clock ticking', 6, 12), 'cad_gears': ('clockwork mechanism', 6, 8), 'cad_winding': ('clock winding', 6, 8),
    'cad_chime': ('clock chime', 6, 15), 'cad_bell': ('church bell single', 6, 12), 'cad_ratchet': ('ratchet', 6, 4),
    'cad_spring': ('metal spring', 6, 3), 'cad_click': ('mechanical click', 6, 2), 'cad_steam': ('steam hiss', 6, 4),
    'cad_rewind': ('tape rewind', 6, 4), 'cad_cuckoo': ('cuckoo clock', 6, 10), 'cad_gong': ('grandfather clock strike', 6, 20),
    'cad_metal_scrape': ('metal scrape', 6, 4), 'cad_cog': ('gear rolling metal', 6, 5), 'cad_machine': ('old machine mechanical', 6, 12),
    'cad_creak': ('wood creak', 6, 3), 'cad_crash': ('metal crash debris', 6, 4), 'cad_ice': ('ice crack freeze', 6, 3),
    'cad_swoosh': ('metal swoosh', 6, 2),
    'cyc_thunder': ('thunder clap', 6, 8), 'cyc_thunder_roll': ('thunder rumble', 6, 14), 'cyc_lightning': ('lightning strike', 6, 5),
    'cyc_zap': ('electric zap', 6, 2), 'cyc_wind': ('wind gust', 6, 6), 'cyc_storm': ('storm wind howling', 5, 20),
    'cyc_tornado': ('tornado', 6, 12), 'cyc_hail': ('hail', 6, 12), 'cyc_whoosh': ('whoosh air', 6, 2), 'cyc_rumble': ('stone rumble', 6, 6),
    'cyc_ice': ('ice impact', 6, 3), 'cyc_static': ('electric crackle', 6, 4), 'cyc_rain': ('rain storm', 5, 15),
    'sil_heartbeat': ('heartbeat', 6, 10), 'sil_whisper': ('whisper', 6, 6), 'sil_shush': ('shh shush', 6, 3), 'sil_breath': ('breath exhale', 6, 4),
    'sil_drip': ('cave water drip', 6, 8), 'sil_cave': ('cave ambience', 5, 30), 'sil_stone': ('stone slide', 6, 4), 'sil_stone_hit': ('stone impact', 6, 3),
    'sil_bell': ('bell muffled', 6, 8), 'sil_clap': ('hand clap', 6, 2), 'sil_glass': ('glass resonance', 6, 6), 'sil_cloth': ('cloth rustle', 6, 3),
    'sil_rumble': ('earth rumble', 6, 8), 'sil_crumble': ('rocks crumble', 6, 5),
    # mobs exclusifs de la Mine d'Amethyste (Picassier, Cristalope, Drusier, Lanterneux, Chauvelame)
    'mdj_mine_pickaxe': ('pickaxe stone', 8, 8), 'mdj_mine_pick_hit': ('pickaxe hit rock', 6, 8), 'mdj_mine_mining': ('mining rock', 6, 15),
    'mdj_mine_stone_steps': ('stone footsteps', 6, 15), 'mdj_mine_rubble': ('rubble falling', 6, 12), 'mdj_mine_rock_crack': ('rock crack', 6, 8),
    'mdj_mine_crystal_clink': ('crystal clink', 6, 8), 'mdj_mine_grind': ('stone grinding', 6, 15), 'mdj_mine_cave': ('cave rumble', 5, 30),
    'mdj_mine_growl': ('low growl', 6, 10), 'mdj_mine_swing': ('heavy swing whoosh', 6, 5), 'mdj_mine_chain': ('metal chain rattle', 5, 8),
    'mdj_mine_cri_click': ('insect clicking', 6, 8), 'mdj_mine_cri_beetle': ('beetle', 6, 10), 'mdj_mine_cri_crab': ('crab claws', 5, 10),
    'mdj_mine_cri_marble': ('marble rolling', 6, 10), 'mdj_mine_cri_bowling': ('bowling ball rolling', 5, 10),
    'mdj_mine_cri_shatter': ('glass shatter', 6, 6), 'mdj_mine_cri_scrape': ('glass scrape', 5, 8), 'mdj_mine_cri_shell': ('crunch shell', 5, 6),
    'mdj_mine_dru_spider': ('spider hiss', 5, 6), 'mdj_mine_dru_legs': ('spider legs', 5, 8), 'mdj_mine_dru_shard': ('crystal shard', 6, 5),
    'mdj_mine_lan_lantern': ('lantern creak', 5, 8), 'mdj_mine_lan_fire': ('fire whoosh', 6, 5), 'mdj_mine_lan_flame': ('torch flame', 5, 15),
    'mdj_mine_lan_whisper': ('ghost whisper', 5, 8), 'mdj_mine_lan_glass': ('glass rattle', 5, 6),
    'mdj_mine_chv_bat': ('bat squeak', 6, 8), 'mdj_mine_chv_wings': ('wings flapping', 6, 8), 'mdj_mine_chv_screech': ('screech', 5, 6),
    'mdj_mine_chv_mouse': ('mouse squeak', 6, 6), 'mdj_mine_chv_colony': ('bats cave', 5, 20), 'mdj_mine_chv_wineglass': ('wine glass rub', 5, 10),
    'mdj_mine_chv_knife': ('knife whoosh', 6, 4),
    'mdj_crypte_sword': ('sword whoosh heavy', 6, 4), 'mdj_crypte_sword_stone': ('metal hit stone', 6, 6),
    'mdj_crypte_slab': ('stone drop heavy', 6, 8), 'mdj_crypte_tomb': ('stone sliding', 5, 10), 'mdj_crypte_bash': ('punch impact', 6, 4),
    'mdj_crypte_puff': ('puff', 6, 4), 'mdj_crypte_spray': ('aerosol spray', 5, 6), 'mdj_crypte_squelch': ('squelch', 5, 6),
    'mdj_crypte_drip': ('cave water drip', 5, 15),
    'mdj_crypte_rat': ('rat squeak', 6, 6), 'mdj_crypte_rat_hiss': ('animal hiss', 5, 6), 'mdj_crypte_rats': ('rats', 6, 12),
    'mdj_crypte_scurry': ('scurry', 5, 8), 'mdj_crypte_claws': ('claws scratching', 5, 8), 'mdj_crypte_gnaw': ('gnawing', 5, 10),
    'mdj_crypte_sniff': ('sniffing', 5, 6), 'mdj_crypte_crunch': ('bone crunch', 5, 5),
    # Crypte Gobeline : Chandeleur (goule de cire)
    'mdj_crypte_snuff': ('candle blow out', 4, 6), 'mdj_crypte_blow': ('blowing out', 4, 6),
    'mdj_crypte_ignite': ('fire ignite', 5, 6), 'mdj_crypte_fireburst': ('fire whoosh', 5, 6),
    'mdj_crypte_sizzle': ('sizzle', 6, 6), 'mdj_crypte_crackle': ('candle burning', 8, 6),
    'mdj_crypte_glop': ('goo splat', 4, 6), 'mdj_crypte_ghoul': ('zombie groan', 6, 6),
    'mdj_crypte_moan': ('ghost moan', 8, 6), 'mdj_crypte_shriek': ('creature scream', 4, 6),
    'mdj_crypte_tear': ('flesh tear', 4, 6), 'mdj_crypte_swipe': ('swish', 5, 3),
    'mdj_crypte_fry': ('frying', 6, 8), 'mdj_crypte_hotoil': ('hot oil', 5, 8),
    # Crypte Gobeline : Malletier (malle mimique)
    'mdj_crypte_creak': ('chest creak', 5, 6), 'mdj_crypte_lid': ('chest close', 5, 4),
    'mdj_crypte_coins': ('coins drop', 6, 4), 'mdj_crypte_coinpour': ('coins pouring', 5, 6), 'mdj_crypte_jingle': ('coins jingle', 5, 5),
    'mdj_crypte_bones': ('bones rattle', 5, 5), 'mdj_crypte_slurp': ('slurp', 5, 4), 'mdj_crypte_whip': ('whip', 5, 3),
    'mdj_crypte_growl': ('monster growl', 6, 5), 'mdj_crypte_woodcrash': ('wood crash', 5, 5),
    # Crypte Gobeline : Fossoyeur (goule a pelle)
    'mdj_crypte_dig': ('shovel dig', 6, 4), 'mdj_crypte_dirt': ('dirt throw', 5, 3), 'mdj_crypte_clang': ('shovel hit', 5, 4),
    'mdj_crypte_shovel_scrape': ('shovel scrape', 5, 4), 'mdj_crypte_barefoot': ('barefoot steps', 5, 8), 'mdj_crypte_lantern': ('lantern creak', 5, 6),
    # Galion des Brumes : Noyeur (marin noye au harpon)
    'mdj_galion_wetstep': ('wet footsteps', 5, 8), 'mdj_galion_drip': ('water dripping', 5, 8), 'mdj_galion_splash': ('water splash', 6, 4),
    'mdj_galion_bigsplash': ('big splash', 5, 5), 'mdj_galion_wave': ('wave crash', 6, 8), 'mdj_galion_gurgle': ('gurgle', 6, 5),
    'mdj_galion_drown': ('drowning', 5, 6), 'mdj_galion_spear': ('spear throw', 5, 3), 'mdj_galion_stab': ('stab', 5, 3),
    'mdj_galion_rope': ('rope creak', 5, 5), 'mdj_galion_ropetaut': ('rope pull', 5, 5), 'mdj_galion_woodhit': ('wood impact', 5, 3),
    # Galion des Brumes : Crabesque (bernard-l'ermite dans un baril)
    'mdj_galion_crab': ('crab claws', 5, 6), 'mdj_galion_claw': ('claw snap', 5, 3), 'mdj_galion_crack': ('shell crack', 5, 3),
    'mdj_galion_barrel': ('barrel rolling', 5, 8), 'mdj_galion_barrelhit': ('barrel impact', 5, 4), 'mdj_galion_spin': ('spinning whoosh', 5, 4),
    'mdj_galion_blow': ('blowing bubbles', 5, 6), 'mdj_galion_pop': ('bubble pop', 6, 2), 'mdj_galion_hiss': ('crab hiss', 5, 4),
    'mdj_galion_insect': ('insect clicking', 5, 5),
    'mdj_galion_crabwalk': ('crab walking', 5, 8), 'mdj_galion_lobster': ('lobster', 5, 6), 'mdj_galion_woodroll': ('wooden barrel', 5, 8),
    'mdj_galion_snap': ('snap', 5, 2),
    # Galion des Brumes : Mortier (canonnier spectral)
    'mdj_galion_whistle': ('falling bomb whistle', 5, 6), 'mdj_galion_fuse': ('fuse burning', 5, 6),
    # Galion des Brumes : Goelande (goeland spectral)
    'mdj_galion_gull': ('seagull', 6, 8), 'mdj_galion_gullcall': ('herring gull', 5, 10), 'mdj_galion_gulls': ('seagulls flock', 5, 20),
    'mdj_galion_gust': ('wind gust', 5, 6), 'mdj_galion_bigwings': ('large bird wings flapping', 5, 8), 'mdj_galion_scratch': ('claw scratch', 5, 3),
    'mdj_galion_whoosh': ('fast whoosh', 5, 3), 'mdj_galion_feathers': ('feathers', 5, 5),
    # Galion des Brumes : Brumelin (spectre de brume a la cloche)
    'mdj_galion_bell': ('ship bell', 5, 8), 'mdj_galion_handbell': ('hand bell ring', 5, 6), 'mdj_galion_whisper': ('ghost whisper', 5, 8),
    'mdj_galion_cloth': ('cloth flap', 5, 4), 'mdj_galion_ghostwoosh': ('ghostly whoosh', 5, 4), 'mdj_galion_wail': ('ghost wail', 5, 6),
    # Grotte Mycelienne : Sporgeon (brute champignon, marche sur les poings comme un gorille)
    'mdj_grotte_gorilla': ('gorilla', 6, 12), 'mdj_grotte_chest': ('chest beat', 5, 6), 'mdj_grotte_thump': ('body hit thump', 5, 4),
    'mdj_grotte_ground': ('ground impact dirt', 5, 5), 'mdj_grotte_squelch': ('squelch', 6, 6), 'mdj_grotte_mudstep': ('mud footsteps', 5, 15),
    'mdj_grotte_puff': ('puff air burst', 5, 4), 'mdj_grotte_crumble': ('earth crumble', 5, 10), 'mdj_grotte_roots': ('roots tearing', 5, 8),
    'mdj_grotte_gallop': ('heavy running footsteps', 5, 10), 'mdj_grotte_breath': ('animal breathing heavy', 5, 10),
    'mdj_grotte_pig': ('pig grunt', 6, 8), 'mdj_grotte_boar': ('wild boar', 6, 12), 'mdj_grotte_squeal': ('pig squeal', 5, 6),
    'mdj_grotte_sniff': ('sniffing animal', 5, 6), 'mdj_grotte_dig': ('digging dirt', 5, 8), 'mdj_grotte_hooves': ('hooves trot', 5, 10),
    'mdj_grotte_scream': ('pig scream', 5, 6), 'mdj_grotte_snort': ('pig snort', 5, 6), 'mdj_grotte_trot': ('horse hooves dirt', 5, 10),
    'mdj_grotte_inflate': ('balloon inflate', 5, 8), 'mdj_grotte_deflate': ('balloon deflate', 5, 8), 'mdj_grotte_rubber': ('rubber squeak', 5, 4),
    'mdj_grotte_wheeze': ('wheeze breath', 5, 6), 'mdj_grotte_spit': ('spit', 5, 3), 'mdj_grotte_pop': ('pop cork', 5, 3), 'mdj_grotte_airpuff': ('air puff', 5, 4),
    'mdj_grotte_shiss': ('cat hiss', 5, 4), 'mdj_grotte_click': ('insect clicking', 5, 6), 'mdj_grotte_tap': ('fingernail tapping', 5, 6),
    'mdj_grotte_crunch': ('crunch bite', 5, 3), 'mdj_grotte_sticky': ('slime stretch', 5, 4), 'mdj_grotte_screech': ('insect screech', 5, 6),
    'mdj_grotte_bugwalk': ('insect walking', 5, 8),
    'mdj_grotte_mumble': ('old man mumbling', 6, 8), 'mdj_grotte_groan': ('old man groan', 6, 6), 'mdj_grotte_woodhit': ('wooden stick hit', 5, 3),
    'mdj_grotte_whisper': ('creepy whisper', 5, 8), 'mdj_grotte_creak': ('wood creak', 5, 5), 'mdj_grotte_shuffle': ('shuffling feet', 5, 10),
    'mdj_grotte_staff': ('staff hit ground', 5, 3),
    'mdj_jardins_pot': ('flower pot', 6, 3), 'mdj_jardins_bush': ('bush rustle', 6, 6), 'mdj_jardins_shears': ('garden shears', 6, 4),
    'mdj_jardins_branch': ('branch snap', 5, 3), 'mdj_jardins_leaves': ('leaves whoosh', 5, 5), 'mdj_jardins_tree': ('tree creaking', 5, 8),
    'mdj_jardins_scissors': ('scissors cut', 5, 3),
    'mdj_jardins_whip': ('whip crack', 5, 3), 'mdj_jardins_hiss': ('creature hiss', 5, 4), 'mdj_jardins_rope': ('rope creak', 5, 6),
    'mdj_jardins_dart': ('arrow impact wood', 5, 3), 'mdj_jardins_breathf': ('female breath', 5, 4), 'mdj_jardins_vine': ('foliage rustle', 5, 8),
    'mdj_jardins_dragonfly': ('dragonfly', 5, 8), 'mdj_jardins_buzz': ('insect buzz', 5, 6), 'mdj_jardins_sword': ('sword swing', 5, 3),
    'mdj_jardins_shing': ('sword unsheath', 5, 3), 'mdj_jardins_cicada': ('cicada', 5, 8), 'mdj_jardins_glass': ('glass shatter', 5, 4),
    'mdj_jardins_clink': ('metal clink', 5, 3), 'mdj_jardins_spin': ('blade spinning', 5, 6),
    'mdj_jardins_fountain': ('fountain water', 5, 8),
    'mdj_tombeau_sand': ('sand footsteps', 5, 6), 'mdj_tombeau_dig': ('digging sand', 5, 6), 'mdj_tombeau_roll': ('stone rolling', 5, 6),
    'mdj_tombeau_beetle': ('insect clicking', 5, 6), 'mdj_tombeau_wind': ('strong wind gust', 5, 8), 'mdj_tombeau_pour': ('sand pouring', 5, 6),
    'mdj_tombeau_shell': ('crunch', 5, 3),
    'mdj_tombeau_growl': ('lion growl', 5, 6), 'mdj_tombeau_purr': ('cat purr', 5, 6), 'mdj_tombeau_hiss': ('cat hiss', 5, 4), 'mdj_tombeau_ceramic': ('ceramic break', 5, 4), 'mdj_tombeau_pottery': ('ceramic clink', 5, 3), 'mdj_tombeau_hoe': ('shovel dirt', 5, 4), 'mdj_tombeau_snake': ('snake hiss', 5, 4), 'mdj_tombeau_slither': ('slither', 5, 4), 'mdj_tombeau_hawk': ('hawk scream', 5, 6), 'mdj_tombeau_falcon': ('falcon', 5, 6), 'mdj_tombeau_wings': ('wings flapping', 5, 4), 'mdj_tombeau_eagle': ('eagle cry', 5, 5), 'mdj_tombeau_kestrel': ('kestrel', 5, 6), 'mdj_tombeau_raptor': ('bird of prey', 5, 6), 'mdj_jardins_hose': ('water spray', 5, 6), 'mdj_jardins_geyser': ('water burst', 5, 6),
    'mdj_jardins_stonestep': ('stone golem footsteps', 5, 6), 'mdj_jardins_pour': ('water pouring', 5, 6),
    'mdj_jardins_throw': ('throw whoosh', 5, 2), 'mdj_jardins_witch': ('snake hiss', 5, 4), 'mdj_jardins_sigh': ('woman sigh', 5, 4),
    # Catacombes : Chantre, Gargouillard, Flagellant, Ossecolosse, Encensier
    'mdj_cata_choir': ('ghost choir', 6, 20), 'mdj_cata_gregorian': ('gregorian chant', 5, 30), 'mdj_cata_aah': ('choir aah', 6, 15),
    'mdj_cata_soprano': ('soprano singing', 5, 15), 'mdj_cata_page': ('page turn', 6, 3), 'mdj_cata_book': ('book slam shut', 5, 3),
    # Manoir des Soupirs
    'mdj_manoir_waltz': ('music box waltz', 4, 30), 'mdj_manoir_handbell': ('hand bell ring', 4, 10), 'mdj_manoir_crystal': ('chandelier crystal tinkle', 5, 10),
    'mdj_manoir_cloth': ('dress fabric rustle', 4, 8), 'mdj_manoir_armor': ('plate armor movement', 5, 8), 'mdj_manoir_sword': ('sword swing metal', 4, 5),
    'mdj_manoir_wood': ('old wood creak', 5, 8), 'mdj_manoir_paint': ('wet paint splat', 4, 5), 'mdj_manoir_tray': ('metal tray drop', 4, 6),
    'mdj_manoir_sigh': ('ghost sigh', 5, 6), 'mdj_manoir_cough': ('old man cough clear throat', 4, 5), 'mdj_manoir_heels': ('dress shoes footstep wood', 4, 10),
    'mdj_cata_wail': ('ghost wail', 6, 8), 'mdj_cata_whisper': ('ghost whisper', 5, 8), 'mdj_cata_bell': ('church bell', 5, 15),
    'mdj_cata_stone_grind': ('stone grinding', 6, 6), 'mdj_cata_stone_wings': ('wings flapping', 5, 4), 'mdj_cata_gargoyle': ('monster growl', 6, 6),
    'mdj_cata_chains': ('chains rattle', 6, 6), 'mdj_cata_whip': ('whip crack', 6, 3), 'mdj_cata_bones': ('bones rattle', 6, 5),
    'mdj_cata_bone_crack': ('bone crack', 6, 3), 'mdj_cata_censer': ('censer swing', 5, 8), 'mdj_cata_incense': ('incense burning', 4, 10),
    'mdj_cata_groan': ('zombie groan', 6, 5), 'mdj_cata_inhale': ('deep inhale', 5, 3), 'mdj_cata_soprano2': ('female choir', 5, 30), 'mdj_cata_monk': ('monk chant', 5, 20),
    'mdj_grotte_rustle': ('dry grass rustle', 5, 6), 'mdj_grotte_splat': ('splat wet', 5, 3), 'mdj_grotte_swish': ('stick swish', 5, 3),
    'mdj_labo_slime': ('slime squish', 6, 5), 'mdj_labo_splat': ('splat wet', 6, 3), 'mdj_labo_gurgle': ('gurgle', 6, 6),
    'mdj_labo_bubble': ('bubbling liquid', 5, 15), 'mdj_labo_sizzle': ('acid sizzle', 5, 10), 'mdj_labo_glass': ('glass break', 6, 4),
    'mdj_labo_clink': ('glass bottle clink', 6, 3), 'mdj_labo_rat': ('rat squeak', 6, 5), 'mdj_labo_creature': ('creature groan', 6, 5),
    'mdj_labo_steam': ('steam hiss', 6, 6), 'mdj_labo_metal': ('metal clank', 6, 3), 'mdj_labo_wet_step': ('wet footstep', 6, 3),
    'mdj_sanctuaire_ice_step': ('footstep snow ice', 5, 4),
    'mdj_sanctuaire_armor': ('armor clank', 6, 4),
    'mdj_sanctuaire_sword': ('sword slash', 6, 3),
    'mdj_sanctuaire_whoosh': ('fast whoosh', 6, 3),
    'mdj_sanctuaire_ice_break': ('ice break shatter', 8, 4),
    'mdj_sanctuaire_ice_crack': ('ice cracking', 8, 6),
    'mdj_sanctuaire_grunt': ('male warrior grunt', 6, 3),
    'mdj_sanctuaire_chime': ('magic chime sparkle', 8, 6),
    'mdj_sanctuaire_voice': ('female voice ah', 8, 12),
    'mdj_sanctuaire_spell': ('magic spell cast', 6, 4),
    'mdj_sanctuaire_glass_break': ('glass shatter', 8, 4),
    'mdj_sanctuaire_glass_chink': ('glass clink', 6, 3),
    'mdj_sanctuaire_glass_sing': ('wine glass singing', 6, 8),
    'mdj_sanctuaire_spider': ('creature hiss', 8, 8),
    'mdj_sanctuaire_skitter': ('insect legs', 6, 20),
    'mdj_sanctuaire_spit': ('spit splat', 6, 3),
    'mdj_sanctuaire_bell': ('church bell', 8, 40),
    'mdj_sanctuaire_handbell': ('hand bell ring', 6, 6),
    'mdj_sanctuaire_bell_hit': ('metal bell hit', 6, 4),
    'mdj_sanctuaire_chain': ('chain rattle', 5, 6),
    'mdj_sanctuaire_groan': ('old man groan', 6, 4),
    'mdj_sanctuaire_thud': ('body fall thud', 5, 3),
    'mdj_sanctuaire_wind': ('wind gust', 5, 25),
    'mdj_sanctuaire_freeze': ('freeze ice magic', 8, 5),
    'mdj_sanctuaire_veil': ('cloth flutter', 6, 3),
    'mdj_silence_heartbeat': ('heartbeat', 6, 10),
    'mdj_silence_boom': ('deep boom', 6, 6),
    'mdj_silence_growl': ('monster growl low', 8, 6),
    'mdj_silence_shriek': ('monster shriek', 6, 5),
    'mdj_silence_thud': ('heavy thud', 8, 3),
    'mdj_silence_rock': ('stone impact', 6, 5),
    'mdj_silence_rubble': ('rocks falling', 6, 10),
    'mdj_silence_whisper': ('whisper voice', 8, 8),
    'mdj_silence_wail': ('ghost wail', 8, 8),
    'mdj_silence_breath': ('ghost breath', 6, 6),
    'mdj_silence_cloth': ('cloth whoosh', 6, 3),
    'mdj_silence_lantern': ('lantern metal creak', 6, 8),
    'mdj_silence_chain': ('chain rattle', 8, 6),
    'mdj_silence_glass': ('glass break', 6, 5),
    'mdj_silence_soul': ('soul magic', 8, 6),
    'mdj_silence_chitter': ('insect chitter', 8, 8),
    'mdj_silence_spider': ('spider', 8, 6),
    'mdj_silence_rope': ('rope stretch', 6, 5),
    'mdj_silence_needle': ('knitting needles', 5, 10),
    'mdj_silence_armor': ('armor movement', 8, 4),
    'mdj_silence_sword': ('sword slash', 6, 3),
    'mdj_silence_clang': ('metal clang', 8, 4),
    'mdj_silence_whoosh': ('whoosh', 8, 3),
    'mdj_silence_squeak': ('creature squeal', 6, 4),
    'mdj_citadelle_stone': ('heavy stone impact', 6, 5),
    'mdj_citadelle_grind': ('stone grinding', 6, 8),
    'mdj_citadelle_rubble': ('rocks falling', 6, 10),
    'mdj_citadelle_thud': ('heavy thud', 6, 3),
    'mdj_citadelle_boom': ('deep boom', 6, 6),
    'mdj_citadelle_crystal': ('crystal chime', 8, 8),
    'mdj_citadelle_shatter': ('glass break', 6, 5),
    'mdj_citadelle_growl': ('monster growl low', 6, 6),
    'mdj_citadelle_wood': ('wood creak', 8, 6),
    'mdj_citadelle_crack': ('wood crack break', 8, 4),
    'mdj_citadelle_squelch': ('squelch plant', 6, 4),
    'mdj_citadelle_screech': ('creature screech', 8, 5),
    'mdj_citadelle_buzz': ('insect wings buzz', 6, 10),
    'mdj_citadelle_hiss': ('creature hiss', 6, 5),
    'mdj_citadelle_whoosh': ('magic whoosh', 8, 3),
    'mdj_citadelle_void': ('dark magic', 8, 8),
    'mdj_citadelle_portal': ('portal magic', 6, 8),
    'mdj_citadelle_choir': ('ethereal voice', 8, 8),
    'mdj_citadelle_bell': ('temple bell', 6, 10),
    'mdj_citadelle_cloth': ('cloth whoosh', 6, 3),
    'mdj_citadelle_chitter': ('insect chitter', 8, 8),
    'mdj_citadelle_spider': ('spider', 8, 6),
    'mdj_citadelle_slime': ('slime splat', 6, 4),
    'mdj_tempetes_thunder': ('thunder', 8, 30),
    'mdj_tempetes_crack': ('thunder crack', 6, 15),
    'mdj_tempetes_zap': ('electric zap', 8, 5),
    'mdj_tempetes_spark': ('electric spark', 8, 6),
    'mdj_tempetes_buzz': ('electricity buzz', 6, 12),
    'mdj_tempetes_wind': ('wind gust', 8, 15),
    'mdj_tempetes_rain': ('rain', 5, 60),
    'mdj_tempetes_whoosh': ('whoosh', 8, 3),
    'mdj_tempetes_stone': ('stone impact', 6, 5),
    'mdj_tempetes_rock': ('rocks falling', 6, 10),
    'mdj_tempetes_step': ('stone footstep', 8, 4),
    'mdj_tempetes_imp': ('goblin laugh', 8, 6),
    'mdj_tempetes_squeal': ('creature squeal', 8, 4),
    'mdj_tempetes_growl': ('monster growl', 8, 6),
    'mdj_tempetes_eagle': ('eagle screech', 8, 8),
    'mdj_tempetes_flap': ('wings flap', 8, 8),
    'mdj_tempetes_grunt': ('male grunt', 8, 3),
    'mdj_tempetes_chant': ('male chant', 5, 30),
    'mdj_tempetes_magic': ('magic spell', 8, 5),
    'mdj_tempetes_cloth': ('cloth whoosh', 6, 3),
    'mdj_tempetes_metal': ('metal ring hit', 6, 6),
    'mdj_tempetes_splash': ('water splash', 5, 5),
    'mdj_tempetes_puff': ('air puff', 6, 3),
    'mdj_horloge_gear': ('clockwork gears', 6, 12),
    'mdj_horloge_tick': ('clock ticking', 5, 15),
    'mdj_horloge_chime': ('clock chime', 8, 15),
    'mdj_horloge_cuckoo': ('cuckoo clock', 8, 10),
    'mdj_horloge_clank': ('metal clank', 8, 4),
    'mdj_horloge_slam': ('metal impact heavy', 6, 5),
    'mdj_horloge_creak': ('wood creak', 6, 6),
    'mdj_horloge_break': ('wood break crash', 6, 5),
    'mdj_horloge_wings': ('metal wings flap', 8, 8),
    'mdj_horloge_flap': ('bird wings flap', 6, 6),
    'mdj_horloge_wind': ('winding toy', 8, 10),
    'mdj_horloge_spring': ('spring boing metal', 8, 4),
    'mdj_horloge_musket': ('musket shot', 6, 6),
    'mdj_horloge_sword': ('sword slash', 6, 3),
    'mdj_horloge_whoosh': ('fast whoosh', 6, 3),
    'mdj_horloge_whisper': ('ghost whisper', 6, 8),
    'mdj_horloge_sand': ('sand pouring', 6, 10),
    'mdj_horloge_magic': ('magic spell cast', 6, 4),
    'mdj_horloge_timestop': ('time stop slow down', 6, 8),
    'mdj_horloge_bell': ('church bell', 8, 40),
    'mdj_horloge_step': ('wooden footstep', 5, 4),
    'mdj_horloge_march': ('boots marching step', 5, 6),
    'mdj_horloge_cloth': ('cloth flutter', 6, 3),
    'mdj_horloge_growl': ('monster growl short', 6, 4),
    'mdj_horloge_ting': ('metal ting', 6, 3),
    'mdj_horloge_collapse': ('metal debris falling', 6, 8),
    'mdj_colisee_sand': ('footstep sand', 5, 4),
    'mdj_colisee_grunt': ('male warrior grunt', 6, 3),
    'mdj_colisee_yell': ('male battle yell', 5, 4),
    'mdj_colisee_death': ('male death scream', 5, 5),
    'mdj_colisee_chain': ('chain rattle', 5, 6),
    'mdj_colisee_stab': ('spear stab swing', 5, 4),
    'mdj_colisee_net': ('net throw cloth whoosh', 5, 4),
    'mdj_colisee_whoosh': ('fast whoosh', 5, 3),
    'mdj_colisee_sword': ('sword slash', 6, 3),
    'mdj_colisee_shield': ('shield hit metal', 6, 3),
    'mdj_colisee_armor': ('armor clank', 6, 4),
    'mdj_colisee_slam': ('metal impact heavy', 5, 4),
    'mdj_colisee_lion': ('lion roar', 6, 6),
    'mdj_colisee_growl': ('lion growl', 6, 6),
    'mdj_colisee_claw': ('claw scratch slash', 5, 3),
    'mdj_colisee_thud': ('body fall thud', 5, 3),
    'mdj_colisee_hoof': ('horse hoof gallop', 5, 6),
    'mdj_colisee_neigh': ('horse neigh', 5, 5),
    'mdj_colisee_snort': ('horse snort', 5, 4),
    'mdj_colisee_bow': ('bow arrow shot', 6, 3),
    'mdj_colisee_arrow': ('arrow impact', 6, 3),
    'mdj_colisee_eagle': ('eagle screech', 6, 5),
    'mdj_colisee_wing': ('bird wing flap', 6, 4),
    'mdj_colisee_wind': ('wind gust', 5, 6),
    'mdj_biblio_pageflip': ('page turning', 6, 4),
    'mdj_biblio_pages': ('paper pages flipping fast', 6, 6),
    'mdj_biblio_bookclose': ('book slam shut', 6, 4),
    'mdj_biblio_bookdrop': ('heavy book drop', 6, 4),
    'mdj_biblio_paper': ('paper rustle', 6, 8),
    'mdj_biblio_tear': ('paper tearing', 5, 4),
    'mdj_biblio_magic': ('magic spell cast', 6, 5),
    'mdj_biblio_chime': ('magic chime', 6, 6),
    'mdj_biblio_whisper': ('creepy whisper', 6, 8),
    'mdj_biblio_splat': ('splat wet', 5, 3),
    'mdj_biblio_gurgle': ('gurgle', 5, 6),
    'mdj_biblio_drip': ('liquid drip thick', 5, 6),
    'mdj_biblio_wood': ('wood impact heavy', 6, 4),
    'mdj_biblio_creak': ('wooden creak', 5, 6),
    'mdj_biblio_shelf': ('wooden furniture falling', 5, 6),
    'mdj_biblio_quill': ('quill writing scratch', 6, 10),
    'mdj_biblio_gears': ('clockwork gears', 6, 8),
    'mdj_biblio_metalring': ('metal ring spinning', 5, 6),
    'mdj_biblio_bell': ('small bell ding', 5, 6),
    'mdj_biblio_whoosh': ('fast whoosh', 5, 3),
    'mdj_biblio_shimmer': ('shimmer sparkle', 6, 6),
}


def get(url, tries=6):
    """Requete polie (pause entre les appels ; attente plus longue si le site limite le debit)."""
    for k in range(tries):
        time.sleep(1.0)
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read()
        except Exception as e:
            if k == tries - 1 or getattr(e, 'code', 0) == 404:
                raise
            time.sleep(15 * (k + 1) if getattr(e, 'code', 0) in (403, 429) else 3)


def search(q, n, maxdur):
    """Resultats CC0 (licence relue sur chaque resultat), du plus pertinent au moins pertinent."""
    out, page = [], 1
    while len(out) < n and page <= 2:
        url = 'https://freesound.org/search/?' + urllib.parse.urlencode({'q': q, 'f': 'license:"Creative Commons 0"', 'page': page})
        h = get(url).decode('utf-8', 'replace')
        for blk in h.split('class="bw-search__result"')[1:]:
            if 'title="License: Creative Commons 0"' not in blk:
                continue
            m = re.search(r'<div\s+class="bw-player"(.*?)tabindex', blk, re.S)
            if not m:
                continue
            a = dict(re.findall(r'data-([a-z0-9-]+)="([^"]*)"', m.group(1)))
            if 'mp3' not in a or float(a.get('duration', 99)) > maxdur:
                continue
            out.append({'id': a['sound-id'], 'user': html.unescape(a['username']), 'title': html.unescape(a.get('title', '')),
                        'dur': float(a['duration']), 'mp3': a['mp3'].replace('-lq.mp3', '-hq.mp3')})
            if len(out) >= n:
                break
        page += 1
    return out


def load_meta():
    """meta.json + un fichier par groupe (meta.d/), pour que deux telechargements en parallele ne s'ecrasent pas."""
    p = os.path.join(CACHE, 'meta.json')
    meta = json.load(open(p)) if os.path.exists(p) else {}
    for f in sorted(glob.glob(os.path.join(CACHE, 'meta.d', '*.json'))):
        for k, v in json.load(open(f)).items():
            meta.setdefault(k, v)
    return meta


def save_meta(grp, entries):
    d = os.path.join(CACHE, 'meta.d')
    os.makedirs(d, exist_ok=True)
    tmp = os.path.join(d, grp + '.json.part')
    json.dump(entries, open(tmp, 'w'), indent=1, ensure_ascii=False)
    os.replace(tmp, os.path.join(d, grp + '.json'))


def main(prefixes=()):
    os.makedirs(CACHE, exist_ok=True)
    for grp, (q, n, maxdur) in QUERIES.items():
        if prefixes and not grp.startswith(tuple(prefixes)):
            continue
        d = os.path.join(CACHE, grp)
        if os.path.isdir(d) and len(os.listdir(d)) >= n:
            continue                                              # deja fait
        os.makedirs(d, exist_ok=True)
        try:
            found = search(q, n, maxdur)
        except Exception as e:
            print(grp, 'recherche en echec :', e, flush=True)
            continue

        def dl(s, d=d):
            f = os.path.join(d, s['id'] + '.mp3')
            if not os.path.exists(f):
                data = get(s['mp3'])                              # le CDN limite chaque connexion : on en ouvre plusieurs
                open(f + '.part', 'wb').write(data)
                os.replace(f + '.part', f)
            return s

        entries = {}
        with ThreadPoolExecutor(6) as pool:
            for fut in [pool.submit(dl, s) for s in found]:
                try:
                    s = fut.result()
                except Exception as e:
                    print('  echec', e, flush=True)
                    continue
                entries[s['id']] = {**s, 'group': grp}
        print(grp, len(entries), 'prises', flush=True)
        save_meta(grp, entries)


def used_ids(meta):
    """Prises reellement citees par les recettes (tools/mob_sfx/*.py) : seules celles-ci sont creditees."""
    here = os.path.join(ROOT, 'tools', 'mob_sfx')
    text = ''.join(open(os.path.join(here, f), encoding='utf-8').read() for f in os.listdir(here) if f.endswith('.py'))
    return {i for i in re.findall(r'\b(\d{3,7})\b', text) if i in meta}


def write_credits(meta=None):
    meta = meta if meta is not None else load_meta()
    txt = open(CREDITS, encoding='utf-8').read() if os.path.exists(CREDITS) else ''
    head = '## Prises de terrain Freesound (CC0)'
    before, _, after = txt.partition('\n' + head)
    m = re.search(r'\n## ', after)                       # sections suivantes eventuelles : gardees telles quelles
    tail = after[m.start():] if m else ''
    txt = before.rstrip() + '\n\n' + head + '\n\n'
    txt += 'Licence Creative Commons 0 (domaine public), verifiee sur chaque resultat de recherche. Merci aux auteurs :\n\n'
    ids = used_ids(meta)
    for s in sorted((meta[i] for i in ids), key=lambda s: (s['user'].lower(), int(s['id']))):
        txt += '- « %s » par %s : https://freesound.org/people/%s/sounds/%s/\n' % (s['title'], s['user'], urllib.parse.quote(s['user']), s['id'])
    open(CREDITS, 'w', encoding='utf-8', newline='\n').write(txt + tail)


if __name__ == '__main__':
    if sys.argv[1:2] == ['--credits']:
        write_credits()
    else:
        main(sys.argv[1:])
