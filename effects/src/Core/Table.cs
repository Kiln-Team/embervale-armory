using System.Numerics;
using System.Text.Json;

namespace GearEffects.Core;

/// <summary>When an effect emits: all the time, only in a swing, or only while the weapon is still.</summary>
public enum Role { Always, Swing, Rest }

/// <summary>One effect of an item, as data/effects.json says it. Places are in game space (see <see cref="EffectTable"/>).</summary>
public sealed class EffectDef
{
    public required string Id { get; init; }
    public required string Block { get; init; }
    public string Slot { get; set; } = "HandR";
    /// <summary>Metres along the slot's own axes: turns with the hand.</summary>
    public Vector3 Local { get; set; }
    /// <summary>Metres along the world's axes: does not turn.</summary>
    public Vector3 World { get; set; }
    /// <summary>Turn of the effect itself, degrees about x, y and z.</summary>
    public Vector3 Turn { get; set; }
    public string? Color { get; set; }
    public float Count { get; set; } = 1f;
    public float Size { get; set; } = 1f;
    public float Brightness { get; set; } = 1f;
    public Role Role { get; init; }
    /// <summary>Swing and Rest: the speed (m/s, against the body) where a swing starts, and where it is full.</summary>
    public float From { get; init; } = 2.5f;
    public float Full { get; init; } = 7f;
}

public sealed class ItemDef
{
    public required string Key { get; init; }
    public required IReadOnlyList<EffectDef> Effects { get; init; }
    public IReadOnlyList<Guid> Guids { get; init; } = [];
    /// <summary>Whole debug names, for items outside the name families.</summary>
    public IReadOnlyList<string> Names { get; init; } = [];
    /// <summary>A pair (one item, a weapon in each hand): its HandR effects also play at HandL.</summary>
    public bool Pair { get; init; }
}

/// <summary>Item to effects. An item is known by its debug name: a family prefix (Weapon_Trial_, Weapon_Set_, ...) and then the
/// key, alone or followed by "_something" (Weapon_Set_CagedEmber_Kindled) or a plural s; else by a whole name; else by GUID.
/// "at" is written in the weapon's own frame as in Blender's glTF (grip at the origin, y along the weapon, z to the edge);
/// the game's space is that frame mirrored in x, so x changes sign here, once.</summary>
public sealed class EffectTable
{
    private readonly Dictionary<string, ItemDef> _items = new(StringComparer.OrdinalIgnoreCase);
    private readonly Dictionary<string, ItemDef> _names = new(StringComparer.OrdinalIgnoreCase);
    private readonly Dictionary<string, ItemDef> _kindled = new(StringComparer.OrdinalIgnoreCase);
    private string[] _families = [];
    private const string Kindled = "_Kindled";

    public IReadOnlyCollection<ItemDef> Items => _items.Values;
    public IReadOnlyList<string> Families => _families;

    public ItemDef? Find(string key) => _items.GetValueOrDefault(key) ?? _kindled.GetValueOrDefault(key);

    public ItemDef? Match(string? debugName)
    {
        if (string.IsNullOrEmpty(debugName)) return null;
        if (_names.TryGetValue(debugName, out var whole)) return whole;
        foreach (var family in _families)
        {
            if (!debugName.StartsWith(family, StringComparison.OrdinalIgnoreCase)) continue;
            var rest = debugName.AsSpan(family.Length);
            var cut = rest.IndexOf('_');
            var key = (cut < 0 ? rest : rest[..cut]).ToString();
            if (cut >= 0 && rest[cut..].Equals(Kindled, StringComparison.OrdinalIgnoreCase) && _kindled.TryGetValue(key + Kindled, out var kindled)) return kindled;
            if (_items.TryGetValue(key, out var item)) return item;
            if (key.EndsWith('s') && _items.TryGetValue(key[..^1], out item)) return item;
        }
        return null;
    }

    public static EffectTable Parse(string json)
    {
        using var doc = JsonDocument.Parse(json, new JsonDocumentOptions { CommentHandling = JsonCommentHandling.Skip, AllowTrailingCommas = true });
        var root = doc.RootElement;
        var table = new EffectTable
        {
            // the longest first, so that a family that starts like another is not hidden by it
            _families = [.. Strings(root, "families").OrderByDescending(f => f.Length)],
        };
        foreach (var p in root.GetProperty("items").EnumerateObject())
        {
            var effects = new List<EffectDef>();
            foreach (var e in p.Value.GetProperty("effects").EnumerateArray())
            {
                var def = ReadEffect(p.Name, e);
                if (effects.Any(x => x.Id.Equals(def.Id, StringComparison.OrdinalIgnoreCase)))
                    throw new FormatException($"{p.Name}: two effects are called '{def.Id}'");
                effects.Add(def);
            }
            var item = new ItemDef
            {
                Key = p.Name, Effects = effects, Names = Strings(p.Value, "names"),
                Guids = [.. Strings(p.Value, "guids").Select(Guid.Parse)],
                Pair = p.Value.TryGetProperty("pair", out var pair) && pair.GetBoolean(),
            };
            if (!table._items.TryAdd(item.Key, item)) throw new FormatException($"two items are called '{item.Key}'");
            foreach (var n in item.Names)
                if (!table._names.TryAdd(n, item)) throw new FormatException($"two items claim the name '{n}'");
        }
        if (root.TryGetProperty("kindled", out var k))
        {
            // an item's own "kindled" goes before the common one, factor by factor
            float Factor(string item, string name) =>
                root.GetProperty("items").GetProperty(item).TryGetProperty("kindled", out var own) && own.TryGetProperty(name, out var o) ? o.GetSingle()
                : k.TryGetProperty(name, out var v) ? v.GetSingle() : 1f;
            foreach (var i in table._items.Values)
            {
                var (count, size, brightness) = (Factor(i.Key, "count"), Factor(i.Key, "size"), Factor(i.Key, "brightness"));
                table._kindled[i.Key + Kindled] = new ItemDef
                {
                    Key = i.Key + Kindled, Pair = i.Pair,
                    Effects = [.. i.Effects.Select(e => new EffectDef
                    {
                        Id = e.Id, Block = e.Block, Slot = e.Slot, Local = e.Local, World = e.World, Turn = e.Turn, Color = e.Color, Role = e.Role, From = e.From, Full = e.Full,
                        Count = e.Count * count, Size = e.Size * size, Brightness = e.Brightness * brightness,
                    })],
                };
            }
        }
        return table;
    }

    private static readonly HashSet<string> Known = new(StringComparer.Ordinal)
        { "id", "block", "slot", "at", "world", "turn", "color", "count", "size", "brightness", "role", "from", "full", "comment" };

    private static EffectDef ReadEffect(string item, JsonElement e)
    {
        foreach (var p in e.EnumerateObject())
            if (!Known.Contains(p.Name)) throw new FormatException($"{item}: an effect has no field '{p.Name}'");
        float Num(string name, float fallback) => e.TryGetProperty(name, out var v) ? v.GetSingle() : fallback;
        Vector3 Vec(string name)
        {
            if (!e.TryGetProperty(name, out var v)) return default;
            if (v.GetArrayLength() != 3) throw new FormatException($"{item}: '{name}' needs three numbers");
            return new Vector3(v[0].GetSingle(), v[1].GetSingle(), v[2].GetSingle());
        }
        var at = Vec("at");
        var def = new EffectDef
        {
            Id = e.GetProperty("id").GetString()!, Block = e.GetProperty("block").GetString()!,
            Slot = e.TryGetProperty("slot", out var s) ? s.GetString()! : "HandR",
            Local = new Vector3(-at.X, at.Y, at.Z), World = Vec("world"), Turn = Vec("turn"),
            Color = e.TryGetProperty("color", out var c) ? c.GetString() : null,
            Count = Num("count", 1f), Size = Num("size", 1f), Brightness = Num("brightness", 1f),
            Role = e.TryGetProperty("role", out var r) ? Enum.Parse<Role>(r.GetString()!, ignoreCase: true) : Role.Always,
            From = Num("from", 2.5f), Full = Num("full", 7f),
        };
        if (def.Full <= def.From || def.From < 0) throw new FormatException($"{item}/{def.Id}: 'full' must be above 'from'");
        return def;
    }

    private static List<string> Strings(JsonElement e, string name)
    {
        var list = new List<string>();
        if (e.TryGetProperty(name, out var a)) foreach (var v in a.EnumerateArray()) list.Add(v.GetString()!);
        return list;
    }
}
