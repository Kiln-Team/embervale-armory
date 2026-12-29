using System.Text.Json;

namespace GearEffects.Core;

/// <summary>What is seen at a guard of ours (data/guards.json): one look for a hit it stops, one for a parry. The looks are ordinary powers' looks
/// under a name of their own, so each game draws them by its own player's settings, and an older version of the mod passes over them.</summary>
public sealed class GuardTable
{
    /// <summary>Seconds between two looks of one player: a crowd's blows, or a fast enemy's, are not a firework.</summary>
    public const double LeastGap = 0.15;
    private static readonly string[] Families = ["Weapon_Set_", "Weapon_Flameguard_", "Shield_Flameguard_"];
    private readonly HashSet<string> _items = new(StringComparer.OrdinalIgnoreCase);
    private readonly Dictionary<string, Power> _looks = new(StringComparer.Ordinal);
    private readonly Dictionary<uint, double> _last = [];

    /// <summary>Every look by its name, for the side that draws.</summary>
    public IReadOnlyDictionary<string, Power> Looks => _looks;
    public IReadOnlyCollection<string> Items => _items;

    public static GuardTable Parse(string json)
    {
        using var doc = JsonDocument.Parse(json);
        var t = new GuardTable();
        t.Add("other", doc.RootElement.GetProperty("other"));
        foreach (var i in doc.RootElement.GetProperty("items").EnumerateArray())
        {
            var item = i.GetProperty("item").GetString()!;
            if (!t._items.Add(item)) throw new FormatException($"{item} stands twice in the guards");
            t.Add(item, i);
        }
        return t;
    }

    private void Add(string item, JsonElement e)
    {
        foreach (var kind in new[] { "blocked", "parry" })
        {
            var l = e.GetProperty(kind);
            var size = l.TryGetProperty("size", out var s) ? s.GetSingle() : 1;
            var bright = l.TryGetProperty("bright", out var b) ? b.GetSingle() : 1;
            if (size is < 0.3f or > 3 || bright is < 0.2f or > 1.5f) throw new FormatException($"{item}: a size of 0.3 to 3, bright of 0.2 to 1.5");
            var name = Name(item, kind == "parry");
            _looks[name] = new Power(name, kind, Trigger.Blocked, 1, 0, 0, 0, Strikes.Target, 1, 0, 0, 0, 0, false, l.GetProperty("block").GetString()!,
                l.TryGetProperty("color", out var c) ? c.GetString() : null, 0) { Size = size, Bright = bright, UpBy = 0 };
        }
    }

    private static string Name(string item, bool parry) => $"{(parry ? "parry" : "blocked")}:{item}";

    /// <summary>The look for what a player guards with: the shield's, else the weapon's; null for a guard that is none of ours.</summary>
    public string? LookOf(string? shield, string? weapon, bool parry)
    {
        var with = string.IsNullOrEmpty(shield) ? weapon : shield;
        if (string.IsNullOrEmpty(with)) return null;
        if (with.EndsWith("_Kindled", StringComparison.OrdinalIgnoreCase)) with = with[..^8];
        if (_items.TryGetValue(with, out var item)) return Name(item, parry);
        return Families.Any(f => with.StartsWith(f, StringComparison.OrdinalIgnoreCase)) ? Name("other", parry) : null;
    }

    /// <summary>May this player's guard be seen again already? A parry always.</summary>
    public bool Take(uint who, bool parry, double now)
    {
        if (!parry && _last.TryGetValue(who, out var last) && now - last < LeastGap) return false;
        if (_last.Count >= 256) _last.Clear();
        _last[who] = now;
        return true;
    }
}
