using System.Runtime.CompilerServices;
using GearEffects.Core;
using Kiln;

namespace GearEffects;

/// <summary>The world's side of blocks and parries: it shows the guard's look and tells the set powers. Kiln tells of them from 0.2.0-dev.33.42 on; with an
/// older one this part stays silent and the rest of the mod works. Only instance methods take the two events: a lambda would keep them in a field, and
/// then the whole mod would not load there. Tick thread only.</summary>
internal sealed class Guards(Logger log, GuardTable table, SetPowers powers, Func<EntityId, (string? Shield, string? Weapon)> guardOf, Action<string, WorldPosition> flash)
{
    private bool _said;

    public void Listen()
    {
        try { Hear(); }
        catch (Exception x) when (x is TypeLoadException or MissingMethodException or FileNotFoundException)
        {
            log.Info("gearfx: this Kiln does not tell of blocks and parries (0.2.0-dev.33.42 does): shields show no sparks, and a blocked hit sets no power off");
        }
    }

    [MethodImpl(MethodImplOptions.NoInlining)]
    private void Hear()
    {
        Events.On<HitBlockedEvent>(OnBlocked);
        Events.On<AttackParriedEvent>(OnParried);
    }

    private void OnBlocked(HitBlockedEvent e)
    {
        if (e.IsPlayer) Did(e.Blocker, e.Attacker, false, e.Position);
    }

    private void OnParried(AttackParriedEvent e)
    {
        if (e.IsPlayer) Did(e.Parrier, e.Attacker, true, Between(e.Position, World.Position(e.Attacker)));
    }

    /// <summary>A parry has no place of its own: chest high, an arm's length towards the attacker.</summary>
    private static WorldPosition Between(WorldPosition feet, WorldPosition? other)
    {
        const double reach = 0.6, up = 1.25;
        if (other is not { } o) return new(feet.X, feet.Y + up, feet.Z);
        double x = o.X - feet.X, z = o.Z - feet.Z, far = Math.Sqrt(x * x + z * z);
        return far < 0.1 ? new(feet.X, feet.Y + up, feet.Z) : new(feet.X + x / far * reach, feet.Y + up, feet.Z + z / far * reach);
    }

    private void Did(EntityId player, EntityId attacker, bool parry, WorldPosition at)
    {
        try
        {
            var (shield, weapon) = guardOf(player);
            if (table.LookOf(shield, weapon, parry) is { } look && table.Take(player.Value, parry, ClientSide.Now))
            {
                flash(look, at);
                log.Info($"gearfx: entity {player.Value}: {look}");
            }
            powers.OnGuard(player, attacker, parry);
        }
        catch (Exception x) when (!_said) { _said = true; log.Warn($"gearfx: a guard could not be shown: {x.Message} (said once)"); }
        catch (Exception) { }
    }

    /// <summary>/gearfx guard &lt;item&gt; [parry]: only the look, in front of the player who asks.</summary>
    public string Preview(string item, bool parry, EntityId on)
    {
        if (table.LookOf(item, null, parry) is not { } look) return "guards: " + string.Join(", ", table.Items);
        if (World.Position(on) is { } p)
        {
            WorldPosition? ahead = null;
            try { if (Players.Find(on)?.Aim is { } aim) ahead = new(p.X + aim.Direction.X, p.Y, p.Z + aim.Direction.Z); }
            catch (KilnUnavailableException) { }
            flash(look, Between(p, ahead));
        }
        return $"{look}: {table.Looks[look].Block}";
    }
}
