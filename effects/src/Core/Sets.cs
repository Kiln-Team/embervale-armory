using System.Text.Json;

namespace GearEffects.Core;

/// <summary>Which armour pieces belong to which set, and the buff for 3 and for 5 of them (data/sets.json).</summary>
public sealed class SetTable
{
    public sealed record Tier(int Pieces, Guid Buff);
    public sealed record GearSet(string Key, string Name, IReadOnlyList<Tier> Tiers);

    private readonly Dictionary<string, GearSet> _pieces = new(StringComparer.OrdinalIgnoreCase);
    public IReadOnlyList<GearSet> Sets { get; private init; } = [];

    public static SetTable Parse(string json)
    {
        using var doc = JsonDocument.Parse(json);
        var sets = new List<GearSet>();
        var table = new SetTable { Sets = sets };
        foreach (var s in doc.RootElement.GetProperty("sets").EnumerateArray())
        {
            var tiers = s.GetProperty("tiers").EnumerateArray().Select(t => new Tier(t.GetProperty("pieces").GetInt32(), t.GetProperty("buff").GetGuid()))
                .OrderByDescending(t => t.Pieces).ToArray();
            var set = new GearSet(s.GetProperty("key").GetString()!, s.GetProperty("name").GetString()!, tiers);
            sets.Add(set);
            foreach (var p in s.GetProperty("pieces").EnumerateArray())
                if (!table._pieces.TryAdd(p.GetString()!, set)) throw new FormatException($"{p.GetString()} is in two sets");
        }
        return table;
    }

    /// <summary>The set of an item's debug name; a Kindled piece counts as the piece it was made from.</summary>
    public GearSet? SetOf(string? item)
    {
        if (string.IsNullOrEmpty(item)) return null;
        const string kindled = "_Kindled";
        if (item.EndsWith(kindled, StringComparison.OrdinalIgnoreCase)) item = item[..^kindled.Length];
        return _pieces.GetValueOrDefault(item);
    }

    /// <summary>What the worn armour gives, one name per slot: the highest tier reached. Five slots, so never two sets at once.</summary>
    public (GearSet Set, Tier Tier)? Reached(IEnumerable<string?> worn)
    {
        foreach (var g in worn.Select(SetOf).OfType<GearSet>().GroupBy(s => s).OrderByDescending(g => g.Count()))
            if (g.Key.Tiers.FirstOrDefault(t => g.Count() >= t.Pieces) is { } tier) return (g.Key, tier);
        return null;
    }
}
