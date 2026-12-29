using GearEffects.Core;
using Kiln;

namespace GearEffects;

/// <summary>Server to clients: what every player shows, whole each time.</summary>
public sealed record GearPicture(ulong Session, uint Seq, IReadOnlyList<PlayerGear> Players) : INetMessage<GearPicture>
{
    private const int MaxPlayers = 64, MaxItems = 16;

    public void Encode(NetWriter w)
    {
        w.UInt64(Session).UInt32(Seq).VarUInt((ulong)Players.Count);
        foreach (var p in Players)
        {
            w.UInt32(p.Entity).Byte(p.Epoch).VarUInt((ulong)p.Items.Count);
            foreach (var i in p.Items) w.String(i);
        }
    }

    public static GearPicture Decode(ref NetReader r)
    {
        var (session, seq) = (r.UInt64(), r.UInt32());
        var players = new List<PlayerGear>();
        for (var n = Bounded(r.VarUInt(), MaxPlayers); n > 0; n--)
        {
            var (entity, epoch) = (r.UInt32(), r.Byte());
            var items = new List<string>();
            for (var k = Bounded(r.VarUInt(), MaxItems); k > 0; k--) items.Add(r.String(64));
            players.Add(new PlayerGear(entity, epoch, items));
        }
        return new GearPicture(session, seq, players);
    }

    private static int Bounded(ulong n, int max) => n <= (ulong)max ? (int)n : throw new FormatException($"{n} entries, at most {max}");
}

/// <summary>Server to clients: a set's power went off here. Each game draws it by its own player's settings.</summary>
public sealed record GearFlash(ulong Session, uint Seq, string Set, double X, double Y, double Z) : INetMessage<GearFlash>
{
    public void Encode(NetWriter w) => w.UInt64(Session).UInt32(Seq).String(Set).Double(X).Double(Y).Double(Z);
    public static GearFlash Decode(ref NetReader r) => new(r.UInt64(), r.UInt32(), r.String(64), r.Double(), r.Double(), r.Double());
}

/// <summary>Server to one client: a /gearfx line its player typed, to run in their own game.</summary>
public sealed record GearControl(string Line) : INetMessage<GearControl>
{
    public void Encode(NetWriter w) => w.String(Line);
    public static GearControl Decode(ref NetReader r) => new(r.String(512));
}

/// <summary>Client to server: whether this player wants their cloak seen.</summary>
public sealed record CloakWish(bool Show) : INetMessage<CloakWish>
{
    public void Encode(NetWriter w) => w.Byte(Show ? (byte)1 : (byte)0);
    public static CloakWish Decode(ref NetReader r) => new(r.Byte() != 0);
}
