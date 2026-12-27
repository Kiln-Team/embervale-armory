using System.Diagnostics;
using System.Numerics;
using GearEffects.Core;
using Kiln;

namespace GearEffects;

/// <summary>One game's side: plays what the newest picture says, here only. Main thread only.</summary>
internal sealed class ClientSide : IEffectPlayer
{
    private const double PictureLife = 20;    // no word from the server for so long: stop everything
    private const float SendStep = 0.04f;     // the smallest change of a swing's count worth sending

    private readonly Logger _log;
    private readonly ModContext _context;
    private readonly EffectRunner _runner;
    private readonly SnapshotGate _gate = new(), _flashes = new();
    private readonly Dictionary<EffectKey, EffectSpec> _wanted = [];
    private readonly Dictionary<string, VfxId> _ids = [];
    private readonly HashSet<string> _said = [];
    private IReadOnlyList<PlayerGear> _players = [];
    private double _pictureAt, _last;
    private ulong _world;
    private bool _dirty = true, _wasTrack;

    public EffectTable Table { get; set; }
    public Tuning Tuning { get; } = new();
    public required IReadOnlyDictionary<string, Power> Powers { get; init; }
    /// <summary>What plays, for /gearfx list: written here, read by the tick thread.</summary>
    public volatile string[] Shown = ["nothing plays yet"];

    public ClientSide(Logger log, ModContext context, EffectTable table)
    {
        (_log, _context, Table) = (log, context, table);
        _runner = new EffectRunner(this);
    }

    public static double Now => Stopwatch.GetTimestamp() / (double)Stopwatch.Frequency;
    public void Changed() => _dirty = true;

    public void Take(GearPicture picture)
    {
        if (!_gate.Take(picture.Session, picture.Seq)) return;
        _players = picture.Players;
        _pictureAt = Now;
        _dirty = true;
    }

    /// <summary>A set's power went off: drawn once, in this game only, as strong as this player wants it.</summary>
    public void Take(GearFlash flash)
    {
        if (!_flashes.Take(flash.Session, flash.Seq) || !Tuning.On || !Client.InGame || !Powers.TryGetValue(flash.Set, out var p)) return;
        try
        {
            var look = StrengthFactors.Of(Tuning.Strength);
            var with = new VfxParams().Set("size", p.Size * look.Size).Set("brightness", p.Bright * look.Brightness);
            if (p.Color is { } text && Control.TryColor(text, out var c)) with.Set("color", new Color(c.R, c.G, c.B));
            var h = Vfx.PlayAt(IdOf(p.Block), new WorldPosition(flash.X, flash.Y + p.Up, flash.Z), parameters: with);
            if (h.IsNone) Once(p.Block, $"'{p.Block}' did not start (built: {Vfx.IsKnown(IdOf(p.Block))}); Kiln's own 'vfx:' line above says why");
        }
        catch (Exception e) { Once(p.Block + e.GetType().Name, $"'{p.Block}' failed: {e.GetType().Name}: {e.Message}"); }
    }

    public void Step()
    {
        var now = Now;
        var seconds = (float)Math.Clamp(now - _last, 0, 0.25);
        _last = now;
        var world = (ulong)Client.ClientWorldSession;
        if (world != _world || !Client.InGame)
        {
            // another world, or none: what played went with it
            if (_runner.Active.Count > 0 || _players.Count > 0) StopAll("the world changed");
            _players = [];
            _gate.Reset();
            _flashes.Reset();
            _world = world;
            _dirty = true;
            if (!Client.InGame) return;
        }
        if (_players.Count > 0 && now - _pictureAt > PictureLife) { _players = []; _dirty = true; }
        if (_wasTrack != Tuning.Track) { _wasTrack = Tuning.Track; _runner.StopAll(); _dirty = true; }

        if (_dirty)
        {
            _dirty = false;
            Wanted.Build(_wanted, Tuning.On ? WithForced() : [], Table, Tuning.Strength);
        }
        _runner.Update(now, _wanted, MayStart);
        foreach (var (key, run) in _runner.Active) Follow(key, run, seconds);
        Shown = _runner.Active.Count == 0 ? [$"nothing plays; {_runner.Waiting} waiting to start again"] :
            [.. _runner.Active.Select(r => $"entity {r.Key.Entity} {r.Key.Item}/{r.Key.Effect} at {r.Key.Slot}: {Vfx.Info(new VfxHandle(r.Value.Handle))?.State.ToString() ?? "?"}, count {Control.F(r.Value.SentCount)}")];
    }

    private IEnumerable<PlayerGear> WithForced()
    {
        if (Tuning.Forced.Count == 0) return _players;
        var me = Client.LocalPlayer.Value;
        if (me == 0) { _dirty = true; return _players; }
        var mine = _players.FirstOrDefault(p => p.Entity == me);
        return _players.Where(p => p.Entity != me).Append(new PlayerGear(me, mine?.Epoch ?? 0, [.. (mine?.Items ?? []).Union(Tuning.Forced)]));
    }

    /// <summary>Another player's body that this screen does not draw cannot carry an effect: wait for it.</summary>
    private static bool MayStart(uint entity)
    {
        if (entity == Client.LocalPlayer.Value) return true;
        Vfx.ScreenSlotOf(new EntityId(entity), Slot.Chest, out var state);
        return state is not (ScreenSlotState.NotOnScreen or ScreenSlotState.Waiting);
    }

    // ---- following the hand: swing trails, and places in track mode ----

    private void Follow(EffectKey key, Running run, float seconds)
    {
        var spec = run.Spec;
        if (spec.Role == Role.Always && !Tuning.Track) return;
        var body = new EntityId(key.Entity);
        var handle = new VfxHandle(run.Handle);
        var hand = Vfx.ScreenSlotOf(body, SlotOf(spec.Slot), out var state, spec.Local);
        if (hand is null || state != ScreenSlotState.Drawn) { SendCount(run, handle, Wanted.CountOf(spec, run.Meter.Step(0, spec.From, spec.Full, seconds))); return; }
        if (Tuning.Track)
            Vfx.Move(handle, new WorldPosition(hand.Value.Position.X + spec.World.X, hand.Value.Position.Y + spec.World.Y, hand.Value.Position.Z + spec.World.Z),
                     hand.Value.Rotation * TurnOf(spec));
        if (spec.Role == Role.Always) return;
        // against the body: running or riding is no swing
        var chest = Vfx.ScreenSlotOf(body, Slot.Pelvis, out _);
        var speed = (hand.Value.Velocity - (chest?.Velocity ?? default)).Length();
        SendCount(run, handle, Wanted.CountOf(spec, run.Meter.Step(speed, spec.From, spec.Full, seconds)));
    }

    private static void SendCount(Running run, VfxHandle handle, float count)
    {
        if (count == run.SentCount || (MathF.Abs(count - run.SentCount) < SendStep && count != 0f)) return;
        Vfx.Set(handle, "count", count);
        run.SentCount = count;
    }

    public void StopAll(string why)
    {
        if (_runner.Active.Count > 0) _log.Info($"gearfx: {_runner.Active.Count} effects stopped: {why}");
        _runner.StopAll();
    }

    // ---- IEffectPlayer ----

    uint IEffectPlayer.Play(EffectKey key, EffectSpec spec)
    {
        try
        {
            if (!Vfx.Available) { Once("none", $"Kiln cannot play effects here: {Capabilities.Why("kiln.vfx")} / {Capabilities.Why("vfx.play")}"); return 0; }
            var id = IdOf(spec.Block);
            var body = new EntityId(key.Entity);
            var count = Wanted.CountOf(spec, 0f);
            var with = new VfxParams().Set("count", count).Set("size", spec.Size).Set("brightness", spec.Brightness);
            if (spec.Color is { } text && Control.TryColor(text, out var c)) with.Set("color", new Color(c.R, c.G, c.B));
            VfxHandle h;
            if (Tuning.Track)
            {
                if (Vfx.ScreenSlotOf(body, SlotOf(spec.Slot), out _, spec.Local) is not { } at) return 0;
                h = Vfx.PlayAt(id, new WorldPosition(at.Position.X + spec.World.X, at.Position.Y + spec.World.Y, at.Position.Z + spec.World.Z),
                               at.Rotation * TurnOf(spec), parameters: with, lifetime: Vfx.UntilStopped);
            }
            else h = Vfx.PlayOn(id, body, SlotOf(spec.Slot), new Offset(spec.Local, spec.World, spec.Turn == default ? null : TurnOf(spec)), with, Vfx.UntilStopped);
            if (h.IsNone) Once(spec.Block, $"'{spec.Block}' did not start (built: {Vfx.IsKnown(id)}); Kiln's own 'vfx:' line above says why");
            else _log.Info($"gearfx: start {key.Item}/{key.Effect} on entity {key.Entity} at {spec.Slot}, {(Tuning.Track ? "tracked" : "attached")}, handle 0x{h.Value:x}");
            return h.Value;
        }
        catch (Exception e)
        {
            Once(spec.Block + e.GetType().Name, $"'{spec.Block}' failed: {e.GetType().Name}: {e.Message}");
            return 0;
        }
    }

    void IEffectPlayer.Stop(uint handle) => Vfx.Stop(new VfxHandle(handle));

    PlayState IEffectPlayer.StateOf(uint handle)
    {
        var info = Vfx.Info(new VfxHandle(handle));
        if (info is null || info.State is VfxState.Pending or VfxState.Playing) return info is null ? PlayState.Ended : PlayState.Alive;
        Once($"end{info.Reason}", $"an effect ended by itself: {info.Reason}");
        return PlayState.Ended;
    }

    private VfxId IdOf(string block)
    {
        if (!_ids.TryGetValue(block, out var id)) _ids[block] = id = VfxId.Named(_context, block);
        return id;
    }

    private void Once(string key, string text)
    {
        if (_said.Add(key)) _log.Warn($"gearfx: {text} (said once)");
    }

    /// <summary>For /gearfx probe: the hands' axes and speeds as this screen draws them.</summary>
    public void Probe()
    {
        var me = Client.LocalPlayer;
        foreach (var slot in new[] { Slot.HandR, Slot.HandL, Slot.ArmL, Slot.Head, Slot.Chest, Slot.Pelvis })
        {
            var at = Vfx.ScreenSlotOf(me, slot, out var state);
            _log.Info(at is { } s ? $"gearfx: probe {slot}: right {V(s.Right)}, up {V(s.Up)}, forward {V(s.Forward)}, speed {Control.F(s.Velocity.Length())} m/s" : $"gearfx: probe {slot}: {state}");
        }
        static string V(Vector3 v) => $"({Control.F(v.X)} {Control.F(v.Y)} {Control.F(v.Z)})";
    }

    private static Quaternion TurnOf(EffectSpec s) =>
        Quaternion.CreateFromYawPitchRoll(s.Turn.Y * MathF.PI / 180, s.Turn.X * MathF.PI / 180, s.Turn.Z * MathF.PI / 180);

    public static bool IsSlot(string name) => !int.TryParse(name, out _) && Enum.TryParse<Slot>(name, ignoreCase: true, out var s) && Enum.IsDefined(s);
    private static Slot SlotOf(string name) => Enum.Parse<Slot>(name, ignoreCase: true);
}
