using System.Globalization;
using System.Numerics;

namespace GearEffects.Core;

/// <summary>What /gearfx has changed in one game. Changes of places go into the table itself.</summary>
public sealed class Tuning
{
    public bool On { get; set; } = true;
    public Strength Strength { get; set; } = Strength.Flashy;
    /// <summary>The player wears their cloak where it is seen.</summary>
    public bool Cloak { get; set; } = true;
    /// <summary>Item keys shown on the player's own character whatever it holds.</summary>
    public List<string> Forced { get; } = [];
    /// <summary>Follow the slot frame by frame (PlayAt and Move) in place of the game's own attachment (PlayOn).</summary>
    public bool Track { get; set; }
}

/// <summary>The part of /gearfx that changes one player's own game. Returns what to say; throws FormatException with the reason
/// for a refusal. The server runs a line on its own copy first (to answer at once), then the player's game runs it.</summary>
public static class Control
{
    public const string Usage = "list | on | off | cloak on|off | force <item>|off | strength subtle|normal|flashy | offset <item> <effect> [world] <x> <y> <z> | turn <item> <effect> <x> <y> <z> | " +
                                "slot <item> <effect> <slot> | color <item> <effect> #rrggbb|off | size|count|brightness <item> <effect> <factor> | mode attach|track | reload | probe | drawn auto|off";

    public static string Run(string[] a, EffectTable table, Tuning tuning, Func<string, bool> slotExists)
    {
        string Arg(int i) => i < a.Length ? a[i] : throw new FormatException($"something is missing. {Usage}");
        ItemDef Item(string key) => table.Find(key) ?? table.Match(key) ?? throw new FormatException($"no item '{key}': {string.Join(", ", table.Items.Select(i => i.Key))}");
        (ItemDef, EffectDef) Effect()
        {
            var item = Item(Arg(1));
            return (item, item.Effects.FirstOrDefault(e => e.Id.Equals(Arg(2), StringComparison.OrdinalIgnoreCase))
                          ?? throw new FormatException($"{item.Key} has no effect '{Arg(2)}': {string.Join(", ", item.Effects.Select(e => e.Id))}"));
        }
        float Num(string text, float min, float max) =>
            float.TryParse(text, NumberStyles.Float, CultureInfo.InvariantCulture, out var v) && v >= min && v <= max
                ? v : throw new FormatException($"'{text}' is not a number from {F(min)} to {F(max)} (write 0.25)");
        Vector3 Vec(int i, float limit) => new(Num(Arg(i), -limit, limit), Num(Arg(i + 1), -limit, limit), Num(Arg(i + 2), -limit, limit));

        switch (Arg(0).ToLowerInvariant())
        {
            case "on": tuning.On = true; return "effects on";
            case "off": tuning.On = false; return "effects off (your game only) until /gearfx on";
            case "cloak":
                tuning.Cloak = Arg(1).ToLowerInvariant() switch { "on" => true, "off" => false, _ => throw new FormatException("say cloak on or cloak off") };
                return tuning.Cloak ? "cloak on: your cloak goes to the first ring slot and shows" : "cloak off: your cloak goes to the second ring slot, out of sight, and still gives its bonus";
            case "force":
            {
                if (Arg(1).Equals("off", StringComparison.OrdinalIgnoreCase)) { tuning.Forced.Clear(); return "force off: the equipment decides again"; }
                var item = Item(Arg(1));
                if (!tuning.Forced.Contains(item.Key)) tuning.Forced.Add(item.Key);
                return $"forced on your character: {string.Join(", ", tuning.Forced)}";
            }
            case "strength":
                if (!Enum.TryParse<Strength>(Arg(1), ignoreCase: true, out var s) || !Enum.IsDefined(s)) throw new FormatException("say subtle, normal or flashy");
                tuning.Strength = s;
                return $"strength {s.ToString().ToLowerInvariant()}";
            case "offset":
            {
                var (item, e) = Effect();
                var world = Arg(3).Equals("world", StringComparison.OrdinalIgnoreCase);
                var v = Vec(world ? 4 : 3, 5);
                // the table's "at" (glTF frame) is mirrored in x against the game's space; the command speaks the table's language
                if (world) e.World = v; else e.Local = new Vector3(-v.X, v.Y, v.Z);
                return Describe(item, e);
            }
            case "turn": { var (item, e) = Effect(); e.Turn = Vec(3, 360); return Describe(item, e); }
            case "slot":
            {
                var (item, e) = Effect();
                if (!slotExists(Arg(3))) throw new FormatException($"no slot '{Arg(3)}': Root, Head, Chest, Pelvis, HandR, HandL, HandPalmR, HandPalmL, ArmL, Block, KneeR, KneeL, FootR, FootL, Generic00 to Generic19");
                e.Slot = Arg(3);
                return Describe(item, e);
            }
            case "color":
            {
                var (item, e) = Effect();
                if (Arg(3).Equals("off", StringComparison.OrdinalIgnoreCase)) e.Color = null;
                else if (TryColor(Arg(3), out _)) e.Color = Arg(3);
                else throw new FormatException("write a colour as #ff8a2a, or off");
                return Describe(item, e);
            }
            case "size": { var (item, e) = Effect(); e.Size = Num(Arg(3), 0, 8); return Describe(item, e); }
            case "count": { var (item, e) = Effect(); e.Count = Num(Arg(3), 0, 1.5f); return Describe(item, e); }
            case "brightness": { var (item, e) = Effect(); e.Brightness = Num(Arg(3), 0, 8); return Describe(item, e); }
            case "mode":
                tuning.Track = Arg(1).ToLowerInvariant() switch { "attach" => false, "track" => true, _ => throw new FormatException("say attach or track") };
                return tuning.Track ? "mode track: the mod moves every effect to the hand itself, frame by frame" : "mode attach: the game keeps every effect on the hand";
            default: throw new FormatException($"unknown '{a[0]}'. {Usage}");
        }
    }

    /// <summary>An effect as its line in data/effects.json, ready to copy there.</summary>
    public static string Describe(ItemDef item, EffectDef e) =>
        $"{item.Key}/{e.Id}: block {e.Block}, role {e.Role.ToString().ToLowerInvariant()}, \"slot\": \"{e.Slot}\", \"at\": [{F(-e.Local.X)}, {F(e.Local.Y)}, {F(e.Local.Z)}]" +
        (e.World == default ? "" : $", \"world\": [{F(e.World.X)}, {F(e.World.Y)}, {F(e.World.Z)}]") + (e.Turn == default ? "" : $", \"turn\": [{F(e.Turn.X)}, {F(e.Turn.Y)}, {F(e.Turn.Z)}]") +
        (e.Color is null ? "" : $", \"color\": \"{e.Color}\"") + (e.Count == 1 ? "" : $", \"count\": {F(e.Count)}") +
        (e.Size == 1 ? "" : $", \"size\": {F(e.Size)}") + (e.Brightness == 1 ? "" : $", \"brightness\": {F(e.Brightness)}");

    public static bool TryColor(string text, out (byte R, byte G, byte B) c)
    {
        c = default;
        if (text.Length != 7 || text[0] != '#' || !uint.TryParse(text.AsSpan(1), NumberStyles.AllowHexSpecifier, CultureInfo.InvariantCulture, out var v)) return false;
        c = ((byte)(v >> 16), (byte)(v >> 8), (byte)v);
        return true;
    }

    public static string F(float v) => (v == 0 ? 0f : v).ToString("0.###", CultureInfo.InvariantCulture);
}
