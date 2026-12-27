using System.Numerics;

namespace GearEffects.Core;

public enum Strength { Subtle, Normal, Flashy }

/// <summary>What a strength does to every effect: factors on count, size and brightness. The blocks are made for Flashy.</summary>
public readonly record struct StrengthFactors(float Count, float Size, float Brightness)
{
    public static StrengthFactors Of(Strength s) => s switch
    {
        Strength.Subtle => new(0.3f, 0.75f, 0.45f),
        Strength.Normal => new(0.6f, 0.9f, 0.75f),
        _ => new(1f, 1f, 1f),
    };
}

/// <summary>Which running effect: one per player, item, effect and hand, never two.</summary>
public readonly record struct EffectKey(uint Entity, string Item, string Effect, string Slot);

/// <summary>Everything a play depends on: when any of it changes, the effect starts anew.</summary>
public sealed record EffectSpec(string Block, string Slot, Vector3 Local, Vector3 World, Vector3 Turn, string? Color,
    float Count, float Size, float Brightness, Role Role, float From, float Full, byte Epoch);

public enum PlayState { Alive, Ended }

/// <summary>The game's side of the runner: a handle of 0 is a play that did not start.</summary>
public interface IEffectPlayer
{
    uint Play(EffectKey key, EffectSpec spec);
    void Stop(uint handle);
    PlayState StateOf(uint handle);
}

public sealed class Running(uint handle, EffectSpec spec, double since)
{
    public uint Handle { get; } = handle;
    public EffectSpec Spec { get; } = spec;
    public double Since { get; } = since;
    public SwingMeter Meter { get; } = new();
    public float SentCount { get; set; } = float.NaN;
}

/// <summary>Keeps what plays equal to what should play. Pure: the time and the player are given.</summary>
public sealed class EffectRunner(IEffectPlayer player)
{
    public const int MaxRunning = 160;
    private const double FirstRetry = 1, LastRetry = 15, SettledAfter = 6;

    private readonly Dictionary<EffectKey, Running> _running = [];
    private readonly Dictionary<EffectKey, (double At, double Wait)> _retry = [];
    private readonly List<EffectKey> _gone = [];

    public IReadOnlyDictionary<EffectKey, Running> Active => _running;
    public int Waiting => _retry.Count;

    /// <param name="mayStart">Whether a new play for this player makes sense now (its body is on the screen).</param>
    public void Update(double now, IReadOnlyDictionary<EffectKey, EffectSpec> wanted, Func<uint, bool>? mayStart = null)
    {
        _gone.Clear();
        foreach (var (key, run) in _running)
        {
            if (!wanted.TryGetValue(key, out var spec) || spec != run.Spec)
            {
                player.Stop(run.Handle);
                _gone.Add(key);
            }
            else if (player.StateOf(run.Handle) == PlayState.Ended)
            {
                _gone.Add(key);
                if (now - run.Since >= SettledAfter) _retry.Remove(key);   // it did play: begin again with short waits
                Later(key, now);
            }
        }
        foreach (var key in _gone) _running.Remove(key);

        _gone.Clear();
        foreach (var key in _retry.Keys) if (!wanted.ContainsKey(key)) _gone.Add(key);
        foreach (var key in _gone) _retry.Remove(key);

        foreach (var (key, spec) in wanted)
        {
            if (_running.ContainsKey(key) || _running.Count >= MaxRunning) continue;
            if (_retry.TryGetValue(key, out var r) && now < r.At) continue;
            if (mayStart is not null && !mayStart(key.Entity)) continue;
            var handle = player.Play(key, spec);
            if (handle == 0) Later(key, now);
            else _running[key] = new Running(handle, spec, now);
        }
    }

    /// <summary>Waits are kept through a play, so one that keeps dying at once is tried ever more rarely.</summary>
    private void Later(EffectKey key, double now)
    {
        var wait = _retry.TryGetValue(key, out var r) ? Math.Min(r.Wait * 2, LastRetry) : FirstRetry;
        _retry[key] = (now + wait, wait);
    }

    public void StopAll()
    {
        foreach (var run in _running.Values) player.Stop(run.Handle);
        _running.Clear();
        _retry.Clear();
    }
}

public static class Wanted
{
    /// <summary>The effects that should play for these players. Items the table does not know are passed over (another version
    /// of the mod on the server).</summary>
    public static void Build(Dictionary<EffectKey, EffectSpec> into, IEnumerable<PlayerGear> players, EffectTable table, Strength strength)
    {
        into.Clear();
        var f = StrengthFactors.Of(strength);
        foreach (var p in players)
            foreach (var name in p.Items)
            {
                if (table.Find(name) is not { } item) continue;
                foreach (var e in item.Effects)
                {
                    Add(e.Slot);
                    if (item.Pair && e.Slot == "HandR") Add("HandL");

                    void Add(string slot) => into[new EffectKey(p.Entity, item.Key, e.Id, slot)] = new EffectSpec(e.Block, slot,
                        e.Local, e.World, e.Turn, e.Color, e.Count * f.Count, e.Size * f.Size, e.Brightness * f.Brightness,
                        e.Role, e.From, e.Full, p.Epoch);
                }
            }
    }

    /// <summary>The count factor to send now, from the swing (0 still, 1 full).</summary>
    public static float CountOf(EffectSpec spec, float swing) => spec.Role switch
    {
        Role.Swing => spec.Count * swing,
        Role.Rest => spec.Count * (1f - swing),
        _ => spec.Count,
    };
}
