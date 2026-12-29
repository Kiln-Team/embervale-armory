using System.Numerics;
using System.Reflection;
using System.Runtime.CompilerServices;
using System.Text.Json;
using GearEffects;
using GearEffects.Core;
using Kiln;

var root = Path.GetFullPath(Path.Combine(Here(), ".."));
var tableText = File.ReadAllText(Path.Combine(root, "data", "effects.json"));
var table = EffectTable.Parse(tableText);
int passed = 0, failed = 0;

// ---- the set bonuses ----
var sets = SetTable.Parse(File.ReadAllText(Path.Combine(root, "data", "sets.json")));
string Tier(params string?[] worn) => sets.Reached(worn) is { } r ? $"{r.Set.Key} {r.Tier.Pieces}" : "none";
Test("3 and 5 pieces of a set reach its tiers; a Kindled piece counts", () =>
{
    string h = "Armor_Set_NoonLionHelm", c = "Armor_Set_NoonLionCuirass", g = "Armor_Set_NoonLionGauntlets", l = "Armor_Set_NoonLionLeggings", f = "Armor_Set_NoonLionGreaves";
    Equal("none", Tier(h, c, null, null, null)); Equal("noonlion 3", Tier(h, c, g, null, null)); Equal("noonlion 3", Tier(h, c, g, l, null));
    Equal("noonlion 5", Tier(h, c, g, l, f)); Equal("noonlion 5", Tier(h + "_Kindled", c, g + "_Kindled", l, f));
    Equal("noonlion 3", Tier(h, c, g, "Armor_Set_WolfskinLeggings", "Armor_Set_WolfskinGreaves"));
    Equal("none", Tier("Armor_Set_NoonLionCloak", h, c, "", "Armor_T1_Warrior_DPS_Boots"));
});
Test("a cloak hides as the glide starts and shows 150 ms after it, at once on death or when it comes off", () =>
{
    Equal(965966202u, GlideRule.ItemIdOf("24b457b7-1552-45ed-a1e2-4ae2564ac92c"));      // the id the game's own data has for this clasp
    var r = new GlideRule();
    Equal(false, r.Step(false, true, true, 0)); Equal(true, r.Step(true, true, true, 10)); Equal(true, r.Hidden); Equal(false, r.Step(true, true, true, 5000));
    Equal(false, r.Step(false, true, true, 5100)); Equal(false, r.Step(true, true, true, 5120)); Equal(true, r.Hidden);      // a short gap changes nothing
    Equal(false, r.Step(false, true, true, 5200)); Equal(true, r.Step(false, true, true, 5270)); Equal(false, r.Hidden); Equal(false, r.Step(false, true, true, 5280));
    r.Step(true, true, true, 6000); Equal(true, r.Step(true, true, false, 6010)); Equal(false, r.Hidden);
    r = new(); r.Step(true, true, true, 0); Equal(true, r.Step(true, false, true, 10)); Equal(false, r.Hidden);
    r = new(); Equal(false, r.Step(true, false, true, 0));
});
Test("our cloaks are known by name, the Flameguard's too", () =>
{
    foreach (var n in new[] { "Armor_Set_NoonLionCloak", "Armor_Set_NoonLionCloak_Kindled", "Armor_Flameguard_Cloak", "Armor_Flameguard_Cloak_Kindled" }) Equal(true, GlideRule.IsCloak(n));
    foreach (var n in new[] { "Armor_Ring_T1", "", null }) Equal(false, GlideRule.IsCloak(n));
});
Test("every set has five pieces that reach both tiers, and every buff is in the data pack", () =>
{
    using var data = JsonDocument.Parse(File.ReadAllText(Path.Combine(root, "data", "sets.json")));
    using var pack = JsonDocument.Parse(File.ReadAllText(Path.Combine(root, "content", "set_bonuses.json")));
    var buffs = pack.RootElement.GetProperty("buffs").GetProperty("add").EnumerateArray().Select(b => b.GetProperty("guid").GetGuid()).ToHashSet();
    Equal(38, sets.Sets.Count); Equal(76, buffs.Count);
    foreach (var s in data.RootElement.GetProperty("sets").EnumerateArray())
    {
        var p = s.GetProperty("pieces").EnumerateArray().Select(x => x.GetString()).ToArray(); var key = s.GetProperty("key").GetString();
        Equal(5, p.Length, key); Equal(key + " 5", Tier(p)); Equal(key + " 3", Tier(p[..3]));
    }
    foreach (var t in sets.Sets.SelectMany(s => s.Tiers)) True(buffs.Remove(t.Buff), $"{t.Buff} is not in the pack");
});

// ---- the powers of the full sets ----
var powers = PowerTable.Parse(File.ReadAllText(Path.Combine(root, "data", "powers.json")));
Power Pow(string rest) => PowerTable.Parse($$"""{"powers":[{"set":"x","name":"X","block":"b",{{rest}}}]}""")["x"];
Test("every fighting set has a power, no farmer has one, and every block it plays exists", () =>
{
    var read = new JsonDocumentOptions { CommentHandling = JsonCommentHandling.Skip, AllowTrailingCommas = true };
    var known = Directory.GetFiles(Path.Combine(root, "blocks"), "*.json")
        .SelectMany(f => JsonDocument.Parse(File.ReadAllText(f), read).RootElement.GetProperty("vfx").EnumerateObject().Select(b => b.Name)).ToHashSet();
    var work = new[] { "harvest", "copperwarden", "steppewarden", "oasis", "snowdrift", "lilypad" };
    foreach (var s in sets.Sets) Equal(!work.Contains(s.Key), powers.ContainsKey(s.Key), s.Key);
    Equal(32, powers.Count); Equal(32, powers.Values.Select(p => p.Name).Distinct().Count());
    foreach (var p in powers.Values) True(known.Contains(p.Block), $"{p.Set}: no block {p.Block}");
});
Test("a kill power goes off on a kill only, and waits for its cooldown", () =>
{
    var p = Pow("\"on\":\"kill\",\"heal\":0.1,\"cooldown\":3"); var c = new PowerClock();
    True(!c.OnBlow(p, new Blow(false, true, 0.5f), 10), "a crit is no kill"); True(c.OnBlow(p, new Blow(true, false, 0), 10), "the kill");
    True(!c.OnBlow(p, new Blow(true, false, 0), 12.9), "too early"); Equal(0.5, c.ReadyIn(p, 12.5)); True(c.OnBlow(p, new Blow(true, false, 0), 13), "ready again");
});
Test("each fifth hit counts, and a change of set starts the count anew", () =>
{
    var p = Pow("\"on\":\"hit\",\"every\":5,\"burst\":10"); var c = new PowerClock(); var hit = new Blow(false, false, 0.9f);
    Equal("....X....X", string.Concat(Enumerable.Range(0, 10).Select(_ => c.OnBlow(p, hit, 0) ? 'X' : '.')));
    for (var i = 0; i < 4; i++) c.OnBlow(p, hit, 0);
    c.OnBlow(p with { Set = "y" }, hit, 0); True(!c.OnBlow(p, hit, 0), "the count of the other set does not go on");
});
Test("a killing blow counts as a hit; a power that strikes the target waits for a living one", () =>
{
    var kill = new Blow(true, false, 0); var hit = new Blow(false, false, 0.9f);
    var heal = Pow("\"on\":\"hit\",\"every\":5,\"heal\":0.03"); var c = new PowerClock();
    Equal("....X....X", string.Concat(Enumerable.Range(0, 10).Select(_ => c.OnBlow(heal, kill, 0) ? 'X' : '.')));
    var burst = Pow("\"on\":\"hit\",\"every\":3,\"burst\":10"); c = new PowerClock();
    for (var i = 0; i < 5; i++) True(!c.OnBlow(burst, kill, 0), "nobody left to strike"); True(c.OnBlow(burst, hit, 0), "the next living one"); True(!c.OnBlow(burst, hit, 0), "and the count starts anew");
    var low = Pow("\"on\":\"hit\",\"below\":0.2,\"heal\":0.05"); True(!new PowerClock().OnBlow(low, kill, 0), "a kill is no hit on a weak enemy");
});
Test("a finishing blow wants a target that is low and still alive", () =>
{
    var p = Pow("\"on\":\"hit\",\"below\":0.2,\"burst\":10"); var c = new PowerClock();
    True(!c.OnBlow(p, new Blow(false, false, 0.2f), 0), "at the mark"); True(!c.OnBlow(p, new Blow(true, false, 0f), 0), "dead already"); True(c.OnBlow(p, new Blow(false, false, 0.19f), 0), "low");
});
Test("being hit, falling low and dying are three different things", () =>
{
    var hurt = Pow("\"on\":\"hurt\",\"burst\":5,\"cooldown\":8"); var low = Pow("\"on\":\"low\",\"below\":0.35,\"heal\":0.3,\"cooldown\":90"); var dying = Pow("\"on\":\"dying\",\"heal\":0.3,\"cooldown\":300");
    var c = new PowerClock();
    True(!c.OnHurt(hurt, 0.9f, false, 0), "a fall"); True(!c.OnHurt(hurt, 0f, true, 0), "the last hit"); True(c.OnHurt(hurt, 0.9f, true, 0), "a hit");
    c = new PowerClock(); True(!c.OnHurt(low, 0.35f, true, 0), "not under"); True(c.OnHurt(low, 0.3f, false, 0), "a fall counts here"); True(!c.OnHurt(low, 0.1f, true, 89), "cooldown");
    c = new PowerClock(); True(!c.OnHurt(dying, 0.01f, true, 0), "alive"); True(c.OnDying(dying, 0), "saved"); True(!c.OnDying(dying, 299), "once in five minutes"); True(c.OnDying(dying, 300), "again"); True(!c.OnDying(low, 900), "not its trigger");
});
Test("one swing through a crowd is one trigger, and a critical hit right after an ordinary one still counts for a critical power", () =>
{
    var g = new SwingGate(); Blow hit = new(false, false, .5f), crit = new(false, true, .5f), kill = new(true, false, 0);
    True(g.Take(1, hit, Trigger.Hit, 0), "first"); True(!g.Take(1, hit, Trigger.Hit, .2), "same swing"); True(g.Take(2, hit, Trigger.Hit, .2), "somebody else"); True(g.Take(1, kill, Trigger.Kill, .2), "a kill always"); True(g.Take(1, hit, Trigger.Hit, .3), "next swing");
    g = new SwingGate(); True(!g.Take(1, hit, Trigger.Crit, 0), "no crit"); True(g.Take(1, crit, Trigger.Crit, .1), "the crit after it"); True(!g.Take(1, crit, Trigger.Crit, .2), "same swing");
});
Test("a cooldown stays with the person: not with the entity id, which goes to the next who joins", () =>
{
    var c = new WearerClocks(); var p = Pow("\"on\":\"dying\",\"heal\":0.3,\"cooldown\":300");
    True(c.Of("A", 7).OnDying(p, 0), "A is saved"); True(c.Of("B", 7).OnDying(p, 5), "B, on A's old id, is saved too"); True(!c.Of("A", 9).OnDying(p, 6), "A comes back on another id and still waits");
    True(c.Of(null, 3).OnDying(p, 0), "no name yet"); True(!c.Of("", 3).OnDying(p, 1), "the same one"); 
});
Test("taking the set off and on does not end a cooldown", () =>
{
    var p = Pow("\"on\":\"dying\",\"heal\":0.3,\"cooldown\":300"); var c = new PowerClock();
    True(c.OnDying(p, 0), "first"); c.OnBlow(Pow("\"on\":\"kill\",\"mana\":5") with { Set = "y" }, new Blow(true, false, 0), 1); True(!c.OnDying(p, 2), "still waits");
});
Test("a power that does nothing or has a wrong number is refused", () =>
{
    foreach (var bad in new[] { "\"on\":\"kill\"", "\"on\":\"kill\",\"heal\":2", "\"on\":\"low\",\"heal\":0.3,\"cooldown\":90", "\"on\":\"dying\",\"heal\":0.3", "\"on\":\"kill\",\"burst\":5,\"strikes\":\"near\"" })
    {
        var refused = false; try { Pow(bad); } catch (FormatException) { refused = true; }
        True(refused, bad);
    }
});

// ---- blocks and parries ----
Test("a blocked hit sets a tank's power off, a parry only those that wait for a guard", () =>
{
    var hurt = Pow("\"on\":\"hurt\",\"burst\":5,\"cooldown\":8"); var c = new PowerClock();
    True(!c.OnGuard(hurt, true, 0), "a parry is no hit"); True(c.OnGuard(hurt, false, 0), "a blocked hit is"); True(!c.OnHurt(hurt, .5f, true, 7), "one cooldown for both"); True(c.OnHurt(hurt, .5f, true, 8), "ready");
    var fourth = Pow("\"on\":\"blocked\",\"every\":4,\"burst\":5,\"strikes\":\"near\",\"radius\":5"); c = new PowerClock(); True(fourth.Taken, "nobody is left out of the burst");
    Equal("...X...X", string.Concat(Enumerable.Range(0, 8).Select(i => c.OnGuard(fourth, i % 2 == 0, i) ? 'X' : '.'))); True(!c.OnHurt(fourth, .5f, true, 9), "an open hit is no block");
    var parry = Pow("\"on\":\"parry\",\"stamina\":5"); c = new PowerClock(); True(!c.OnGuard(parry, false, 0), "a block is no parry"); True(c.OnGuard(parry, true, 0), "a parry");
    foreach (var other in new[] { "\"on\":\"low\",\"below\":0.3,\"heal\":0.1,\"cooldown\":60", "\"on\":\"hit\",\"heal\":0.1", "\"on\":\"dying\",\"heal\":0.1,\"cooldown\":60" }) True(!new PowerClock().OnGuard(Pow(other), false, 0), other);
});
var guards = GuardTable.Parse(File.ReadAllText(Path.Combine(root, "data", "guards.json")));
Test("a guard shows its shield's look, else its weapon's, and nothing for what is not ours", () =>
{
    Equal("blocked:Weapon_Set_OldSea", guards.LookOf("Weapon_Set_OldSea", "Weapon_Set_Any", false)); Equal("parry:Weapon_Set_OldSea", guards.LookOf("weapon_set_oldsea_Kindled", null, true));
    Equal("parry:other", guards.LookOf(null, "Weapon_Set_HowlerAxe", true)); Equal("blocked:other", guards.LookOf("", "Weapon_Flameguard_Scythe_Kindled", false));
    foreach (var (s, w) in new (string?, string?)[] { (null, null), ("Shield_T1_Wood", "Weapon_Set_HowlerAxe"), (null, "Weapon_T5_2H_Daggers") }) Equal(null, guards.LookOf(s, w, false));
    True(guards.Take(1, false, 0), "first"); True(!guards.Take(1, false, .1), "too soon"); True(guards.Take(1, true, .1), "a parry always"); True(guards.Take(2, false, .1), "somebody else"); True(guards.Take(1, false, .3), "again");
});
Test("every guard's look exists, sits where it is told, and has a name of its own beside the powers", () =>
{
    foreach (var l in guards.Looks.Values) { True(File.Exists(Path.Combine(root, "blocks", l.Block + ".json")), l.Block); Equal(0.0, l.Up); True(l.Color is null || Control.TryColor(l.Color, out _), l.Color ?? ""); True(l.Set.Length <= 64, l.Set); }
    Equal(powers.Count + guards.Looks.Count, powers.Concat(guards.Looks).ToDictionary().Count); Equal(2 * guards.Items.Count + 2, guards.Looks.Count);
});

// ---- which item is which ----
Test("both name families, endings and plurals reach the item", () =>
{
    foreach (var n in new[] { "Weapon_Trial_CagedEmber", "Weapon_Set_CagedEmber", "weapon_set_cagedember", "Weapon_Set_CagedEmber_Timeworn", "Weapon_Set_CagedEmbers" })
        Equal("CagedEmber", table.Match(n)?.Key, n);
    Equal("ArmillarySun", table.Match("Weapon_MaceTrial_ArmillarySun")?.Key);
    Equal("HowlerAxe", table.Match("Weapon_AxeTrial_HowlerAxe")?.Key);
    Equal("TwinHowler", table.Match("Weapon_Set_TwinHowler")?.Key);
    foreach (var (n, k) in new[] { ("Weapon_Flameguard_MorningStar_Timeworn", "MorningStar"), ("Weapon_Flameguard_Flail", "Flail"), ("Armor_Flameguard_Helmet_Kindled", "Helmet_Kindled"), ("Weapon_Flameguard_Falchion", null), ("Armor_Homesteader_Helmet", null) })
        Equal(k, table.Match(n)?.Key, n);
});
Test("a kindled piece has the same effects, stronger", () =>
{
    var t = EffectTable.Parse("""{"families":["A_"],"kindled":{"count":2,"size":1.5,"brightness":3},"items":{"X":{"pair":true,"effects":[{"id":"a","block":"b","at":[1,2,3],"role":"swing","from":1,"full":4,"count":0.5,"brightness":0.5,"color":"red"}]}}}""");
    var k = t.Match("A_X_Kindled")!; var e = k.Effects[0]; var plain = t.Match("A_X")!.Effects[0];
    Equal("X_Kindled", k.Key); True(k.Pair, "the pair is lost"); True(ReferenceEquals(k, t.Find("X_Kindled")), "found by its key");
    Equal(1f, e.Count); Equal(1.5f, e.Size); Equal(1.5f, e.Brightness); Equal(0.5f, plain.Count);
    Equal((plain.Id, plain.Block, plain.Slot, plain.Local, plain.Role, plain.From, plain.Full, plain.Color), (e.Id, e.Block, e.Slot, e.Local, e.Role, e.From, e.Full, e.Color));
    Equal(1, t.Items.Count); Equal("X", t.Match("A_X_Timeworn")?.Key);
    Equal("X", EffectTable.Parse("""{"families":["A_"],"items":{"X":{"effects":[]}}}""").Match("A_X_Kindled")?.Key);
    Equal("CagedEmber_Kindled", table.Match("Weapon_Set_CagedEmber_Kindled")?.Key);
});
Test("an item may say its own kindled factors; what it leaves out is the common one", () =>
{
    var t = EffectTable.Parse("""{"families":["A_"],"kindled":{"count":2,"size":1.5,"brightness":3},"items":{"X":{"kindled":{"brightness":1},"effects":[{"id":"a","block":"b"}]},"Y":{"effects":[{"id":"a","block":"b"}]}}}""");
    var e = t.Match("A_X_Kindled")!.Effects[0]; Equal((2f, 1.5f, 1f), (e.Count, e.Size, e.Brightness)); Equal(3f, t.Match("A_Y_Kindled")!.Effects[0].Brightness);
});
Test("other items reach nothing", () =>
{
    foreach (var n in new[] { null, "", "Weapon_T1_1H_Mace_Craft", "Weapon_Flameguard_Falchion", "Weapon_Set_", "Weapon_Set_Caged", "Weapon_Set_CagedEmberX", "CagedEmber", "Visuals_Weapon_Set_CagedEmber" })
        Equal(null, table.Match(n)?.Key, n);
});
Test("a whole name wins, and a doubled name is refused", () =>
{
    var t = EffectTable.Parse("""{"families":["A_"],"items":{"X":{"names":["A_Y"],"effects":[]},"Y":{"effects":[]}}}""");
    Equal("X", t.Match("A_Y")?.Key);
    Throws(() => EffectTable.Parse("""{"items":{"X":{"names":["N"],"effects":[]},"Y":{"names":["N"],"effects":[]}}}"""));
    Throws(() => EffectTable.Parse("""{"items":{"X":{"effects":[{"id":"a","block":"b","offset":[0,0,0]}]}}}"""));
    Throws(() => EffectTable.Parse("""{"items":{"X":{"effects":[{"id":"a","block":"b"},{"id":"A","block":"c"}]}}}"""));
});
Test("every weapon the trial and set packs define has effects", () =>
{
    var names = new List<string>();
    foreach (var f in new[] { "weapons_trial", "sets_v1" })
    {
        var path = Path.Combine(root, "..", "sets", f, "gen_pack.py");
        if (File.Exists(path)) names.AddRange(System.Text.RegularExpressions.Regex.Matches(File.ReadAllText(path), "\"(Weapon_(?:Trial|Set)_[A-Za-z]+)\"").Select(m => m.Groups[1].Value));
    }
    True(names.Count >= 11, $"only {names.Count} names found");
    foreach (var n in names) True(table.Match(n) is { Effects.Count: > 0 }, n);
});
Test("glTF places become the game's: x mirrored", () =>
{
    var e = table.Find("ZenithTalon")!.Effects[0];
    Equal(new Vector3(-0.03f, 0.98f, 0f), e.Local);
    True(Control.Describe(table.Find("ZenithTalon")!, e).Contains("\"at\": [0.03, 0.98, 0]"), "describe speaks glTF");
});
Test("the table's blocks, slots, colours and GUIDs are real", () =>
{
    using var blocks = JsonDocument.Parse(File.ReadAllText(Path.Combine(root, "blocks", "gear_effects.json")));
    var vfx = blocks.RootElement.GetProperty("vfx");
    var guids = new HashSet<Guid>();
    foreach (var i in table.Items)
    {
        foreach (var g in i.Guids) True(guids.Add(g), $"{g} twice");
        foreach (var e in i.Effects)
        {
            True(vfx.TryGetProperty(e.Block, out _), $"{i.Key}: no block {e.Block}");
            True(Enum.TryParse<Slot>(e.Slot, out var s) && Enum.IsDefined(s), $"{i.Key}: no slot {e.Slot}");
            True(e.Color is null || Control.TryColor(e.Color, out _), $"{i.Key}: colour {e.Color}");
        }
    }
});
Test("the installed Kiln reads every block, and no emitter can overfill or spawn too fast", () =>
{
    var options = (JsonSerializerOptions)typeof(VfxBlock).Assembly.GetType("Kiln.BlockJson", true)!
        .GetProperty("SharedOptions", BindingFlags.Static | BindingFlags.NonPublic | BindingFlags.Public)!.GetValue(null)!;
    using var blocks = JsonDocument.Parse(File.ReadAllText(Path.Combine(root, "blocks", "gear_effects.json")));
    foreach (var b in blocks.RootElement.GetProperty("vfx").EnumerateObject())
    {
        True(b.Value.Deserialize<VfxBlock>(options) is not null, b.Name);
        foreach (var p in b.Value.GetProperty("particles").EnumerateArray())
        {
            var life = p.GetProperty("lifetime");
            var longest = life.ValueKind == JsonValueKind.Array ? life[1].GetSingle() : life.GetSingle();
            var rate = p.TryGetProperty("rate", out var r) ? r.GetSingle() : 0; var burst = p.TryGetProperty("burst", out var n) ? n.GetInt32() : 0;
            True(rate > 0 || burst > 0, $"{b.Name}: an emitter without particles"); True(b.Name.StartsWith("power_") == (rate == 0), $"{b.Name}: a power is a one-shot, all else runs on");
            True(burst + rate * longest <= p.GetProperty("maxCount").GetInt32(), $"{b.Name}: maxCount too small");
            True(rate / 24 <= 64, $"{b.Name}: over 64 a tick");
        }
    }
});

Test("the installed Kiln reads every copied effect, its files are here, and it ends by itself", () =>
{
    var options = (JsonSerializerOptions)typeof(VfxBlock).Assembly.GetType("Kiln.BlockJson", true)!
        .GetProperty("SharedOptions", BindingFlags.Static | BindingFlags.NonPublic | BindingFlags.Public)!.GetValue(null)!;
    var files = Directory.GetFiles(Path.Combine(root, "blocks"), "power_*.json");
    Equal(powers.Values.Concat(guards.Looks.Values).Select(p => p.Block).Distinct().Count(), files.Length);
    foreach (var f in files)
    {
        var text = File.ReadAllText(f);
        foreach (System.Text.RegularExpressions.Match m in System.Text.RegularExpressions.Regex.Matches(text, "\"((vfx|shaders)/[^\"]+)\"")) True(File.Exists(Path.Combine(root, m.Groups[1].Value)), $"{f}: no {m.Groups[1].Value}");
        using var d = JsonDocument.Parse(text, new JsonDocumentOptions { CommentHandling = JsonCommentHandling.Skip, AllowTrailingCommas = true });
        foreach (var b in d.RootElement.GetProperty("vfx").EnumerateObject())
        {
            True(b.Value.Deserialize<VfxBlock>(options) is not null, b.Name);
            foreach (var p in b.Value.GetProperty("particles").EnumerateArray()) True(!p.TryGetProperty("rate", out _) || p.TryGetProperty("duration", out _) || b.Value.TryGetProperty("duration", out _), $"{b.Name}: a layer that never ends");
        }
    }
});

// ---- drawn or put away ----
Test("an empty impact slot only counts once the slot was seen filled", () =>
{
    var g = new DrawnGate();
    for (var i = 0; i < 5; i++) True(g.IsDrawn(7, 0, DrawnMode.Auto), "not proved: the selected weapon counts");
    True(g.IsDrawn(7, 7, DrawnMode.Auto), "filled");
    True(g.IsDrawn(7, 0, DrawnMode.Auto), "empty once: a swap");
    True(!g.IsDrawn(7, 0, DrawnMode.Auto), "empty twice: put away");
    True(!g.IsDrawn(7, 0, DrawnMode.Auto), "stays put away");
    True(g.IsDrawn(7, 7, DrawnMode.Auto), "drawn again at once");
    True(!g.IsDrawn(0, 7, DrawnMode.Auto), "nothing selected");
    True(g.IsDrawn(7, null, DrawnMode.Auto), "unreadable");
    g.IsDrawn(7, 0, DrawnMode.Auto); g.IsDrawn(7, 0, DrawnMode.Auto);
    True(g.IsDrawn(7, 0, DrawnMode.Off), "check off");
});

// ---- start and stop ----
PlayerGear Me(byte epoch, params string[] items) => new(1, epoch, items);
Dictionary<EffectKey, EffectSpec> Want(Strength s, params PlayerGear[] p)
{
    var d = new Dictionary<EffectKey, EffectSpec>();
    Wanted.Build(d, p, table, s);
    return d;
}
Test("draw, hold, put away: one start and one stop each", () =>
{
    var (f, r) = New();
    var on = Want(Strength.Flashy, Me(1, "TwinHowler"));
    for (var t = 0; t < 100; t++) r.Update(t / 60.0, on);
    Equal(4, f.Alive.Count); Equal(4, f.Plays);
    r.Update(2, Want(Strength.Flashy, Me(1)));
    Equal(0, f.Alive.Count); Equal(4, f.Stops); Equal(4, f.Plays);
});
Test("a swap ends the one and starts the other", () =>
{
    var (f, r) = New();
    r.Update(0, Want(Strength.Flashy, Me(1, "TwinHowler")));
    r.Update(1, Want(Strength.Flashy, Me(1, "CagedEmber")));
    True(f.Alive.Values.All(k => k.Item == "CagedEmber") && f.Alive.Count == 3, "only the flail's");
});
Test("teleport, strength and a moved place start anew, never double", () =>
{
    var (f, r) = New();
    r.Update(0, Want(Strength.Flashy, Me(1, "ArmillarySun")));
    r.Update(1, Want(Strength.Flashy, Me(2, "ArmillarySun")));
    Equal(4, f.Plays); Equal(2, f.Alive.Count);
    r.Update(2, Want(Strength.Subtle, Me(2, "ArmillarySun")));
    Equal(6, f.Plays); Equal(2, f.Alive.Count);
    var orb = table.Find("ArmillarySun")!.Effects[0];
    var was = orb.Local;
    orb.Local = new(0, 1, 0);
    r.Update(3, Want(Strength.Subtle, Me(2, "ArmillarySun")));
    orb.Local = was;
    Equal(7, f.Plays); Equal(2, f.Alive.Count);
});
Test("one that dies is tried again, ever more rarely, and stops when put away", () =>
{
    var (f, r) = New();
    f.Refuse = true;
    var on = Want(Strength.Flashy, Me(1, "FangBack"));
    for (var t = 0; t < 60 * 60; t++) r.Update(t / 60.0, on);
    True(f.Tries is >= 10 and <= 18, $"{f.Tries} tries of two effects in a minute");
    f.Refuse = false;
    for (var t = 60 * 60; t < 80 * 60; t++) r.Update(t / 60.0, on);
    Equal(2, f.Alive.Count);
    f.Alive.Clear();   // the game ended them, with the body
    r.Update(100, on); Equal(0, f.Alive.Count);
    r.Update(101.1, on); Equal(2, f.Alive.Count);
    f.Alive.Clear();
    r.Update(102, on);
    r.Update(102.1, Want(Strength.Flashy));
    r.Update(130, Want(Strength.Flashy)); Equal(0, f.Alive.Count); Equal(0, r.Waiting);
});
Test("a body off the screen waits; leaving the world stops all", () =>
{
    var (f, r) = New();
    var both = Want(Strength.Flashy, Me(1, "SporeVial"), new PlayerGear(2, 1, ["SporeVial"]));
    r.Update(0, both, e => e == 1); Equal(2, f.Alive.Count);
    r.Update(1, both, _ => true); Equal(4, f.Alive.Count);
    r.StopAll(); Equal(0, f.Alive.Count); Equal(0, r.Active.Count);
    r.Update(2, both); Equal(4, f.Alive.Count);
});
Test("there is an end to it: 64 armed players stay under the cap", () =>
{
    var (f, r) = New();
    r.Update(0, Want(Strength.Flashy, [.. Enumerable.Range(1, 64).Select(i => new PlayerGear((uint)i, 0, ["TwinHowler"]))]));
    Equal(EffectRunner.MaxRunning, f.Alive.Count);
});
Test("an unknown item is passed over; a pair shows in both hands", () =>
{
    Equal(0, Want(Strength.Flashy, Me(1, "FromTheFuture")).Count);
    var t = EffectTable.Parse("""{"items":{"P":{"pair":true,"effects":[{"id":"a","block":"b"},{"id":"h","block":"b","slot":"Head"}]}}}""");
    var d = new Dictionary<EffectKey, EffectSpec>();
    Wanted.Build(d, [Me(1, "P")], t, Strength.Flashy);
    Equal(3, d.Count); True(d.Keys.Any(k => k.Slot == "HandL"), "left hand");
});

// ---- swings, strengths, pictures ----
Test("swing: up at once, down softly; the flail's coal goes the other way", () =>
{
    var m = new SwingMeter();
    Equal(0f, m.Step(1f, 2.5f, 7f, 0.016f));
    Equal(1f, m.Step(9f, 2.5f, 7f, 0.016f));
    True(m.Step(0f, 2.5f, 7f, 0.05f) is > 0.6f and < 0.8f, "falls");
    for (var i = 0; i < 20; i++) m.Step(0f, 2.5f, 7f, 0.016f);
    Equal(0f, m.Value);
    Equal(0f, m.Step(float.NaN, 2.5f, 7f, 0.016f));
    var flail = Want(Strength.Flashy, Me(1, "CagedEmber")).ToDictionary(k => k.Key.Effect, v => v.Value);
    Equal(1f, Wanted.CountOf(flail["coal"], 0f)); Equal(0f, Wanted.CountOf(flail["coal"], 1f));
    Equal(0f, Wanted.CountOf(flail["trail"], 0f)); Equal(1f, Wanted.CountOf(flail["trail"], 1f));
});
Test("strengths rise from subtle to flashy", () =>
{
    var c = new[] { Strength.Subtle, Strength.Normal, Strength.Flashy }.Select(StrengthFactors.Of).ToArray();
    True(c[0].Count < c[1].Count && c[1].Count < c[2].Count && c[0].Brightness < c[1].Brightness && c[1].Brightness < c[2].Brightness, "in order");
    Equal(Strength.Flashy, new Tuning().Strength);
});
Test("pictures: old and doubled ones are dropped, a new server is heard", () =>
{
    var g = new SnapshotGate();
    True(g.Take(5, 1), "first"); True(!g.Take(5, 1), "double"); True(g.Take(5, 3), "newer"); True(!g.Take(5, 2), "late");
    True(g.Take(9, 1), "another server"); g.Reset(); True(g.Take(9, 1), "after leaving");
});
Test("a picture survives the wire, and nonsense is refused", () =>
{
    var f = new GearFlash(9, 4, "eclipse", 3742.25, 843.5, -1421.25); var fw = new NetWriter(64); f.Encode(fw); var fr = new NetReader(fw.WrittenSpan);
    if (GearFlash.Decode(ref fr) != f) throw new Exception("a power's message changed on the way");
    var p = new GearPicture(77, 3, [new(1, 2, ["CagedEmber", "ZenithSun"]), new(4, 0, [])]);
    var w = new NetWriter(16);
    p.Encode(w);
    var r = new NetReader(w.WrittenSpan);
    var q = GearPicture.Decode(ref r);
    True(r.End && q.Session == 77 && q.Seq == 3 && q.Players.Count == 2 && q.Players.Zip(p.Players).All(x => x.First.Same(x.Second)), "the same");
    Throws(() => { var bad = new NetWriter(16); bad.UInt64(1).UInt32(1).VarUInt(9999); var br = new NetReader(bad.WrittenSpan); GearPicture.Decode(ref br); });
});

// ---- the command ----
Test("a cloak goes where the player wants it, two cloaks and no cloak stay", () =>
{
    Equal(true, CloakRule.Moves(false, true, false), "shown, in the second slot"); Equal(false, CloakRule.Moves(true, false, false), "shown, in the first");
    Equal(true, CloakRule.Moves(true, false, true), "hidden, in the first"); Equal(false, CloakRule.Moves(false, true, true), "hidden, in the second");
    foreach (var hide in new[] { true, false }) { Equal(false, CloakRule.Moves(true, true, hide), "two"); Equal(false, CloakRule.Moves(false, false, hide), "none"); }
    var t = new Tuning(); Control.Run(["cloak", "off"], table, t, _ => true); Equal(false, t.Cloak);
    Throws(() => Control.Run(["cloak", "maybe"], table, t, _ => true));
});
Test("/gearfx changes and refuses", () =>
{
    var t = EffectTable.Parse(tableText);
    var tune = new Tuning();
    string Run(string line) => Control.Run(line.Split(' '), t, tune, s => Enum.TryParse<Slot>(s, true, out var x) && Enum.IsDefined(x));
    Run("offset ArmillarySun orb 0.1 1.1 0");
    Equal(new Vector3(-0.1f, 1.1f, 0), t.Find("ArmillarySun")!.Effects[0].Local);
    Run("offset Weapon_Set_CagedEmber coal world 0 -0.3 0");
    Equal(new Vector3(0, -0.3f, 0), t.Find("CagedEmber")!.Effects[0].World);
    Run("force HaloHelmet"); Run("force HaloHelmet"); Equal(1, tune.Forced.Count);
    Run("force off"); Equal(0, tune.Forced.Count);
    Run("strength subtle"); Equal(Strength.Subtle, tune.Strength);
    Run("off"); True(!tune.On, "off");
    Run("mode track"); True(tune.Track, "track");
    foreach (var bad in new[] { "offset ArmillarySun orb 0 x 0", "offset ArmillarySun orb 0 1", "offset ArmillarySun nope 0 0 0", "force Nothing", "strength 7", "strength wild", "slot ArmillarySun orb Tail", "color ArmillarySun orb red", "size ArmillarySun orb NaN", "dance" })
        Throws(() => Run(bad), bad);
});

Console.WriteLine($"{passed} passed, {failed} failed");
return failed == 0 ? 0 : 1;

(Fake, EffectRunner) New() { var f = new Fake(); return (f, new EffectRunner(f)); }
void Test(string name, Action body)
{
    try { body(); passed++; Console.WriteLine($"ok    {name}"); }
    catch (Exception e) { failed++; Console.WriteLine($"FAIL  {name}: {e.Message}"); }
}
static void Equal<T>(T want, T got, string? about = null) { if (!EqualityComparer<T>.Default.Equals(want, got)) throw new Exception($"{about}: wanted {want}, got {got}"); }
static void True(bool ok, string about) { if (!ok) throw new Exception(about); }
static void Throws(Action a, string about = "") { try { a(); } catch (Exception) { return; } throw new Exception($"not refused: {about}"); }
static string Here([CallerFilePath] string path = "") => Path.GetDirectoryName(path)!;

sealed class Fake : IEffectPlayer
{
    public readonly Dictionary<uint, EffectKey> Alive = [];
    public int Plays, Stops, Tries;
    public bool Refuse;
    public uint Play(EffectKey key, EffectSpec spec)
    {
        Tries++;
        if (Refuse) return 0;
        if (Alive.ContainsValue(key)) throw new Exception($"doubled: {key}");
        Alive[(uint)++Plays] = key;
        return (uint)Plays;
    }
    public void Stop(uint handle) { Stops++; Alive.Remove(handle); }
    public PlayState StateOf(uint handle) => Alive.ContainsKey(handle) ? PlayState.Alive : PlayState.Ended;
}
