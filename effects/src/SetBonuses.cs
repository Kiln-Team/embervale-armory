using GearEffects.Core;
using Kiln;

namespace GearEffects;

/// <summary>The world's side of the set bonuses: twice a second it counts each player's worn armour and keeps the buff of the tier they reach
/// (content/set_bonuses.json) on them. Grants run out by themselves within a minute, so nothing stays if this mod stops. Tick thread only.</summary>
internal sealed class SetBonuses(Logger log, SetTable table, Func<bool> on)
{
    private const ulong ReadEvery = 30;
    private static readonly TimeSpan Lasts = TimeSpan.FromSeconds(60), RenewUnder = TimeSpan.FromSeconds(25);
    private static readonly PlayerEquipSlot[] Slots =
        [PlayerEquipSlot.ArmourHead, PlayerEquipSlot.ArmourUpperBody, PlayerEquipSlot.ArmourArms, PlayerEquipSlot.ArmourLowerBody, PlayerEquipSlot.ArmourFeet];

    private sealed class Has
    {
        public BuffGrant? Grant;
        public uint Buff;
        public bool Busy;
        public ulong RetryAt;
        public string Said = "";
        public string? Full;
    }
    private readonly Dictionary<uint, Has> _has = [];

    /// <summary>The set this player wears all five pieces of, as of the last count.</summary>
    public string? FullSetOf(EntityId player) => _has.GetValueOrDefault(player.Value)?.Full;

    public void Step(in TickInfo tick)
    {
        if (tick.Step % ReadEvery != 0 || !Players.Available) return;
        var here = new HashSet<uint>();
        foreach (var p in Players.All)
        {
            if (!p.InGame || p.Entity.IsNone) continue;
            here.Add(p.Entity.Value);
            if (!_has.TryGetValue(p.Entity.Value, out var h)) _has[p.Entity.Value] = h = new Has();
            // an equipment that cannot be read just now changes nothing; the dead keep nothing, the game takes their buffs
            if (p.IsDead || p.Equipment is not { } eq) continue;
            var worn = table.Reached(Slots.Select(s => eq[s].IsNone ? null : eq[s].Name));
            h.Full = worn is { Tier.Pieces: 5 } all ? all.Set.Key : null;
            if (h.Busy || tick.Step < h.RetryAt) continue;
            var got = on() ? worn : null;
            var want = got is { } g ? Abilities.IdOf(g.Tier.Buff) : 0;
            if (want == h.Buff && (want == 0 || h.Grant is { Active: true, Remaining: var left } && left > RenewUnder)) continue;
            _ = Change(p, h, want, got is { } r ? $"{r.Set.Name}, {r.Tier.Pieces} pieces" : "none", tick.Step);
        }
        foreach (var gone in _has.Keys.Where(k => !here.Contains(k)).ToArray()) _has.Remove(gone);
    }

    private async Task Change(Player p, Has h, uint want, string say, ulong step)
    {
        h.Busy = true;
        try
        {
            if (h.Grant is { Active: true } old)
            {
                if (want == h.Buff) { await old.Renew(Lasts); return; }
                await old.Remove();
            }
            (h.Grant, h.Buff) = (null, 0);
            if (want != 0) (h.Grant, h.Buff) = (await Abilities.GrantBuff(p.Entity, want, Lasts, p.Entity), want);
            if (say != h.Said) { h.Said = say; log.Info($"set bonus: {p.Name}: {say}"); }
        }
        catch (Exception e)
        {
            h.RetryAt = step + 600;   // ten seconds
            log.Warn($"set bonus: {p.Name}: {say}: {e.Message}");
        }
        finally { h.Busy = false; }
    }
}
