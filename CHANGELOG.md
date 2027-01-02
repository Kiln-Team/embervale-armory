# Changelog

## 0.28.0, public beta (2027-01-02)

- Update the main file and every optional pack you use together: packs of 0.27 and 0.28 do not mix. The gear you have stays as it is.
- New: Torvald Quenchhand, the Weaponsmith. He makes the weapons and shields of every set. Edda, the Armourer, makes armour, cloaks and gliders. The Blacksmith writes his summons: 1 Keeper's Ember, 10 metal scraps, 4 wood logs. Kindled versions are still made at the Flameguard Forge.
- New optional pack Ember and Thorn: Pyregate Guardian, Quenchgate Guardian, Blackbriar Sovereign, Slipchain Hound and Emberpost Rider, each with two weapons, a set power and a glider.
- New settings for the host or the server (Kiln's menu, Settings, Gear Effects): where sets are made and found (each in its own zone, all in one zone, or from the start at your character's level for simple materials), for all sets or for one pack.
- New settings for the strength of armour, weapons, set bonuses and set powers, each from 10 to 1000 percent.
- One effects mod for all packs, in the main file: the order in which you unzip the packs no longer matters.

## Fey and Mire 0.27.0, public beta, a new optional pack (2027-01-02)

A download of its own (`mods/emf_embervale_fey_and_mire`): ten whimsical sets of forest and swamp folk, for women and men. It needs Embervale Armory 0.27.0 or newer and brings a newer effects mod (0.27.2), which knows Bone and Parchment too: unzip Fey and Mire last. All other files stay as they are.

- Ten sets, each with a power, a weapon and a glider of its own: Toad Mistress and Spirit of the Four Seasons (staffs), Cream Butterflies (wand), Squirrel Scout and Hedgehog Poacher (bows), Moth Girl of the Lamp (rapier), Forest Butterflies (a pair of blades), Root Colossus (hammer), Nettle Berserker (greatsword) and Dead Tree Widow (scythe)
- Not tested yet with several players or on a dedicated server

## Bone and Parchment 0.27.1, public beta (2027-01-02)

Only this pack is new, all other files stay at 0.27.0.

- Fixed: Silk and Steel and Bone and Parchment clashed. With both installed, one of them did not load and its sets were missing at the Armourer

## Bone and Parchment 0.27.0, public beta, a new optional pack (2026-12-31)

A download of its own (`mods/emf_embervale_bone_and_parchment`): eight gothic sets of bone, parchment and relics, for women and men. It needs Embervale Armory 0.27.0 or newer and brings a newer effects mod (0.27.1).

- Eight sets, each with a power and a weapon of its own: Parchment Bastion and Ossuary Titan (tanks, both with a shield), Banner Colossus, Broken Halo and Moth of the Reliquary (two hands), Bone Courier (a pair of daggers), Incense Mother (healer, wand) and Relic Sharpshooter (archer, bow)
- Two gliders, Parchment Sails and Parchment Kite
- Not tested yet with several players or on a dedicated server

## 0.27.0, public beta (2026-12-30)

The sets after the Springlands are optional packs now, one per zone; the main file is about a quarter of its old size. **Updating from 0.26:** install the pack of every zone you have pieces from before you start the game, or those pieces are gone for good.

- Enemies sometimes leave a piece of one of our sets, near their own level and with a rarity of its own, up to Legendary. The host sets how often: `setDropChance` in `kiln/config/gear-effects-server.json`, 0 switches it off
- Pieces you craft keep the rarity their recipe shows
- Timeworn pieces from scavengers have a rarity of their own: mostly Common, some Uncommon, a few Rare

Fixed:

- With many mods the game could stop before the menu (too many texture shapes, Kiln issue 524)
- See-through holes in the fur on top of the Glacierheart chest's shoulders

## 0.26.0, public beta, with the optional pack Silk and Steel (2026-12-29)

**Silk and Steel**, a download of its own (`mods/emf_embervale_silk_and_steel`): nine slimmer sets, for women and men. It needs this version of the mod or a newer one.

- Three sets for the end of the game, each with a cloak, a weapon and a power: Dusk Swallow (light, with the rapier Small Talk), Lady of the Unlit Hour (caster, with the staff Five to Twelve) and Ivory Rook (tank, with the sword Check, Please and the shield Light in the Window)
- Six sets by [FrostdevFelup](https://www.nexusmods.com/enshrouded/users/22897544), each with a glider and a power: Swansong, Dawnwing, Rosethorn, Silkweaver, Foxfire and Thistledown

New in the mod, which keeps its 35 sets:

- The Flameguard Forge, a workshop for the base. Kindled gear is made there now, no longer at the Armourer; she makes the forge, at the top of her Springlands list. Gear that is there already stays as it is
- Shields spark when they block and flash when they parry, other weapons of the mod too, and a blocked hit counts for the powers that wait for being hit. Kiln tells of blocks and parries from 0.2.0-dev.33.42 on; with an older one this part is silent and the rest works
- A worn cloak is hidden while its player glides; `/gearfx cloak off` hides it all the time and keeps its bonus
- Glow of armour and weapons can be switched off, each on its own, in `mods/emf_embervale_armory/settings.txt`

Fixed:

- Twelve chests are closed under the arms, where one could look inside with a raised arm or a drawn bow, the moth on the Lantern-Moth Oracle's belly lies closer to the body, and the shield Wingcase has a proper inner side
- A killing blow counts for the powers of every fourth or fifth hit (Greenwood Stalker, Wolfskin Berserker, Sunlily Augur, Bonepicker, Sunscale Viper)
- The flames of the wands High Noon and Touch Nothing sit where they belong

## 0.24.0, public beta (2026-12-27)

- 35 armour sets: five for each zone (the Springlands six, with the Flameguard) and four two-role sets for the end of the game; more than 60 weapons, eight pairs, three thrown items
- Finer surfaces and pictures on all armour and weapons; the Flameguard's armour and weapons are new models
- Skirts, coat tails and aprons are cloth, charms and lanterns hang on their own cords
- A power for every full fighting set, besides the bonuses for three and five pieces; the host can switch both off
- The Armourer's list is sorted by zone and by set
- The cloak's clasp moves to the first ring slot by itself, as long as one backpack slot is free

## 0.23.4 (not released)

- The last version before the finishing pass
