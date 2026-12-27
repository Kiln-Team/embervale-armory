# Embervale Armory

![Seven of the sets](docs/media/hero.gif)

Weapon and armour sets for Enshrouded, a mod for the [Kiln](https://github.com/frostdev-ops/kiln) loader: 35 armour sets for all six zones and the end of the game, more than 60 weapons,
cloaks that move, skirts and charms of real cloth and chain, an Armourer who makes it all, set bonuses, and a power for every full fighting set.

**Download:** [Embervale Armory on Nexus Mods](https://www.nexusmods.com/enshrouded/mods/584). Version 0.24.0 is a public beta ([CHANGELOG.md](CHANGELOG.md)). Who made what: [CREDITS.md](CREDITS.md). Before you change something: [CONTRIBUTING.md](CONTRIBUTING.md).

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
| `flameguard/` | The first set and the script of the pack that all others are added to (`embervale_armory.lua`, `.json`) |
| `release/` | From the pack to the download: binary files, levels of detail, smaller textures, the zip. `sw.env` says which finished pieces go in |
| `content/lib/` | `emf_content.lua`, the helper for new items, by the EMF contributors (MIT) |
| `tools/`, `clothtest/`, `fit/` | Export mods and scripts that read the game's own data, cloth cooking, fitting shapes |
| `dresser/` | A test mod that dresses and turns the player by console command, and scripts that take pictures with it |
| `media/` | Scripts for the film and the page's pictures |
| `docs/media/` | The moving pictures of the mod's page |

The folders of `sets/` keep their short names, because the scripts find each other by them.

## Requirements

- Your own copy of Enshrouded (made with build 1326332) and Kiln (0.2.0-dev.33.30 or later; tested in the game up to 33.39)
- Blender 5.2, Python 3.13 with Pillow, numpy, scipy and numba (for the scripts that Blender does not run; `pip install --target work/py numpy scipy numba` puts them where the scripts look), OpenCV for one icon
- .NET SDK 10, LuaJIT, Git Bash on Windows (the shell scripts use `cygpath` and `mklink`)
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
2. **Finishing and textures.**
   ```
   bash sets/fine/batch.sh "helm chest hands feet legs" regent     # finer surface and paint -> sets/regent_f
   bash sets/fine/cloaks.sh regent
   bash sets/fine/build.sh regent                                   # texture levels, cloth, bag pictures
   bash sets/fine/build_weapons.sh
   ```
3. **The pack.** `release/sw.env` switches the finished pieces on; without it `gen_pack.py` writes the plain pack of 0.23.4.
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
   python release/textures_check.py release/soft_mod
   python release/make_zip.py soft_mod release                      # -> release/embervale-armory-0.24.0.zip
   ```
   To change a few pieces in an unpacked pack: `release/swap.py`, `release/swap_fine.sh`. The small download is a copy that goes through `lods.py`, `small_normals.py`, `rdo.py` and `small_albedo.py`.

GUIDs are fixed for ever: a saved game knows an item by its GUID. Never change or reuse one, and keep the `*guids.json`, `kindled.json` files.

## Licence

MIT, see [LICENSE](LICENSE). Other people's parts keep their own licence: `content/lib/LICENSE-EMF.txt`, `effects/vfx/LICENSE-GlimmerFX.txt`. Enshrouded is a game by Keen Games; this mod is not made or supported by them.
