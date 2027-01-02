# Embervale Armory

![Seven of the sets](docs/media/hero.gif)

Weapon and armour sets for Enshrouded, a mod for the [Kiln](https://github.com/frostdev-ops/kiln) loader: 35 armour sets for all six zones and the end of the game, more than 60 weapons,
cloaks that move, skirts and charms of real cloth and chain, an Armourer and a Weaponsmith who make it all, the Flameguard Forge that makes the Kindled gear, set bonuses, and a power for every full fighting set.

**Download:** [Embervale Armory on Nexus Mods](https://www.nexusmods.com/enshrouded/mods/584). Version 0.28.0 is a public beta ([CHANGELOG.md](CHANGELOG.md)). The main file has the Springlands; every later zone, **Silk and Steel**, **Bone and Parchment**, **Fey and Mire** and **Ember and Thorn** are optional downloads beside it, all of the same version. Who made what: [CREDITS.md](CREDITS.md). Before you change something: [CONTRIBUTING.md](CONTRIBUTING.md).

**Silk and Steel, the optional pack: nine slimmer sets, for women and men.** It needs the mod. The Dusk Swallow, the Lady of the Unlit Hour and the Ivory Rook are ours, and their sources are here. Swansong, Dawnwing, Rosethorn, Silkweaver, Foxfire and Thistledown,
each with a glider, are the work of **[FrostdevFelup](https://www.nexusmods.com/enshrouded/users/22897544)**. The models and pictures are in the download only. They belong to FrostdevFelup and are **not free to reuse**, and the MIT licence of this repository does not cover them.
So what you build from these sources has 38 sets in one pack: everything but his six. For the download that pack is cut in two, the mod with 35 sets and Silk and Steel.

**Bone and Parchment, the second optional pack: eight gothic sets of bone, parchment and relics**, with weapons, set powers and two gliders. It needs the mod of the same version.

![The eight sets of Bone and Parchment, one after the other](docs/media/bone-and-parchment.gif)

![Parchment Bastion, Ossuary Titan, Banner Colossus and Bone Courier](docs/media/bone-and-parchment-1.jpg)

![Incense Mother, Relic Sharpshooter, Broken Halo and Moth of the Reliquary](docs/media/bone-and-parchment-2.jpg)

**Fey and Mire, the third optional pack: ten whimsical sets of forest and swamp folk**, with weapons, set powers and ten gliders. It needs the mod of the same version.

![The ten sets of Fey and Mire, one after the other](docs/media/fey-and-mire.gif)

![Toad Mistress, Squirrel Scout, Hedgehog Poacher, Moth Girl of the Lamp and Root Colossus](docs/media/fey-and-mire-1.jpg)

![Nettle Berserker, Dead Tree Widow, Forest Butterflies, Cream Butterflies and Spirit of the Four Seasons](docs/media/fey-and-mire-2.jpg)

**Ember and Thorn, the fourth optional pack: five endgame sets**, each with two weapons, a set power and a glider. It needs the mod of the same version.

![The five sets of Ember and Thorn, one after the other](docs/media/ember-and-thorn.gif)

![Pyregate Guardian, Quenchgate Guardian, Blackbriar Sovereign, Slipchain Hound and Emberpost Rider](docs/media/ember-and-thorn.jpg)

![The five gliders of Ember and Thorn](docs/media/ember-and-thorn-gliders.gif)

The sources here are those of 0.26.0. The split into one pack per zone (0.27.0), Bone and Parchment, Fey and Mire, and what is new in 0.28.0 (the Weaponsmith, the settings, Ember and Thorn) are in the downloads; their sources are not in this repository yet.

The mod has two parts:

- a **content pack** (`mods/emf_embervale_armory`): items, recipes, texts, models and textures, written into the game's data by EML when the game starts;
- a **Kiln mod** (`kiln/mods/gear-effects`, C#): set bonuses, set powers, particles, lights and swing trails, and the cloak in the ring slot.

## Folders

| Folder | What is in it |
|---|---|
| `effects/` | The Kiln mod Gear Effects with its tests. [effects/README.md](effects/README.md) |
| `sets/` | The models, one folder a set or trial, and everything that writes the pack |
| `sets/sets_v1/` | The definitions: `gen_pack.py` (weapons, the Armourer), `armour.py`, `zone3.py` to `zone6.py`, `endgame.py`, `pairs.py`, `bonus.py` (bonuses and powers), `balance.py`, `menu.py`, and the fixed GUIDs in `*.json` |
| `sets/kit3/` | What the model scripts share: shapes, painting, cloth, swinging parts |
| `sets/fine/` | The finishing pass: finer surfaces, painting, cloaks, look checks. `settings.json` holds each set's own values |
| `sets/arms_n/` and the other `*_n` | The newest round of weapons and pieces. `_g` gloves, `_t` and `_c` shoes and coats, `_l` trousers, `_h` heads, `_b` boots, `_v2` and `_soft` pieces with cloth |
| `sets/duskswallow/`, `unlithour/`, `ivoryrook/` | Our three sets of Silk and Steel, each with everything of its own: `go.sh` (models and pictures), `make.sh` (game files), `pack.py` (names, texts, recipes, bonus and power), a second chest for the female body, fixed GUIDs in `guids.json` and `pack_guids.json` |
| `sets/pose/` | The body in the game's poses (bow drawn, blow, climbing) and pictures of it without Blender, for the checks |
| `forge/` | The Flameguard Forge: its model, `forge_content.lua` (item, object, recipe) and `kindling.py`, which moves the Kindled recipes to a workshop of its own (the game holds 512 recipes in one workshop) |
| `gliders/` | `glide_mark.lua` hides a cloak in flight; the poses of a gliding player, and two export mods for them |
| `flameguard/` | The first set and the script of the pack that all others are added to (`embervale_armory.lua`, `.json`) |
| `release/` | From the pack to the download: binary files, levels of detail, smaller textures, the zip. `sw.env` says which finished pieces go in |
| `content/lib/` | `emf_content.lua`, the helper for new items, by the EMF contributors (MIT) |
| `tools/`, `clothtest/`, `fit/` | Export mods and scripts that read the game's own data, cloth cooking, fitting shapes |
| `dresser/` | A test mod that dresses and turns the player by console command, and scripts that take pictures with it |
| `media/` | Scripts for the film and the page's pictures |
| `docs/media/` | The moving pictures of the mod's page |

The folders of `sets/` keep their short names, because the scripts find each other by them.

## Requirements

- Your own copy of Enshrouded (made with build 1326332) and Kiln (0.2.0-dev.33.30 or later; tested in the game up to 33.42; blocks and parries need 33.42)
- Blender 5.2, Python 3.13 with Pillow, numpy, scipy and numba (for the scripts that Blender does not run; `pip install --target work/py numpy scipy numba` puts them where the scripts look), OpenCV for one icon
- .NET SDK 10, Lua 5.4 (`gen_pack.py` counts the recipes with it), LuaJIT, Git Bash on Windows (the shell scripts use `cygpath` and `mklink`)
- EMF's model tools (`tools/models` of the EMF repository: `make_mod.py`, `encode.py`, `rendermodel.py`, `gltf_in.py`, `blender/*.py`), in a version whose `make_mod.py` knows cloth records, own chains and
  float emissive maps, and EML's `emm.exe` 0.2.0
- For the release steps: node with `meshoptimizer`, and `rdo.exe` built from `release/rdo.cpp` with [bc7enc_rdo](https://github.com/richgel999/bc7enc_rdo), both under `work/lod`

Where all this lies is set by environment variables. They are listed with their defaults in [gear_paths.py](gear_paths.py); `settings.sh` is the same for the shell. Without any, everything goes to `work/`, which git ignores.

## What you must add yourself

This repository holds sources only. Two things are missing on purpose:

**1. Files from the game.** They belong to Keen Games. Export them from your own copy; the mods in `tools/` do that on a copy of the game's data (`tools/run_export.sh <mod folder> <output folder>`), never in the game's folder.

| Needed | For | Made with |
|---|---|---|
| `export_2026-12-22/`, `export_2026-12-22_t1/`, `export_2026-12-23_armor/`: `models/<name>.json`, `.hierarchy.json`, `.render.bin`, `items/` | skeletons and the records our models are written over (`armor_w_ear_tank_01_*`, `wpn_sword_01`, `wpn_bow_01`, `wpn_staff_01`, `wpn_wand_01`) | `tools/gear_dump` (names in `SAMPLES`) |
| `export_chain/models/`: `wpn_dagger_t7_common_01`, `wpn_dagger_t7_epic_02_chain` | weapons with swinging parts | `tools/gear_dump` |
| `export_chain2/chains/` | the chain records | `tools/chain_probe` |
| `export_perks/perk_names.tsv` (GUID, tab, name) | `gen_pack.py`, `check_balance.py` | from the output of `tools/perk_probe` |
| `export_rare/items_all.tsv`, `export_recipes/recipes.csv`, `export_nwk/` | `check_balance.py` | `tools/rare_probe`, `tools/recipe_dump`, `tools/nwk_probe` |
| `flameguard/armour/game_<chest, feet, hands, head, legs>.glb`, `fit/game_wpn_<bow, staff, wand, sword>_01.glb` | the body to model on, the joints to bind to | the exports, turned into glb with EMF's model tools |
| `gliders/export/`, `gliders/export_player/` | the player's skeleton and clips while gliding, for the poses | `gliders/glider_dump`, `gliders/glide_clips` |
| `clothtest/cape_dump/` | the cloth recipe (`make_clothtest.py`) | `tools/gear_dump` |

The date in a folder's name is part of the paths in the scripts, keep it.

**2. The finished models and textures** (glb, png, npy), about 4 GB, and 9.5 GB more of glow maps as plain numbers. The scripts make them again, except the Meshy models, which cannot be made twice the same.

## Building, in order

Run everything from the repository's root in Git Bash. `<set>` is a folder in `sets/`, `<piece>` is helm, hood, hat, chest, hands, feet, legs or a weapon.

1. **Models.** Shape, then paint, then the cloak. The first line of each script says what it takes.
   ```
   . ./settings.sh
   $GEAR_BLENDER -b --factory-startup --python sets/regent_v2/make.py -- chest
   PYTHONPATH=$GEAR_WORK/py python sets/regent_v2/tex.py chest
   bash sets/kit3/set.sh regent helm                                # the cloak, and a picture of the whole figure
   ```
   The sets of the first two zones have scripts of their own (`make_chest.py`, `make_limbs.py`, `fit.sh`, `two_sets/`). The `*_n` scripts of bonepicker, mothoracle, silverhart, snowdrift, tuskreaver and wolfskin
   work in `$GEAR_WORK/scratch/round_n/fur`: copy the folder's files there first.
   The three sets of Silk and Steel and the forge have scripts for both steps:
   ```
   bash sets/ivoryrook/go.sh helm tex make fine paint               # every piece; the first lines of go.sh and make.sh name the steps
   bash sets/ivoryrook/make.sh levels soft icons
   bash forge/make.sh all pictures glb levels icon
   python forge/turn.py work/forge/work/forge.glb work/forge/work/forge_turned.glb
   ```
2. **Finishing and textures.**
   ```
   bash sets/fine/batch.sh "helm chest hands feet legs" regent     # finer surface and paint -> sets/regent_f
   bash sets/fine/cloaks.sh regent
   bash sets/fine/build.sh regent                                   # texture levels, cloth, bag pictures
   bash sets/fine/build_weapons.sh
   ```
3. **The pack.** `release/sw.env` switches the finished pieces on; without it `gen_pack.py` writes the plain pack of 0.23.4. `GEAR_VERSION` in it adds the forge from 0.25.0 on, the forge's own workshop and our three sets of Silk and Steel from 0.26.0 on.
   ```
   . release/sw.env
   bash sets/sets_v1/build.sh --no-icons                            # sets_v1.json, sets_v1_content.lua, mod/
   python sets/sets_v1/check_balance.py
   bash sets/sets_v1/stage_check.sh                                 # applies it to a copy of the game's data and reads it back
   ```
4. **The effects.** `KILN_HOST` is the folder with `Kiln.Api.dll`: `kiln/host` of an unpacked `kiln-runtime` zip, or of an installed game.
   ```
   python -I effects/glimmer.py <a clone of GlimmerFX>              # the pictures and shaders of the set powers
   (cd effects && dotnet build -c Release)                          # -> effects/dist/gear-effects
   (cd effects/tests && dotnet run -c Release)                      # one test fails until glimmer.py has run
   ```
5. **The download.**
   ```
   bash release/compact.sh                                          # -> release/mod
   cp -r release/mod release/soft_mod
   python release/lods.py release/soft_mod release/soft_mod all
   python release/glow.py release/soft_mod                          # settings.txt: glow of armour and weapons on or off
   python release/textures_check.py release/soft_mod
   python release/make_zip.py soft_mod release                      # -> release/embervale-armory-<version>.zip
   ```
   To change a few pieces in an unpacked pack: `release/swap.py`, `release/swap_fine.sh`. A finished set or the forge into a pack that is built already: `sets/<set>/add_to_pack.py`, `release/add_prop.py`. Whether two versions give the game the same: `release/versus.lua`, `release/versus_files.py`.
   Chests one can look into with a raised arm: `release/armhole_check.py` finds them, `release/armhole_mend.py` closes them. The small download is a copy that goes through `lods.py`, `small_normals.py`, `rdo.py` and `small_albedo.py`.

GUIDs are fixed for ever: a saved game knows an item by its GUID. Never change or reuse one, and keep the `*guids.json`, `kindled.json` files.

## Licence

MIT, see [LICENSE](LICENSE). It does not cover the six sets by FrostdevFelup in the download. Other people's parts keep their own licence: `content/lib/LICENSE-EMF.txt`, `effects/vfx/LICENSE-GlimmerFX.txt`. Enshrouded is a game by Keen Games; this mod is not made or supported by them.
