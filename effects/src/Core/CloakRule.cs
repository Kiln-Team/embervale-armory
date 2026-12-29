namespace GearEffects.Core;

/// <summary>Whether the two ring slots change places: the game draws the first one only.</summary>
public static class CloakRule
{
    public static bool Moves(bool cloakInFirst, bool cloakInSecond, bool hide) => cloakInFirst != cloakInSecond && cloakInFirst == hide;
}
