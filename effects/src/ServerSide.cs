using System.Buffers.Binary;
using System.Numerics;
using GearEffects.Core;
using Kiln;

namespace GearEffects;

/// <summary>The world's side (a host or a dedicated server): reads what each player holds and wears a few times a second and
/// sends the picture on when it changes. Reading in place of events covers a world that loads with the item in hand, a swap,
/// a death and a teleport alike. Tick thread only.</summary>
internal sealed class ServerSide(Logger log, Func<EffectTable> table, Action<GearPicture> publish)
{
    private const ulong ReadEvery = 3;          // steps: about 8 times a second
    private const double RepeatSeconds = 5;     // the picture again unchanged, for a client that missed one
    private const double TeleportMetres = 12;   // between two reads: about 100 m/s, faster than any glide or fall

    private sealed class Watch
    {
        public readonly DrawnGate Main = new(), Shield = new();
        public byte Epoch;
        public WorldPosition? Last;
        public bool Absent = true;
        public string Said = "";
    }

    private readonly Dictionary<uint, Watch> _watch = [];
    private readonly Dictionary<uint, string?> _keys = [];   // item id -> the table's key, null for an item of someone else
    private readonly ulong _session = (ulong)Random.Shared.NextInt64(1, long.MaxValue);
    private uint _seq;
    private List<PlayerGear> _shown = [];
    private double _sentAt = double.NegativeInfinity;
    private ImpactLayout? _layout;
    private bool _layoutTried;

    public DrawnMode Mode { get; set; } = DrawnMode.Auto;
    public GearPicture Current => new(_session, _seq, _shown);
    public void ForgetItems() => _keys.Clear();

    public void Step(in TickInfo tick, double now)
    {
        if (tick.Step % ReadEvery != 0 || !Players.Available) return;
        var shown = new List<PlayerGear>();
        var here = new HashSet<uint>();
        foreach (var p in Players.All)
        {
            if (!p.InGame || p.Entity.IsNone) continue;
            here.Add(p.Entity.Value);
            if (!_watch.TryGetValue(p.Entity.Value, out var w)) _watch[p.Entity.Value] = w = new Watch();
            if (Read(p, w) is { } gear) shown.Add(gear);
        }
        foreach (var gone in _watch.Keys.Where(k => !here.Contains(k)).ToArray()) _watch.Remove(gone);

        var same = shown.Count == _shown.Count && shown.Zip(_shown).All(x => x.First.Same(x.Second));
        if (same && now - _sentAt < RepeatSeconds) return;
        _shown = shown;
        _seq++;
        _sentAt = now;
        publish(Current);
    }

    private PlayerGear? Read(Player p, Watch w)
    {
        // dead, not yet back, still loading or invisible: nothing, and what follows starts afresh
        if (p.IsDead || (p.IsInGameplayKnown && !p.IsInGameplay) || p.Check(PlayerStateId.Spawning) == true || p.Check(PlayerStateId.Invisible) == true)
        {
            w.Absent = true;
            w.Last = null;
            return null;
        }
        var at = p.Position;
        if (w.Absent || (at is { } a && w.Last is { } b && a.DistanceTo(b) > TeleportMetres)) w.Epoch++;
        (w.Absent, w.Last) = (false, at);

        if (p.Equipment is not { } eq) return null;
        var items = new List<string>(4);
        var (mainId, shieldId) = Impacts(p.Entity);
        var held = eq.Held;
        var drawn = w.Main.IsDrawn(held.IsNone ? 0 : held.Id, mainId, Mode);
        if (drawn) Add(held);
        var shield = eq[PlayerEquipSlot.Shield];
        if (w.Shield.IsDrawn(shield.IsNone ? 0 : shield.Id, shieldId, Mode)) Add(shield);

        // what is worn: a vanity piece hides the armour under it, and the player can hide a slot altogether
        var hidden = p.GearVisibility;
        Worn(PlayerEquipSlot.VanityHead, PlayerEquipSlot.ArmourHead, PlayerGearSlots.Helmet);
        Worn(PlayerEquipSlot.VanityUpperBody, PlayerEquipSlot.ArmourUpperBody, PlayerGearSlots.UpperBody);
        Worn(PlayerEquipSlot.VanityArms, PlayerEquipSlot.ArmourArms, PlayerGearSlots.Gloves);
        Worn(PlayerEquipSlot.VanityLowerBody, PlayerEquipSlot.ArmourLowerBody, PlayerGearSlots.LowerBody);
        Worn(PlayerEquipSlot.VanityFeet, PlayerEquipSlot.ArmourFeet, PlayerGearSlots.Feet);

        // one line per change: enough to see from kiln.log whether the drawn check works on this build
        var say = $"held {Name(held)} ({(drawn ? "in hand" : "put away")}; impact slot {(mainId is { } m ? $"0x{m:x8}" : "unreadable")}, check {(w.Main.Trusted ? "proved" : "not proved yet")}), shows {(items.Count == 0 ? "nothing" : string.Join(", ", items))}";
        if (say != w.Said) { w.Said = say; log.Info($"gearfx: {p.Name} (entity {p.Entity.Value}): {say}"); }
        return new PlayerGear(p.Entity.Value, w.Epoch, items);

        void Worn(PlayerEquipSlot vanity, PlayerEquipSlot armour, PlayerGearSlots slot)
        {
            if (hidden?.IsHidden(slot) == true) return;
            var v = eq[vanity];
            Add(v.IsNone ? eq[armour] : v);
        }
        void Add(PlayerItem item)
        {
            if (!item.IsNone && KeyOf(item) is { } key && !items.Contains(key)) items.Add(key);
        }
    }

    /// <summary>What a player guards with: the shield while the game has it on the arm (a two-hand weapon puts it away), and what is held.</summary>
    public (string? Shield, string? Weapon) GuardOf(EntityId player)
    {
        if (Players.Find(player)?.Equipment is not { } eq) return (null, null);
        var shield = eq[PlayerEquipSlot.Shield];
        var put = Impacts(player).Item2 is { } id && id != (shield.IsNone ? 0 : shield.Id);
        return (shield.IsNone || put ? null : shield.Name, eq.Held is { IsNone: false } held ? held.Name : null);
    }

    private string? KeyOf(PlayerItem item)
    {
        var id = item.Id;
        if (_keys.TryGetValue(id, out var key)) return key;
        var t = table();
        key = t.Match(item.Name)?.Key ?? t.Items.FirstOrDefault(i => i.Guids.Any(g => ItemId.FromGuidBytes(g.ToByteArray()).Value == id))?.Key;
        // a name that is not there yet (the item table still loads) is asked for again
        if (key is not null || !string.IsNullOrEmpty(item.Name)) _keys[id] = key;
        return key;
    }

    private static string Name(PlayerItem i) => i.IsNone ? "nothing" : string.IsNullOrEmpty(i.Name) ? $"0x{i.Id:x8}" : i.Name;

    public IEnumerable<string> Describe() => _watch.Select(w => $"entity {w.Key}: {(w.Value.Said.Length == 0 ? "not read yet" : w.Value.Said)}, epoch {w.Value.Epoch}");

    // ---- keen::ecs::Equipment.equipmentImpacts[slot].item.itemId: slot 0 the main hand, 1 the shield (docs/re/combat.md) ----

    private sealed record ImpactLayout(int Main, int Shield);

    private (uint?, uint?) Impacts(EntityId player)
    {
        if (!_layoutTried && GameTypes.Available)
        {
            _layoutTried = true;
            _layout = Resolve();
            log.Info(_layout is { } l ? $"gearfx: equipmentImpacts readable: item ids at {l.Main} and {l.Shield}"
                                      : "gearfx: equipmentImpacts not as known on this build: a selected weapon counts as drawn");
        }
        if (_layout is not { } at) return (null, null);
        if (!World.TryRead<Head>(player, "Equipment", out var head)) return (null, null);
        ReadOnlySpan<byte> bytes = head;
        return (BinaryPrimitives.ReadUInt32LittleEndian(bytes[at.Main..]), BinaryPrimitives.ReadUInt32LittleEndian(bytes[at.Shield..]));
    }

    /// <summary>The start of the component: the masks and the first two impact slots (8 + 2 x 72 bytes on build 1326332).</summary>
    [System.Runtime.CompilerServices.InlineArray(HeadBytes)]
    private struct Head { private byte _first; }
    private const int HeadBytes = 256;

    private static ImpactLayout? Resolve() => Find() is { Main: >= 0, Shield: <= HeadBytes - 4 } l ? l : null;

    private static ImpactLayout? Find()
    {
        if (GameTypes.Find("keen::ecs::Equipment")?.Field("equipmentImpacts") is not { } list ||
            list.Type.Resolved is not { Kind: GameTypeKind.StaticArray, ArrayLength: >= 2 } array || array.Inner?.Resolved is not { Size: > 0 } impact) return null;
        // ItemImpact holds the item's instance (slotId, itemId, ...), by whatever name; take the one field that has an itemId
        foreach (var f in impact.AllFields)
        {
            if (f.Name == "itemId" && f.Type.Size == 4) return new(list.Offset + f.Offset, list.Offset + impact.Size + f.Offset);
            if (f.Type.Resolved is { Kind: GameTypeKind.Struct } inner && inner.Field("itemId") is { } id && id.Type.Size == 4)
                return new(list.Offset + f.Offset + id.Offset, list.Offset + impact.Size + f.Offset + id.Offset);
        }
        return null;
    }
}
