# Gear Effects (gear-effects 0.5.0)

A Kiln mod that shows particle effects, lights and swing trails on our weapons (later armour) while they are in hand or worn.
Seen in game with the zone 1 weapons and armour; the effects of the zone 2 pieces and the stronger Kindled ones not yet.

- `data/effects.json`: item -> effects (block, slot, place, colour, role). Start here to change something; `/gearfx reload` reads it again.
- `blocks/gear_effects.json`: the effects themselves (particles and light), made for strength flashy.
- `content/set_bonuses.json`, `data/sets.json`: the set bonuses (3 and 5 worn pieces), written by `../sets/sets_v1/bonus.py`; `src/SetBonuses.cs` counts the
  pieces on the world's side and grants the buff. World setting `setBonuses` in `kiln/config/gear-effects-server.json`.
- `data/powers.json`: what a full set does beyond its bonus (32 powers, none for the farmers' sets), written by the same bonus.py, together with the item texts;
  `src/Core/Powers.cs` decides when (triggers, count, cooldown), `src/SetPowers.cs` acts in the world. World setting `setPowers`; `/gearfx power` says yours.
  The look is drawn by each player's own game (`GearFlash`, by their strength setting; off shows none). Only the game's own hits set one off, never a power's own damage. Test in the game with the commands of `../dresser`: `/fx`, `/swing`, `/foes`, `/wound`.
- `data/guards.json`: what is seen when a guard stops a hit and when it parries one: a look for each of our shields, one for all our other weapons (`src/Guards.cs`,
  `src/Core/Guards.cs`; `/gearfx guard <item> [parry]` shows it). A blocked hit also sets off the powers that wait for being hit. Kiln tells of blocks and parries from
  0.2.0-dev.33.42 on; with an older one this part is silent and the rest works. A new shield needs a row here. `python -I glimmer.py <glimmerfx> missing` adds its effects.
- `src/Core`: the logic without the game. `src/ServerSide.cs` reads equipment on the world's side; `src/ClientSide.cs` plays.
- `tests`: `dotnet run -c Release` in that folder.

Build: `dotnet build -c Release` here gives `dist/gear-effects`; copy that folder to `<game>/kiln/mods/`.

Commands (they change only the game of the player who types them, except `drawn` and `reload`):
`/gearfx list`, `force <item>|off`, `strength subtle|normal|flashy`, `on`, `off`, `cloak on|off`, `offset <item> <effect> [world] x y z`, `turn`, `slot`,
`color`, `size`, `count`, `brightness`, `mode attach|track`, `drawn auto|off`, `reload`, `probe`.
`offset` speaks the weapon's glTF frame and answers with the line to copy into `data/effects.json`. Strength, on, off and cloak are kept.
`cloak off` moves the player's own cloak to the second ring slot, where the game does not draw it; its bonus stays.
