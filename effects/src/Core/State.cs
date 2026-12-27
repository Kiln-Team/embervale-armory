namespace GearEffects.Core;

/// <summary>What one player shows: the table's keys of what is in hand and worn. Epoch grows at a teleport or respawn.</summary>
public sealed record PlayerGear(uint Entity, byte Epoch, IReadOnlyList<string> Items)
{
    public bool Same(PlayerGear o) => Entity == o.Entity && Epoch == o.Epoch && Items.SequenceEqual(o.Items);
}

/// <summary>Takes whole pictures ("these players show this"), newest first past the post: an older or doubled one of the same
/// server session is dropped, so a host that hears itself twice never flickers.</summary>
public sealed class SnapshotGate
{
    private ulong _session;
    private uint _seq;
    private bool _any;

    public bool Take(ulong session, uint seq)
    {
        if (_any && session == _session && seq <= _seq) return false;
        (_any, _session, _seq) = (true, session, seq);
        return true;
    }

    public void Reset() => _any = false;
}

public enum DrawnMode { Auto, Off }

/// <summary>Whether a slot's item is really in hand. The game clears the slot of Equipment.equipmentImpacts when a weapon is put
/// away or disabled, while the selected item stays. That was read from the game's code, not watched, so an empty slot only
/// counts once this player's slot has been seen holding the very item that is selected (it is filled at all on this build),
/// and only when it is read empty twice running (a swap passes through empty).</summary>
public sealed class DrawnGate
{
    private bool _trusted;
    private int _empty;

    public bool Trusted => _trusted;

    /// <param name="selected">The selected item's id, 0 for none.</param>
    /// <param name="inSlot">The impact slot's item id; null when it cannot be read.</param>
    public bool IsDrawn(uint selected, uint? inSlot, DrawnMode mode)
    {
        if (selected == 0) { _empty = 0; return false; }
        if (mode == DrawnMode.Off || inSlot is not { } id) { _empty = 0; return true; }
        if (id == selected) _trusted = true;
        _empty = id == 0 ? _empty + 1 : 0;
        return !(_trusted && _empty >= 2);
    }
}

/// <summary>How hard a weapon swings, 0 to 1, from its speed against the body. Up at once, down over a sixth of a second.</summary>
public sealed class SwingMeter
{
    private const float FallPerSecond = 6f;
    public float Value { get; private set; }

    public float Step(float speed, float from, float full, float seconds)
    {
        var target = float.IsFinite(speed) ? Math.Clamp((speed - from) / (full - from), 0f, 1f) : 0f;
        Value = target >= Value ? target : MathF.Max(target, Value - FallPerSecond * Math.Clamp(seconds, 0f, 1f));
        return Value;
    }
}
