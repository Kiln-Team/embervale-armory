#pragma warning disable KILNX037  // VisualSlot.BodyEyeBrow is experimental
using GearEffects.Core;
using Kiln;

namespace GearEffects;

/// <summary>Hides a worn cloak while its player glides, or it comes through the sail. Kiln shows the pack's Glide Mark (glide_mark.lua) in the
/// empty eyebrow place of the player, on every game with Kiln; its hideMask hides the first ring slot. No item moves. Kiln drops the override
/// by itself when the player leaves or the mod unloads. World's side, tick thread only.</summary>
internal sealed class GlideCloak(Logger log, Func<bool> on)
{
    private static readonly ItemId Mark = new(GlideRule.ItemIdOf("f8c9e136-5a32-44ef-9f12-f86bf0a729c3"));
    private readonly Dictionary<uint, GlideRule> _rules = [];
    private readonly HashSet<uint> _seen = [];
    private bool _failed;

    public void Step()
    {
        if (_failed || !Players.Available || !Visuals.BodyPartsAvailable) return;
        var now = Environment.TickCount64;
        _seen.Clear();
        foreach (var p in Players.All)
        {
            if (!p.InGame || p.Entity.IsNone) continue;
            var id = p.Entity.Value;
            _seen.Add(id);
            _rules.TryGetValue(id, out var rule);
            var gliding = p.IsGliding && on();
            if (rule is null) { if (!gliding) continue; _rules[id] = rule = new GlideRule(); }
            var worn = p.Equipment is { } eq && eq[PlayerEquipSlot.Ring0] is { IsNone: false } ring && GlideRule.IsCloak(ring.Name);
            if (!rule.Step(gliding, worn, !p.IsDead, now)) continue;
            try
            {
                if (rule.Hidden) Visuals.Set(p.Entity, VisualOverride.Show(VisualSlot.BodyEyeBrow, Mark, flags: VisualOverrideFlags.ApplyWhenEmpty));
                else Visuals.Clear(p.Entity, VisualSlot.BodyEyeBrow);
            }
            catch (Exception e) { _failed = true; log.Warn($"cloaks stay as they are while gliding: {e.Message}"); TryClearAll(); return; }
        }
        foreach (var gone in _rules.Keys.Where(k => !_seen.Contains(k)).ToArray())
        {
            _rules.Remove(gone);
            try { Visuals.Clear(new EntityId(gone), VisualSlot.BodyEyeBrow); } catch (Exception e) { log.Warn($"cloak after a glide: {e.Message}"); }
        }
    }

    private void TryClearAll()
    {
        foreach (var id in _rules.Keys) try { Visuals.Clear(new EntityId(id), VisualSlot.BodyEyeBrow); } catch { /* Kiln drops it with the player */ }
        _rules.Clear();
    }
}
