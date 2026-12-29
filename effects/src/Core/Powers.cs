using System.Text.Json;

namespace GearEffects.Core;

/// <summary>What sets a power off: the wearer slays, lands a critical hit or any hit, is hit (a blocked hit too), falls low, is about to die,
/// stops a hit with the guard (a parry too), or parries.</summary>
public enum Trigger { Kill, Crit, Hit, Hurt, Low, Dying, Blocked, Parry }

/// <summary>Whom a burst strikes: the one enemy of the trigger, or others near the middle of it.</summary>
public enum Strikes { Target, Near }

/// <summary>The power of a full set (data/powers.json, written by sets/sets_v1/bonus.py together with the item texts).
/// Every: only each n-th time. Below: the share of health the target (Hit) or the wearer (Low) must be under. Heal: a share of the maximum.
/// Safe: seconds without harm after a refused death.</summary>
public sealed record Power(string Set, string Name, Trigger On, int Every, double Cooldown, float Below, int Burst, Strikes Strikes, int Targets, double Radius,
                           float Heal, int Mana, int Stamina, bool Friends, string Block, string? Color, double Safe)
{
    /// <summary>How large the look is drawn.</summary>
    public float Size { get; init; } = 1;
    /// <summary>How bright, for a look that goes off often.</summary>
    public float Bright { get; init; } = 1;
    /// <summary>How far above the feet the look sits: the library's hits on a body, all its other effects on the ground.</summary>
    public double Up => UpBy ?? (Block.StartsWith("power_hit-", StringComparison.Ordinal) ? 1.1 : Block.Contains('-') ? 0.05 : 0.4);
    /// <summary>A height that is given: 0 where the place already is the right one.</summary>
    public double? UpBy { get; init; }
    /// <summary>Set off by what an enemy did to the wearer, not by the wearer's own hit.</summary>
    public bool Taken => On is Trigger.Hurt or Trigger.Low or Trigger.Blocked or Trigger.Parry;
    /// <summary>The look on every enemy struck, not once in the middle.</summary>
    public bool Each { get; init; }
}

/// <summary>One hit as the powers see it. Shares are of the maximum health, after the hit.</summary>
public readonly record struct Blow(bool Kills, bool Crit, float TargetShare);

public static class PowerTable
{
    public static IReadOnlyDictionary<string, Power> Parse(string json)
    {
        using var doc = JsonDocument.Parse(json);
        var all = new Dictionary<string, Power>(StringComparer.Ordinal);
        foreach (var p in doc.RootElement.GetProperty("powers").EnumerateArray())
        {
            var set = p.GetProperty("set").GetString()!;
            var power = new Power(set, p.GetProperty("name").GetString()!, Enum.Parse<Trigger>(p.GetProperty("on").GetString()!, true), (int)Num("every", 1), Num("cooldown", 0),
                (float)Num("below", 0), (int)Num("burst", 0), Enum.Parse<Strikes>(Text("strikes") ?? "Target", true), (int)Num("targets", 1), Num("radius", 0),
                (float)Num("heal", 0), (int)Num("mana", 0), (int)Num("stamina", 0), p.TryGetProperty("friends", out var f) && f.GetBoolean(), p.GetProperty("block").GetString()!, Text("color"), Num("safe", 0)) { Bright = (float)Num("bright", 1), Size = (float)Num("size", 1), Each = p.TryGetProperty("each", out var each) && each.GetBoolean() };
            if (power.Size is < 0.3f or > 3 || power.Bright is < 0.2f or > 1.5f) throw new FormatException($"{set}: a size of 0.3 to 3, bright of 0.2 to 1.5");
            if (power is { Burst: 0, Heal: 0, Mana: 0, Stamina: 0 }) throw new FormatException($"{set}: the power does nothing");
            if (power.Safe is < 0 or > 5) throw new FormatException($"{set}: safe for at most five seconds");
            if (power.Every < 1 || power.Cooldown < 0 || power.Burst < 0 || power.Heal is < 0 or > 1 || power.Below is < 0 or > 1) throw new FormatException($"{set}: a number is out of its range");
            if (power is { Strikes: Strikes.Near, Burst: > 0 } && (power.Radius <= 0 || power.Targets < 1)) throw new FormatException($"{set}: a burst around needs a radius and targets");
            if (power.On is Trigger.Low && power.Below <= 0) throw new FormatException($"{set}: 'low' needs 'below'");
            if (power.On is Trigger.Low or Trigger.Dying && power.Cooldown < 30) throw new FormatException($"{set}: a rescue needs a cooldown");
            if (!all.TryAdd(set, power)) throw new FormatException($"{set} has two powers");
            double Num(string name, double none) => p.TryGetProperty(name, out var v) ? v.GetDouble() : none;
            string? Text(string name) => p.TryGetProperty(name, out var v) ? v.GetString() : null;
        }
        return all;
    }
}

/// <summary>One swing through a crowd is one trigger: which of a wearer's hits may set the power off. A kill always may. For a power on critical
/// hits the ordinary ones are not looked at, so a critical hit right after one still counts.</summary>
public sealed class SwingGate
{
    public const double LeastGap = 0.25;
    private readonly Dictionary<uint, double> _last = [];

    public bool Take(uint who, in Blow b, Trigger on, double now)
    {
        if (b.Kills) return true;
        if (on == Trigger.Crit && !b.Crit) return false;
        if (_last.TryGetValue(who, out var last) && now - last < LeastGap) return false;
        _last[who] = now;
        return true;
    }

    public void Keep(IReadOnlySet<uint> here) { foreach (var gone in _last.Keys.Where(k => !here.Contains(k)).ToArray()) _last.Remove(gone); }
}

/// <summary>The clocks of everybody, by the player's name: Kiln gives the entity id of someone who left to the next who joins, and who comes back may
/// get another, while the cooldown stays with the person.</summary>
public sealed class WearerClocks
{
    private readonly Dictionary<string, PowerClock> _of = new(StringComparer.Ordinal);

    public PowerClock Of(string? name, uint entity)
    {
        var key = string.IsNullOrEmpty(name) ? $"entity {entity}" : "name " + name;
        if (_of.TryGetValue(key, out var c)) return c;
        if (_of.Count >= 256) _of.Clear();
        return _of[key] = new PowerClock();
    }
}

/// <summary>One wearer's count and cooldown. The cooldown belongs to the player and the set, so taking a piece off and on does not end it.</summary>
public sealed class PowerClock
{
    private readonly Dictionary<string, double> _readyAt = new(StringComparer.Ordinal);
    private string _set = "";
    private int _count;

    public double ReadyIn(Power p, double now) => Math.Max(0, _readyAt.GetValueOrDefault(p.Set) - now);

    /// <summary>The wearer landed a hit: does the power go off?</summary>
    public bool OnBlow(Power p, in Blow b, double now) => p.On switch
    {
        Trigger.Kill => b.Kills && Fire(p, now),
        Trigger.Crit => b.Crit && Fire(p, now),
        Trigger.Hit => (p.Below <= 0 || !b.Kills && b.TargetShare < p.Below) && Fire(p, now, hold: b.Kills && p.Burst > 0 && p.Strikes == Strikes.Target),
        _ => false,
    };

    /// <summary>The wearer lost health: does the power go off? <paramref name="byEnemy"/>: a hit, no fall and no drowning.</summary>
    public bool OnHurt(Power p, float ownShare, bool byEnemy, double now) => p.On switch
    {
        Trigger.Hurt => byEnemy && ownShare > 0 && Fire(p, now),
        Trigger.Low => ownShare > 0 && ownShare < p.Below && Fire(p, now),
        _ => false,
    };

    /// <summary>The wearer's guard stopped an enemy's hit, or parried it. A blocked hit costs no health, but it is a hit: whoever guards well
    /// must not lose the power of a tank's set for it.</summary>
    public bool OnGuard(Power p, bool parry, double now) => p.On switch
    {
        Trigger.Hurt => !parry && Fire(p, now),
        Trigger.Blocked => Fire(p, now),
        Trigger.Parry => parry && Fire(p, now),
        _ => false,
    };

    public bool OnDying(Power p, double now) => p.On == Trigger.Dying && Fire(p, now);

    /// <param name="hold">The hit counts, but nobody is left to strike: the power waits for the next one.</param>
    private bool Fire(Power p, double now, bool hold = false)
    {
        if (_set != p.Set) (_set, _count) = (p.Set, 0);
        if (now < _readyAt.GetValueOrDefault(p.Set)) return false;
        if (++_count < p.Every) return false;
        if (hold) { _count = p.Every - 1; return false; }
        _count = 0;
        _readyAt[p.Set] = now + p.Cooldown;
        return true;
    }
}
