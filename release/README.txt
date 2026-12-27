Embervale Armory: weapon and armour sets for every zone of Enshrouded

You need Kiln (a mod loader for Enshrouded) in the game. Tested with Kiln 0.2.0-dev.33.30, 33.31, 33.33, 33.34 and 33.36.

Install
  1. Close the game.
  2. Unpack this zip into the game folder, the one with enshrouded.exe. You then have
       mods\emf_embervale_armory
       kiln\mods\gear-effects
  3. Start the game. The first start takes a few minutes longer, because Kiln builds the new items in.
  Have about 4 GB of free space: 1.9 GB for the mod and 1.6 GB for what Kiln builds from it.

Dedicated server
  Unpack it into the server's folder in the same way. Every player needs the mod, too.

Settings
  Effects:      /gearfx strength subtle, normal or flashy; /gearfx off and /gearfx on
  Set bonuses:  kiln\config\gear-effects-server.json, "setBonuses": true or false (the world's host decides)
  Set powers:   the same file, "setPowers": true or false. /gearfx power says what your full set does and whether it is ready.

Cloaks
  The clasp goes into a ring slot. Keep one backpack slot free: the mod moves the clasp to the first ring slot, where the game draws it.

Remove
  Put the mod's items away first: a world does not know them without the mod.
  Then delete the two folders above.

Thanks
  The set powers use effects from GlimmerFX by Frostdev (MIT licence, github.com/frostdev-ops/glimmerfx).
  The licence text is in kiln\mods\gear-effects\vfx\LICENSE-GlimmerFX.txt.
