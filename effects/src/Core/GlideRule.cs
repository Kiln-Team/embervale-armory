namespace GearEffects.Core;

/// <summary>When a player's cloak is hidden: at once when the glide starts, shown again a moment after it has ended, so that a glide taken
/// up again right away does not flicker. One per player.</summary>
public sealed class GlideRule
{
    public const long ShowAfterMs = 150;
    private long _lastGlide = long.MinValue;

    public bool Hidden { get; private set; }

    /// <summary>True when Hidden has changed. Dead or without a cloak: shown at once.</summary>
    public bool Step(bool gliding, bool cloakWorn, bool alive, long nowMs)
    {
        if (gliding) _lastGlide = nowMs;
        var hide = cloakWorn && alive && (gliding || (Hidden && nowMs - _lastGlide < ShowAfterMs));
        if (hide == Hidden) return false;
        Hidden = hide;
        return true;
    }

    /// <summary>One of our cloaks, plain or Kindled. (The Flameguard's is not called Armor_Set_.)</summary>
    public static bool IsCloak(string? name) => name is not null &&
        (name.StartsWith("Armor_Set_", StringComparison.Ordinal) || name.StartsWith("Armor_Flameguard_Cloak", StringComparison.Ordinal));

    /// <summary>The game's id of an item: the FNV-1a hash of its GUID's 16 bytes.</summary>
    public static uint ItemIdOf(string guid)
    {
        var h = 2166136261u;
        foreach (var b in new Guid(guid).ToByteArray()) h = unchecked((h ^ b) * 16777619u);
        return h;
    }
}
