using Kiln;

namespace GearEffects;

/// <summary>The game draws what is worn in the first ring slot only, and a cloak is worn like a ring. A cloak of ours in the second slot changes
/// places with the ring in the first, so it is seen whichever slot the player picked. Two cloaks stay as they are. Tick thread only.</summary>
internal sealed class CloakSlot(Logger log)
{
    private const ulong ReadEvery = 30, RetryAfter = 600;
    private readonly HashSet<uint> _told = [];              // once until it works
    private readonly Dictionary<uint, ulong> _waits = [];   // player -> the step from which a try is allowed again

    public void Step(in TickInfo tick)
    {
        if (tick.Step % ReadEvery != 0 || !Players.Available) return;
        foreach (var p in Players.All)
        {
            if (!p.InGame || p.Entity.IsNone || p.IsDead || p.Equipment is not { } eq) continue;
            if (!IsCloak(eq[PlayerEquipSlot.Ring1]) || IsCloak(eq[PlayerEquipSlot.Ring0])) continue;
            if (_waits.TryGetValue(p.Entity.Value, out var until) && tick.Step < until) continue;
            _waits[p.Entity.Value] = tick.Step + RetryAfter;
            _ = Swap(p);
        }
    }

    internal static bool IsCloakName(string? name) => name?.StartsWith("Armor_Set_", StringComparison.Ordinal) == true;
    private static bool IsCloak(PlayerItem i) => !i.IsNone && IsCloakName(i.Name);

    private async Task Swap(Player p)
    {
        try
        {
            if (Items.CaptureSet(p.Entity) is not { Ok: true, Set: { } all }) return;
            var first = all.Entries.First(e => e.Slot == EquipmentSlot.Ring0);
            var second = all.Entries.First(e => e.Slot == EquipmentSlot.Ring1);
            var r = await Items.EquipSet(p.Entity, all with { Entries = [first with { Selection = second.Selection }, second with { Selection = first.Selection }] });
            if (r.Ok) _told.Remove(p.Entity.Value);
            else if (_told.Add(p.Entity.Value)) Chat.Tell(p.Entity, "Your cloak shows in the first ring slot only. Free one place in your backpack and it moves there by itself.");
            log.Info($"cloak: {p.Name}: to the first ring slot: {r.Status}{(r.Ok ? "" : $" ({r.Reason})")}");
        }
        catch (Exception e) { log.Warn($"cloak: {p.Name}: {e.Message}"); }
    }
}
