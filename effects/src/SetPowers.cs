using GearEffects.Core;
using Kiln;

namespace GearEffects;

/// <summary>The world's side of the full sets' powers (data/powers.json). It listens to hits that have landed, so no hit waits for it, and only what the
/// game itself does sets a power off: a power's own damage never starts another. Tick thread only.</summary>
internal sealed class SetPowers(Logger log, IReadOnlyDictionary<string, Power> powers, Func<EntityId, string?> fullSetOf, Func<bool> on, Action<Power, WorldPosition> flash)
{
    private readonly WearerClocks _clocks = new();
    private readonly Dictionary<uint, IDisposable?> _watched = [];   // the wearers whose death is asked about
    private readonly SwingGate _swings = new();
    private readonly Dictionary<uint, double> _safe = [];   // who cannot be hurt just now, until when
    private readonly HashSet<string> _said = [];

    public void Listen() => Events.On<EntityDamagedEvent>(OnDamaged);

    /// <summary>A few times a second: who wears a set that refuses death. Only their deaths are held up for an answer.</summary>
    public void Step(in TickInfo tick)
    {
        if (_safe.Count > 0)
            foreach (var (who, _) in _safe.Where(s => ClientSide.Now >= s.Value).ToArray()) { _safe.Remove(who); Combat.SetInvulnerable(new EntityId(who), false); }
        if (tick.Step % 30 != 0 || !Players.Available) return;
        var here = new HashSet<uint>();
        foreach (var p in Players.All)
        {
            if (!p.InGame || p.Entity.IsNone) continue;
            here.Add(p.Entity.Value);
            var guarded = PowerOf(p.Entity) is { On: Trigger.Dying };
            if (guarded == _watched.ContainsKey(p.Entity.Value)) continue;
            if (guarded) Watch(p.Entity); else Unwatch(p.Entity.Value);
        }
        foreach (var gone in _watched.Keys.Where(k => !here.Contains(k)).ToArray()) Unwatch(gone);
        _swings.Keep(here);
    }

    public string Describe(EntityId player, double now)
    {
        if (PowerOf(player) is not { } p) return on() ? "no full set with a power is worn" : "the powers are switched off in this world";
        var wait = Clock(player).ReadyIn(p, now);
        return $"{p.Name}: {(wait > 0 ? $"ready in {Math.Ceiling(wait)} s" : "ready")}";
    }

    private Power? PowerOf(EntityId player) => on() && fullSetOf(player) is { } set ? powers.GetValueOrDefault(set) : null;
    private PowerClock Clock(EntityId player) => _clocks.Of(Players.Find(player)?.Name, player.Value);

    private void OnDamaged(EntityDamagedEvent e)
    {
        if (e.Origin != CombatOrigin.Game || (e.Flags & HitFlags.Healing) != 0 || e.Amount <= 0) return;
        if (e.IsWeakSpot) return;   // the weak spot's own health; the creature's event for the same hit comes too
        try
        {
            var now = ClientSide.Now;
            var share = e.HealthMax > 0 ? Math.Max(0, e.HealthAfter) / (float)e.HealthMax : 0;
            if (e.IsPlayer)
            {
                if (PowerOf(e.RootTarget) is not { } p) return;
                var byEnemy = !e.Attacker.IsNone && e.Attacker != e.RootTarget && IsEnemy(e.Attacker);
                if (Clock(e.RootTarget).OnHurt(p, share, byEnemy, now)) Go(p, e.RootTarget, byEnemy ? e.Attacker : EntityId.None, e.RootTarget);
                return;
            }
            var by = Players.Find(e.Attacker) is not null ? e.Attacker : EntityId.None;
            if (by.IsNone || PowerOf(by) is not { } q || !IsEnemy(e.RootTarget)) return;
            var blow = new Blow(e.KillingBlow || e.HealthAfter <= 0, (e.Flags & HitFlags.Crit) != 0, share);
            if (!_swings.Take(by.Value, blow, q.On, now)) return;
            if (Clock(by).OnBlow(q, blow, now)) Go(q, by, e.RootTarget, e.RootTarget);
        }
        catch (Exception x) { Once(x.GetType().Name, $"a hit could not be judged: {x.Message}"); }
    }

    /// <summary>A guard stopped an enemy's hit, or parried it (Guards.cs).</summary>
    public void OnGuard(EntityId player, EntityId attacker, bool parry)
    {
        if (attacker.IsNone || attacker == player || PowerOf(player) is not { } p || !IsEnemy(attacker)) return;
        if (Clock(player).OnGuard(p, parry, ClientSide.Now)) Go(p, player, attacker, player);
    }

    private void Watch(EntityId player)
    {
        try
        {
            _watched[player.Value] = Events.On<EntityDyingEvent>(e =>
            {
                if (e.Entity != player || PowerOf(player) is not { } p || !Clock(player).OnDying(p, ClientSide.Now)) return;
                e.SurvivalHealth = Math.Max(1, (int)(e.MaximumHealth * p.Heal));
                e.Cancel();
                if (p.Safe > 0) { Combat.SetInvulnerable(player); _safe[player.Value] = ClientSide.Now + p.Safe; }
                Show(p, player);
                Say(p, player, $"stands again with {e.SurvivalHealth} health");
            }, EventFilter.ForEntity(player));
        }
        catch (Exception x)
        {
            _watched[player.Value] = null;   // asked once, not twice a second
            Once("dying", $"no set can refuse a death on this Kiln: {x.Message}");
        }
    }

    private void Unwatch(uint player) { if (_watched.Remove(player, out var w)) w?.Dispose(); }

    /// <summary>What a power does. <paramref name="target"/>: the enemy of the trigger; <paramref name="middle"/>: whom it happens around.</summary>
    private void Go(Power p, EntityId wearer, EntityId target, EntityId middle)
    {
        var did = new List<string>();
        if (p.Burst > 0)
        {
            var hit = p.Strikes == Strikes.Target ? (IReadOnlyList<EntityId>)(target.IsNone ? [] : [target]) : Around(middle, p, p.Taken ? EntityId.None : target);
            foreach (var enemy in hit)
            {
                _ = Strike(enemy, p, wearer);
                if (p.Each) Show(p, enemy);
            }
            did.Add($"{p.Burst} damage to {hit.Count}");
            if (!p.Each) Show(p, middle);
        }
        else Show(p, wearer);
        if (p.Heal > 0 || p.Mana > 0 || p.Stamina > 0)
        {
            var who = new List<EntityId> { wearer };
            if (p.Friends && World.Position(wearer) is { } at)
                who.AddRange(Players.All.Where(o => o.InGame && !o.IsDead && o.Entity != wearer && o.Position is { } b && b.DistanceTo(at) <= p.Radius).Select(o => o.Entity));
            foreach (var one in who)
            {
                if (p.Heal > 0 && Combat.GetHealth(one) is { Dead: false } h) did.Add($"+{Combat.Heal(one, Math.Max(1, (int)(h.Max * p.Heal)))} health");
                if (p.Mana > 0) { Abilities.Attributes.Add(one, AbilityResource.Mana, p.Mana); did.Add($"+{p.Mana} mana"); }
                if (p.Stamina > 0) { Abilities.Attributes.Add(one, AbilityResource.Stamina, p.Stamina); did.Add($"+{p.Stamina} stamina"); }
                if (one != wearer) Show(p, one);
            }
        }
        Say(p, wearer, string.Join(", ", did));
    }

    private async Task Strike(EntityId enemy, Power p, EntityId wearer)
    {
        try { await Combat.Damage(enemy, p.Burst, wearer, new DamageOptions { Reaction = p.Strikes == Strikes.Near ? HitReaction.Light : HitReaction.None }); }
        catch (Exception x) { Once("strike" + x.GetType().Name, $"{p.Name} could not strike: {x.Message}"); }
    }

    private static List<EntityId> Around(EntityId middle, Power p, EntityId not) =>
        World.Position(middle) is { } at ? [.. Creatures.Near(at, p.Radius).Where(c => c != not && c != middle && IsEnemy(c) && Combat.GetHealth(c) is { Dead: false, Current: > 0 }).Take(p.Targets)] : [];

    /// <summary>Someone who fights players: no villager, tame beast, farm animal, deer or player.</summary>
    private static bool IsEnemy(EntityId who)
    {
        if (Players.Find(who) is not null) return false;
        var c = Creatures.Of(who);
        return c.Exists && c.Faction is Faction.HitAll or Faction.Fogger or Faction.Vukah or Faction.Scavenger or Faction.WildBeast or Faction.Skeleton or Faction.Cyclops or Faction.Drak or Faction.Ancients;
    }

    /// <summary>/gearfx power &lt;set&gt;: only the look, on the player who asks.</summary>
    public string Preview(string set, EntityId on)
    {
        if (!powers.TryGetValue(set, out var p)) return "sets: " + string.Join(", ", powers.Keys);
        Show(p, on);
        return $"{p.Name}: {p.Block}";
    }

    private void Show(Power p, EntityId on)
    {
        if (World.Position(on) is { } at) flash(p, at);
    }

    private void Say(Power p, EntityId wearer, string what) => log.Info($"set power: entity {wearer.Value}: {p.Name}: {what}");
    private void Once(string key, string text) { if (_said.Add(key)) log.Warn($"set power: {text} (said once)"); }

}
