Embervale Armory: weapon and armour sets for every zone of Enshrouded
Version 0.26.0, public beta. Back up your world before you try it.

Below the settings: how to start, every set with its weapons, every set power, and the details.

You need Kiln (a mod loader for Enshrouded), 0.2.0-dev.33.30 or newer.
Shields spark on a block and flash on a parry only with 0.2.0-dev.33.42 or newer where the world runs
(your game, your host's or the server).

Install
  1. Close the game.
  2. Unpack this zip into the game folder, the one with enshrouded.exe. You then have
       mods\emf_embervale_armory
       kiln\mods\gear-effects
  3. Start the game. The first start takes a few minutes longer, because Kiln builds the new items in.
  Have about 6 GB of free space: 2.5 GB for the mod and about as much again for what Kiln builds from it.

Dedicated server
  Unpack it into the server's folder in the same way. Every player needs the mod, too.

Settings
  Effects:      /gearfx strength subtle, normal or flashy; /gearfx off and /gearfx on
  Glow:         mods\emf_embervale_armory\settings.txt, "armour glow" and "weapons glow", each on or off. Start the game
                again afterwards; that start takes a few minutes. Only you see the change.
  Cloak:        /gearfx cloak off hides your cloak for everybody and keeps its bonus; /gearfx cloak on shows it again
  Set bonuses:  kiln\config\gear-effects-server.json, "setBonuses": true or false (the world's host decides)
  Set powers:   the same file, "setPowers": true or false. /gearfx power says what your full set does and whether it is ready.

The Armourer's menu
  A recipe appears once you have had at least one of its materials, as with the game's own recipes.
  So the later zones' work clothes show up when you get there.

Cloaks
  The clasp goes into a ring slot. Keep one backpack slot free: the mod moves the clasp to the first ring slot,
  where the game draws it, or to the second one when you hide your cloak.
  While you glide the cloak is hidden; it comes back when you land.

Remove
  Copy your save first. Once you play without the mod, its items are gone for good,
  also after you install it again.
  Then delete the two folders above.

Thanks
  James (Felup) made Swansong, Dawnwing, Rosethorn, Silkweaver, Foxfire and Thistledown with their gliders, for this mod.
  The models and pictures of these six are his: please do not take them out or use them elsewhere.
  The set powers use effects from GlimmerFX by Frostdev (MIT licence, github.com/frostdev-ops/glimmerfx).
  The licence text is in kiln\mods\gear-effects\vfx\LICENSE-GlimmerFX.txt.


HOW TO START
------------

  1. Scavenger, Vukah, Drak and Ancient Construct fighters carry Keeper's Embers (about 1 in 5), and most heavies
     always have one. Scavengers also drop Flameguard weapons called Timeworn now and then (about 1 in 20).
  2. With an Ember, the Blacksmith can write the summons for the Armourer: 1 Ember, 10 metal scraps, 4 cloth. If you
     already carry a Summoning Staff, she is in its list as soon as you have found an Ember.
  3. Place her in your base and open the Flameguard Armoury. Every set is made there, sorted by zone and by set.
  4. To make a piece stronger, build the Flameguard Forge: first in her Springlands list, 20 Stone, 12 Metal Scraps, 8
     Wood Logs and 10 Charcoal. All Kindled versions are made there, and only there.


THE SETS AND THEIR WEAPONS
--------------------------

The Springlands, level 8
  - Flameguard (tank, the Armourer's own): Warden's Roundshield, Keeper's Falchion, Ashen Sickle, Cinder Star (morning
     star), Flamekeeper's Flail, Pyre Scythe (two hands), Delver's War Pick (two hands), Kindling Bow
  - Noon Lion (tank): Zenith Sun (shield), Zenith Talon (war pick, two hands), Armillary Sun (mace, two hands)
  - Greenwood Stalker (ranger): Heartwood Stag (bow), Thornmother Claw (sickle), Antler Hatchet (one-hand axe)
  - Sporecap Seer (caster): Veiled Lady (staff), Spore Vial (wand), Gill Hook (knife)
  - Wolfskin Berserker (close combat): Howler Axe, Fang-Back Falchion, Caged Ember (flail), Twin Howler Greataxe
  - Harvest Warden (farming)

The Revelwood, level 13
  - Amberback Bulwark (tank): Wingcase (shield), Resin Knock (hammer)
  - Indigo Fen Stalker (ranger): Reedsong (bow), Fen Fang (knife)
  - Lantern-Moth Oracle (caster): Lamp in the Reeds (staff), Cocoon (wand)
  - Tuskreaver (close combat): Twin Tusk (great axe), Gristle (cleaver)
  - Copper Warden (farming)

Nomad Highlands, level 18
  - Stonecoil Sentinel (tank): The Old Sea (shield), Caged Heart (mace)
  - Dunewalker (ranger): Far Horizon (bow), Sandbite (knife)
  - Sunlily Augur (caster): Noonflower (staff), First Light (wand)
  - Bonepicker (close combat): Carrion Wing (glaive, two hands), Last Rites (sword)
  - Steppe Warden (farming)

Kindlewastes, level 23
  - Emberforged Bastion (tank): Furnace Door (shield), Last Shift (hammer)
  - Sunscale Viper (ranger): Of Two Minds (bow), Milk Tooth (knife)
  - Lapis Stargazer (caster): Orrery (staff), Fallen Star (wand)
  - Dunesting Reaver (close combat): The Long Summer (two hands), The Other Hand (sword)
  - Oasis Warden (farming)

Albaneve Summits, level 33
  - Glacierheart Warden (tank): Something Below (shield), First Frost (mace)
  - Silverhart Strider (ranger): Twelve Tines (bow), Silverleaf (knife)
  - Aurora Cantor (caster): Evensong (staff), Perfect Pitch (wand)
  - Nightglass Headsman (close combat): Last Word (great axe), Seven Years (sword)
  - Snowdrift Warden (farming)

Veilwater Basin, level 43
  - Drowned Regent (tank): Shut the Door (shield), Hold Fast (mace)
  - Glasswing Skirmisher (ranger): Mayfly Season (bow), Darning Needle (knife)
  - Moonjelly Tidesinger (caster): Slow Moon (staff), Touch Nothing (wand)
  - Lanternjaw Reaver (close combat): Long Meal (two hands), Landlubber (sword)
  - Lilypad Warden (farming)

For the end of the journey, level 47 (Kindled: level 50, and 55 with all five upgrades): two roles in one set
  - Eclipse Duelist (sword and spell): Four Minutes (sword), High Noon (wand)
  - Kintsugi Saint (shield and healing): Still a Plate (shield), Second Ringing (mace)
  - Springjaw Trapper (blades and traps): Snap Decision (blade), Back Away Slowly (thrown trap)
  - Stormcrown Warden (bow and staff): Count to Three (bow), Highest Point (staff)

Silk and Steel: nine slimmer sets, for women and men, level 47 (Kindled: level 50, and 55 with all five upgrades)
  - Dusk Swallow (close combat): Small Talk (rapier)
  - Lady of the Unlit Hour (caster): Five to Twelve (staff)
  - Ivory Rook (tank): Check, Please (sword), Light in the Window (shield)

And six by James (Felup), each with a glider of its own:
  - Swansong (healer): Swansong Wings
  - Dawnwing (shield and spell): Dawnwing Glider
  - Rosethorn (duelist): Rosethorn Glider
  - Silkweaver (caster): Silkweaver Glider
  - Foxfire (blade and spell): Foxfire Glider
  - Thistledown (archer in plate): Thistledown Glider

All nine fit women and men. Where a body needs a shape of its own, the piece has one for each. The capes of Dawnwing,
Rosethorn, Silkweaver and Thistledown belong to the chest piece: they need no ring slot and stay on while you glide.


SET POWERS
----------

Every full fighting set has a power of its own

Three armour pieces of a set give a bonus; five give a second one and a power. The host can switch both off.
  - Flameguard: Altar Fire: being hit deals 16 damage to the attacker (every 4 s).
  - Noon Lion: Noon Roar: being hit deals 14 damage to up to 6 enemies within 5 m (every 8 s).
  - Greenwood Stalker: Second Wind: every fourth hit restores 10 stamina.
  - Wolfskin Berserker: Red Muzzle: every fourth hit restores 2% health.
  - Sporecap Seer: Spore Bloom: slaying an enemy deals 14 damage to up to 6 other enemies within 4 m.
  - Indigo Fen Stalker: Skipping Stone: a critical hit deals 17 damage to the target (every 2 s).
  - Lantern-Moth Oracle: Moth Light: slaying an enemy restores 20 mana.
  - Tuskreaver: Tusk Quake: slaying an enemy deals 28 damage to up to 6 other enemies within 4 m.
  - Amberback Bulwark: Amber Shell: falling below 35% health restores 35% health (every 90 s).
  - Stonecoil Sentinel: Coiled Stone: being hit deals 30 damage to the attacker (every 3 s).
  - Bonepicker: Marrow Strike: every fifth hit deals 38 damage to the target.
  - Sunlily Augur: Shared Sun: every fifth hit restores 3% health to you and friends within 15 m (every 4 s).
  - Dunewalker: Desert Stride: a critical hit restores 15 stamina (every 2 s).
  - Emberforged Bastion: Forge Burst: being hit deals 57 damage to up to 8 enemies within 5 m (every 10 s).
  - Dunesting Reaver: Sting in the Tail: a critical hit deals 36 damage to the target (every 2 s).
  - Lapis Stargazer: Falling Star: a critical hit deals 52 damage to the target (every 3 s).
  - Sunscale Viper: Viper Bite: every fourth hit deals 36 damage to the target.
  - Glacierheart Warden: Frozen Heart: falling below 35% health deals 85 damage to up to 8 enemies within 6 m and
     restores 25% health (every 90 s).
  - Nightglass Headsman: Final Cut: hitting an enemy below 20% health deals 128 damage to the target (every 3 s).
  - Aurora Cantor: Vespers: a critical hit restores 12 mana to you and friends within 15 m (every 4 s).
  - Silverhart Strider: Hart's Grace: a critical hit restores 3% health (every 4 s).
  - Drowned Regent: Tidal Mercy: being hit restores 3% health to you and friends within 15 m (every 8 s).
  - Lanternjaw Reaver: Deep Hunger: hitting an enemy below 20% health restores 5% health and 20 stamina (every 4 s).
  - Moonjelly Tidesinger: Jelly Spark: every fifth hit deals 75 damage to up to 3 other enemies within 8 m.
  - Glasswing Skirmisher: Splinter: a critical hit deals 62 damage to up to 3 other enemies within 6 m (every 2 s).
  - Eclipse Duelist: Both Halves: a critical hit deals 100 damage to the target and restores 15 mana (every 3 s).
  - Kintsugi Saint: Golden Seam: a killing blow leaves you standing with 35% health, safe for 2 s (every 5 min).
  - Springjaw Trapper: Chain Trap: slaying an enemy deals 175 damage to up to 8 other enemies within 6 m (every 2 s).
  - Stormcrown Warden: Crown Lightning: a critical hit deals 100 damage to up to 4 other enemies within 10 m (every 3
     s).
  - Dusk Swallow: Not Yet Summer: slaying an enemy restores 4% health and 25 stamina (every 2 s).
  - Lady of the Unlit Hour: Lights Out: hitting an enemy below 20% health deals 112 damage to the target and restores
     20 mana (every 4 s).
  - Ivory Rook: Castling: being hit restores 2% health and 25 stamina (every 5 s).
  - Swansong: Swan Song: falling below 35% health restores 25% health to you and friends within 15 m (every 90 s).
  - Dawnwing: Daybreak: every third hit you block restores 2% health and 15 stamina to you and friends within 12 m
     (every 6 s).
  - Rosethorn: First Blood: every third hit deals 50 damage to the target and restores 1% health (every 3 s).
  - Silkweaver: Eight Legs: every fourth hit deals 38 damage to up to 5 other enemies within 8 m and restores 10 mana
     (every 3 s).
  - Foxfire: Nine Tails: a critical hit deals 50 damage to up to 3 other enemies within 6 m and restores 15 stamina
     (every 3 s).
  - Thistledown: Gone to Seed: slaying an enemy restores 3% health and 15 mana to you and friends within 15 m (every 3
     s).


THE DETAILS
-----------

  - Cloaks that move with you, nearly every one with a picture of its own: a black sun, porcelain mended with gold,
     folded dragonfly wings. The clasp is worn in a ring slot, so a cloak takes the place of a ring. Either slot will
     do: the mod moves the clasp to the first one, where the game draws it, as long as one backpack slot is free.
  - Moving clothes: skirts, coat tails and aprons are real cloth and swing when you walk, and charms, bells and
     lanterns hang on their own cords.
  - Pairs: eight of them, one weapon in each hand, from the Howler Axes to the Springjaw's Upper and Lower. A pair
     costs one Ember, like a single weapon.
  - Thrown: Antler Throwing Hatchets; Strangler Seeds, which burst into thorny roots; and Back Away Slowly, a spring
     trap full of coals.
  - Shields spark when they stop a hit and flash when they parry one, each in its own colours, and so do our weapons
     when you guard with them. A blocked hit also counts as being hit for a set's power. This needs Kiln
     0.2.0-dev.33.42 or newer where the world runs; with an older one everything else works.
  - Kindled versions: a finished weapon or armour piece, a Keeper's Ember and a Shroud Core make its Kindled version:
     Epic, three levels higher, and it glows brighter. The endgame's Kindled pieces are Legendary, level 50, and reach
     level 55 when fully upgraded. The finished piece is used up. Not for cloaks, work clothes and thrown items.
  - Work clothes give more wood, stone and metal damage with your tools for as long as you wear them, and protect
     about half as well as armour: from 6 % for each Harvest Warden piece up to 16 % for each Lilypad Warden piece.
  - Set bonuses: 3 worn armour pieces of a set give one bonus, 5 give two, from +30 health at the start to +10 %
     damage in the last zone; the two-role sets give one for each role, such as +8 % melee and +8 % magic damage. The
     host can switch them off.
  - Effects: embers, spores, fireflies, swing trails and the flash of a set's power. Set them to subtle, normal or
     flashy, or turn them off.
