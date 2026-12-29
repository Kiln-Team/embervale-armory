using Kiln;

namespace GearDresser;

/// <summary>Test only. /dress slot=item ...; /pose at x y z yaw; /pose turn yaw; /pose slide dx dz steps ms; /pose where.</summary>
public sealed class GearDresserMod : Mod
{
    private readonly List<IDisposable> _hud = [];
    readonly List<EntityId> _props = [];
    private IDisposable? _clean;
    private CharacterLook? _look;   // as it was before /body
    private static readonly EquipmentSlot[] Order =
        [EquipmentSlot.ArmourHead, EquipmentSlot.ArmourUpperBody, EquipmentSlot.ArmourArms, EquipmentSlot.ArmourLowerBody, EquipmentSlot.ArmourFeet];

    public override void OnLoad()
    {
        Commands.Register("dress", OnDress, usage: "<head> <chest> <arms> <legs> <feet> | <Slot>=<item> ...", description: "Test: wear these items");
        Commands.Register("body", c =>
        {
            var me = Me(); var look = Appearance.Of(me) ?? throw new CommandException("no look");
            _look ??= look;
            var ok = c.Arg(0) == "back" ? Appearance.Set(me, _look)
                : Appearance.Set(me, look with { Body = c.Arg(0) == "male" ? BodyType.Male : BodyType.Female, NewProportions = c.Arg(1) == "realistic" });
            Log.Info($"dresser: body {string.Join(' ', c.Args.ToArray())}: {ok}"); c.Reply(ok ? "ok" : "refused");
        }, usage: "male|female classic|realistic | back", description: "Test: the body under the armour");
        Commands.Register("pose", OnPose, usage: "where | at x y z yaw | turn yaw | slide dx dz steps ms", description: "Test: place, turn or slide the player");
        Commands.Register("hold", OnHold, usage: "<item> <bar slot 1-8> [bar] [how many]", description: "Test: put this weapon in the action bar, the old one goes");
        Commands.Register("cam", OnCam, usage: "<yaw> <pitch> <distance> <height> | off", description: "Test: a camera that follows the player from a fixed side");
        Commands.Register("swing", OnSwing, usage: "<sequence guid> [times] [ms between]", description: "Test: the player attacks, with the game's own hits");
        Commands.Register("wound", OnWound, usage: "<share of the maximum, 0.4>", description: "Test: sets the player's health");
        Events.On<EntityDamagedEvent>(e => Log.Info($"dresser: hit {e.Attacker.Value} -> {e.RootTarget.Value}: {e.Amount} ({e.HealthBefore} -> {e.HealthAfter}) {e.Flags} {e.Origin}"));
        Commands.Register("fx", c =>
        {
            var me = Me(); var at = World.Position(me)!.Value; var with = new VfxParams();
            if (c.Count > 1) { var h = Convert.ToInt32(c.Arg(1), 16); with.Set("color", new Color((byte)(h >> 16), (byte)(h >> 8), (byte)h)); }
            var up = double.Parse(c.ArgOrDefault(2, "0.4")!, System.Globalization.CultureInfo.InvariantCulture);
            var id = VfxId.Named("gear-effects", c.Arg(0)); Run(async () => { for (var i = 0; i < 5; i++) { Vfx.PlayAt(id, new WorldPosition(at.X, at.Y + up, at.Z), parameters: with); await Task.Delay(700); } }); c.Reply("ok");
        }, usage: "<block> [rrggbb] [metres up]", description: "Test: one effect of gear-effects at the player");
        Commands.Register("mortal", c => { var on = c.ArgOrDefault(0, "on") == "on"; Combat.SetInvulnerable(Me(), !on); c.Reply(on ? "can be hurt" : "protected"); }, usage: "[on|off]", description: "Test: the studio's protection off (on) or back (off)");
        Commands.Register("up", c => { var me = Me(); Run(async () => Log.Info($"dresser: up {await Players.Revive(me, 1f)}")); c.Reply("ok"); }, description: "Test: back to life");
        Commands.Register("slay", c =>
        {
            var at = World.Position(Me())!.Value; var n = 0;
            foreach (var e in Creatures.Near(at, double.Parse(c.ArgOrDefault(0, "14")!, System.Globalization.CultureInfo.InvariantCulture))) if (Combat.GetHealth(e) is { Current: > 0 }) { _ = Combat.Kill(e, Me()); n++; }
            c.Reply($"slain {n}");
        }, usage: "[radius]", description: "Test: kills every creature near");
        Commands.Register("loot", c =>
        {
            var at = World.Position(Me())!.Value; var r = double.Parse(c.ArgOrDefault(0, "14")!, System.Globalization.CultureInfo.InvariantCulture); var sum = new SortedDictionary<string, (int Bags, int Count)>(); var bags = 0;
            foreach (var e in Items.FindInventories(InventoryKinds.Containers | InventoryKinds.Npcs))
            {
                if (World.Position(e) is not { } q || Math.Abs(q.X - at.X) + Math.Abs(q.Y - at.Y) + Math.Abs(q.Z - at.Z) > r) continue;
                bags++;
                foreach (var g in (Items.Read(e)?.Slots.ToArray() ?? []).Where(s => s.Count > 0).GroupBy(s => s.DisplayName ?? s.Item.ToString())) { var o = sum.GetValueOrDefault(g.Key); sum[g.Key] = (o.Bags + 1, o.Count + (int)g.Sum(s => s.Count)); }
            }
            Log.Info($"dresser: loot of {bags}: " + string.Join(", ", sum.Select(k => $"{k.Key} in {k.Value.Bags} ({k.Value.Count})"))); c.Reply($"{bags} bags, in the log");
        }, usage: "[radius]", description: "Test: what the bags near hold, summed up");
        Commands.Register("clean", c =>
        {
            _clean?.Dispose(); _clean = c.ArgOrDefault(0, "on") == "on" ? Ui.GameHud.HidePlayDisplay(new PlayDisplayHoldOptions { HideKilnOverlay = true, Reason = "filming" }) : null;
            c.Reply(_clean == null ? "shown" : "hidden");
        }, usage: "[on | off]", description: "Test: hides all the game draws over the world, the frost rim of cold places too");
        Commands.Register("bag", c =>
        {
            var w = c.ArgOrDefault(0, "")!;
            if (w == "drop")   // makes room: the first slot whose item has this name goes, for good
            {
                var me = Me(); var n = c.Arg(1); var at = (Items.Read(me)?.Slots.ToArray() ?? []).Where(s => s.Count > 0 && s.DisplayName is { } d && d.Contains(n, StringComparison.OrdinalIgnoreCase)).ToArray();
                if (at.Length == 0) throw new CommandException("nothing called " + n);
                Run(async () => { var t = await Items.TakeSlot(me, at[0]); Log.Info($"dresser: dropped {at[0].DisplayName}: {t.Status}"); }); c.Reply("dropping"); return;
            }
            Log.Info("dresser: bag " + string.Join("; ", (Items.Read(Me())?.Slots.ToArray() ?? []).Where(s => s.Count > 0 && s.DisplayName is { } n && n.Contains(w, StringComparison.OrdinalIgnoreCase)).Select(s => $"{s.DisplayName} L{s.Level} {s.Rarity}"))); c.Reply("in the log");
        }, usage: "[part of a name] | drop <part of a name>", description: "Test: the player's items with level and rarity");
        Commands.Register("prop", c =>
        {
            if (c.Arg(0) == "off") { var gone = _props.Count(e => Build.RemoveProp(e)); _props.Clear(); c.Reply($"{gone} removed"); return; }
            var p = World.Position(Me())!.Value; double N(int i, double d) => double.Parse(c.ArgOrDefault(i, d.ToString(System.Globalization.CultureInfo.InvariantCulture))!, System.Globalization.CultureInfo.InvariantCulture);
            var e = Build.PlaceProp(c.Arg(0), new WorldPosition(p.X + N(1, 0), p.Y + N(2, 0), p.Z + N(3, 3)), System.Numerics.Quaternion.CreateFromAxisAngle(System.Numerics.Vector3.UnitY, (float)(N(4, 0) * Math.PI / 180)));
            if (e.IsNone) throw new CommandException("refused: " + c.Arg(0)); _props.Add(e); c.Reply($"placed {e} {N(3, 3)} m away; my own place {p.X:0.0} {p.Y:0.0} {p.Z:0.0}");
        }, usage: "<template, its GUID or item> [dx] [dy] [dz] [turn] | off", description: "Test: puts a prop beside the player, or takes mine away");
        Commands.Register("foes", OnFoes, usage: "[radius]", description: "Test: who stands near and how healthy they are");
        Commands.Register("hudoff", c =>
        {
            foreach (var h in _hud) h.Dispose(); _hud.Clear();
            if (c.ArgOrDefault(0, "on") == "on") foreach (var p in Enum.GetValues<GameHudPart>()) try { _hud.Add(Ui.GameHud.Hide(p)); } catch (Exception e) { Log.Info($"dresser: {p}: {e.Message}"); }
            c.Reply($"{_hud.Count} parts hidden");
        }, usage: "on | off", description: "Test: hides the game's screen parts for pictures");
        Commands.Register("peak", c =>
        {
            double N(int i) => double.Parse(c.Arg(i), System.Globalization.CultureInfo.InvariantCulture); double cx = N(0), cz = N(1), r = N(2), s = N(3); var found = new List<(double Score, string Text)>();
            for (var x = cx - r; x <= cx + r; x += s) for (var z = cz - r; z <= cz + r; z += s)
            {
                if (MapTerrain.HeightAt(x, z) is not { } h) continue; double near = 0, far = 1e9, mean = 0; int n = 0;
                for (var a = 0; a < 12; a++)
                {
                    var (dx, dz) = (Math.Sin(a * Math.PI / 6), Math.Cos(a * Math.PI / 6));
                    foreach (var d in new[] { 1.5, 3.0 }) near = Math.Max(near, Math.Abs((MapTerrain.HeightAt(x + dx * d, z + dz * d) ?? -999) - h));
                    if (MapTerrain.HeightAt(x + dx * 40, z + dz * 40) is { } k) { far = Math.Min(far, h - k); mean += h - k; n++; }
                }
                if (near < 1.2 && n == 12 && far > 3) found.Add((c.ArgOrDefault(4, "") == "high" ? h : mean / n, $"{x:F1} {h:F1} {z:F1} drop {mean / n:F0} least {far:F0} rough {near:F1}"));
            }
            c.Reply(found.Count + " tops: " + string.Join(" | ", found.OrderByDescending(f => f.Score).Take(24).Select(f => f.Text)));
        }, usage: "x z radius step [high]", description: "Test: tops that are flat to stand on and fall away around, from the height map");
        Log.Info("dresser: loaded");
    }

    private void OnSwing(CommandContext c)
    {
        var me = Me(); var id = Guid.Parse(c.Arg(0)); int n = int.Parse(c.ArgOrDefault(1, "1")!), ms = int.Parse(c.ArgOrDefault(2, "1500")!);
        Run(async () => { for (var i = 0; i < n; i++)
        {
            // each lunge carries the player on: back in front of the nearest foe first
            var foe = World.Position(me) is { } p ? Creatures.Near(p, 14).FirstOrDefault(e => Creatures.Of(e).Faction is Faction.Scavenger or Faction.Vukah && Combat.GetHealth(e) is { Current: > 0 }) : EntityId.None;
            if (!foe.IsNone && World.Position(foe) is { } f) { await Teleport.To(me, new(f.X, f.Y + 0.1, f.Z - 1.9), new TeleportOptions { YawDegrees = 0 }); await Task.Delay(350); }
            Log.Info($"dresser: swing {Abilities.PlaySequence(me, id)}"); await Task.Delay(ms);
        } });
        c.Reply("ok");
    }

    private void OnWound(CommandContext c)
    {
        var me = Me(); var h = Combat.GetHealth(me) ?? throw new CommandException("no health");
        c.Reply($"{h.Current}/{h.Max} -> {Combat.SetHealth(me, Math.Max(1, (int)(h.Max * double.Parse(c.Arg(0), System.Globalization.CultureInfo.InvariantCulture))))}, mana {Abilities.Attributes.Get(me, AbilityResource.Mana)}, stamina {Abilities.Attributes.Get(me, AbilityResource.Stamina)}");
    }

    private void OnFoes(CommandContext c)
    {
        var me = Me(); var at = World.Position(me)!.Value; var h = Combat.GetHealth(me)!.Value; var r = double.Parse(c.ArgOrDefault(0, "12")!, System.Globalization.CultureInfo.InvariantCulture);
        if (c.ArgOrDefault(1, "") == "kill") foreach (var e in Creatures.Near(at, r)) if (Creatures.Of(e).Faction is Faction.Scavenger or Faction.Vukah) _ = Combat.Kill(e);
        if (c.ArgOrDefault(1, "") == "strong") foreach (var e in Creatures.Near(at, r)) if (Creatures.Of(e).Faction is Faction.Scavenger or Faction.Vukah) { var k = Creatures.Of(e); k.DamageFactor = float.Parse(c.Arg(2), System.Globalization.CultureInfo.InvariantCulture); }
        if (c.ArgOrDefault(1, "") == "weak") foreach (var e in Creatures.Near(at, r)) if (Creatures.Of(e).Faction is Faction.Scavenger or Faction.Vukah && Combat.GetHealth(e) is { Current: > 0 }) Combat.SetHealth(e, 5);   // the next hit kills
        if (c.ArgOrDefault(1, "") is "still" or "fight") foreach (var e in Creatures.Near(at, r)) if (Creatures.Of(e).Faction is Faction.Scavenger or Faction.Vukah) { var k = Creatures.Of(e); k.AiEnabled = c.Arg(1) == "fight"; }
        c.Reply($"hits seen {Combat.Status.HitsSeen}; me {h.Current}/{h.Max} mana {Abilities.Attributes.Get(me, AbilityResource.Mana)} stamina {Abilities.Attributes.Get(me, AbilityResource.Stamina)}; " + string.Join("; ",
            Creatures.Near(at, r).Select(e => $"{e.Value} {Creatures.Of(e).Faction} {Combat.GetHealth(e)?.Current}/{Combat.GetHealth(e)?.Max}")));
    }

    private static EntityId Me() => Players.All.Count == 1 ? Players.All[0].Entity : throw new CommandException("needs exactly one player");

    private void OnDress(CommandContext c)
    {
        var me = Me();
        var todo = new List<(EquipmentSlot, ItemId, string)>();
        for (var i = 0; i < c.Count; i++)
        {
            var a = c.Arg(i); var eq = a.IndexOf('=');
            var slot = eq > 0 ? Enum.Parse<EquipmentSlot>(a[..eq], true) : Order[i]; var name = eq > 0 ? a[(eq + 1)..] : a;
            todo.Add((slot, (Items.Lookup(name) ?? throw new CommandException("no item " + name)).Id, name));
        }
        Run(async () => { foreach (var (s, id, n) in todo) { var r = await Items.GiveEquip(me, id, 1, s, new GiveEquipOptions { Replaced = Replaced.Take }); Log.Info($"dresser: {n} in {s}: {r.Status} {r.Message}"); } });
        c.Reply("dressing");
    }

    private void OnHold(CommandContext c)
    {
        var me = Me(); var id = c.Arg(0) == "none" ? ItemId.None : (Items.Lookup(c.Arg(0)) ?? throw new CommandException("no item")).Id; var n = int.Parse(c.Arg(1)) - 1;
        var bar = Items.Read(me)!.Slots.Where(s => s.Link == int.Parse(c.ArgOrDefault(2, "0")!)).ToList();
        if (n >= bar.Count) throw new CommandException("links: " + string.Join(" | ", Items.Read(me)!.Slots.GroupBy(s => (s.Link, s.Category)).Select(g => $"{g.Key.Link} {g.Key.Category} {g.Count()}: " + string.Join(",", g.Where(x => !x.IsEmpty).Take(9).Select(x => x.DisplayName)))));
        var slot = bar[n];
        Run(async () =>
        {
            if (!slot.IsEmpty) { var t = await Items.TakeSlot(me, slot); Log.Info($"dresser: took {slot.DisplayName}: {t.Status}"); }
            if (id == ItemId.None) return;
            var r = await Items.Give(me, id, int.Parse(c.ArgOrDefault(3, "1")!), null, GiveOptions.None, slot.Slot); Log.Info($"dresser: hold {r.Status} {r.Message}");
        });
        c.Reply($"slot {n + 1} held {(slot.IsEmpty ? "nothing" : slot.DisplayName)}");
    }

    private CameraLease? _lease;

    private void OnCam(CommandContext c)
    {
        double N(int i) => double.Parse(c.Arg(i), System.Globalization.CultureInfo.InvariantCulture);
        var off = c.Arg(0) == "off"; CameraOverride? req = null;
        if (!off)
        {
            var q = System.Numerics.Quaternion.CreateFromYawPitchRoll((float)(N(0) * Math.PI / 180), (float)(N(1) * Math.PI / 180), 0);
            req = new CameraOverride(Profile: new CameraProfile(EntityId.None, (float)N(2), default, (float)N(3), CameraRotationMode.FixedWorld, q), Duration: TimeSpan.FromSeconds(120));
        }
        Client.Post(() => Run(async () =>
        {
            if (_lease is { } l) { _lease = null; await Camera.End(l); }
            if (req is null) return;
            var r = await Camera.SetLocal(req); if (r.Ok) _lease = r.Lease; Log.Info($"dresser: camera {r.Ok} {r.Reason}");
        }));
        c.Reply("ok");
    }

    private void OnPose(CommandContext c)
    {
        var me = Me(); double N(int i) => double.Parse(c.Arg(i), System.Globalization.CultureInfo.InvariantCulture);
        var at = Players.Find(me)?.Position ?? throw new CommandException("no position");
        switch (c.ArgOrDefault(0, "where"))
        {
            case "where": c.Reply($"{at.X:F2} {at.Y:F2} {at.Z:F2}"); break;
            case "at": Go(me, new(N(1), N(2), N(3)), N(4), true); c.Reply("ok"); break;
            case "turn": Go(me, at, N(1), false); c.Reply("ok"); break;
            case "slide":
                double dx = N(1), dz = N(2); int n = (int)N(3), ms = (int)N(4); var yaw = Math.Atan2(dx, dz) * 180 / Math.PI;
                Run(async () => { for (var i = 1; i <= n; i++) { await Teleport.To(me, new(at.X + dx * i / n, at.Y, at.Z + dz * i / n), new TeleportOptions { YawDegrees = yaw }); await Task.Delay(ms); } });
                c.Reply("ok"); break;
            default: throw c.Usage();
        }
    }

    private void Go(EntityId me, WorldPosition to, double yaw, bool ground) =>
        Run(async () => { var r = await Teleport.To(me, to, new TeleportOptions { YawDegrees = yaw, FindGround = ground }); Log.Info($"dresser: {r.Status} {r.Position} {r.Reason}"); });

    private async void Run(Func<Task> work) { try { await work(); } catch (Exception e) { Log.Error(e, "dresser failed"); } }
}
