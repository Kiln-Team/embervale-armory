using System.Text;
using GearEffects.Core;
using Kiln;

namespace GearEffects;

public sealed class Settings
{
    [Comment("How strong the effects on weapons and armour are, in this game only: Subtle, Normal or Flashy.")]
    public Strength Strength { get; set; } = Strength.Flashy;
    [Comment("Show the effects at all, in this game only.")]
    public bool Effects { get; set; } = true;
    [Comment("Show your own cloak. Off: it sits in the second ring slot, where nobody sees it, and still gives its bonus.")]
    public bool ShowCloak { get; set; } = true;
}

public sealed class ServerSettings
{
    [Comment("Wearing 3 or 5 armour pieces of one set gives its bonus. The world's setting: it holds for everybody in it.")]
    public bool SetBonuses { get; set; } = true;
    [Comment("A full set of 5 pieces also has a power of its own, such as a burst of light when you are hit. The world's setting.")]
    public bool SetPowers { get; set; } = true;
}

/// <summary>The world's side says who shows what; each game with the mod plays it for itself (README.md).</summary>
public sealed class GearEffectsMod : Mod
{
    private const string TableFile = "data/effects.json";

    private EffectTable _table = null!;        // the server side's own copy, tick thread
    private ServerSide _server = null!;
    private SetBonuses _bonuses = null!;
    private SetPowers _powers = null!;
    private Guards _guards = null!;
    private CloakSlot _cloaks = null!;
    private GlideCloak _glide = null!;
    private ClientSide? _client;               // main thread
    private NetChannel _net = null!;
    private NetChannel _wishes = null!;        // of its own, so that an older version on the other side still gets the rest
    private readonly Dictionary<NetPeer, bool> _shows = [];   // tick thread: what joined players said
    private ModConfig<Settings>? _settings;
    private volatile bool _showCloak = true;   // this game's own player
    private readonly ulong _flashSession = (ulong)System.Diagnostics.Stopwatch.GetTimestamp();
    private uint _flashes;

    public override void OnLoad()
    {
        _table = LoadTable();
        _net = Network.Channel("gear-effects:main", version: "2", required: false)
            .Register<GearPicture>((m, _) => _client?.Take(m), NetDirection.ToClient)
            .Register<GearFlash>((m, _) => _client?.Take(m), NetDirection.ToClient)
            .Register<GearControl>((m, _) => RunHere(m.Line), NetDirection.ToClient);
        _net.Ready += OnReady;
        _server = new ServerSide(Log, () => _table, Publish);
        var world = Config.Register<ServerSettings>(ConfigKind.Server);
        _bonuses = new SetBonuses(Log, SetTable.Parse(Encoding.UTF8.GetString(Context.Files.ReadAllBytes("data/sets.json")).TrimStart('\uFEFF')), () => world.Value.SetBonuses);
        var powers = PowerTable.Parse(Encoding.UTF8.GetString(Context.Files.ReadAllBytes("data/powers.json")).TrimStart('\uFEFF'));
        _powers = new SetPowers(Log, powers, _bonuses.FullSetOf, () => world.Value.SetPowers, Flash);
        _powers.Listen();
        var guards = GuardTable.Parse(Encoding.UTF8.GetString(Context.Files.ReadAllBytes("data/guards.json")).TrimStart('\uFEFF'));
        _guards = new Guards(Log, guards, _powers, _server.GuardOf, Flash);
        _guards.Listen();
        _cloaks = new CloakSlot(Log, Hides);
        _glide = new GlideCloak(Log, () => true);
        _wishes = Network.Channel("gear-effects:cloak", version: "1", required: false)
            .Register<CloakWish>((m, c) => { _shows[c.Sender] = m.Show; _cloaks.Forget(c.Sender.Player); }, NetDirection.ToServer);
        _wishes.Ready += peer => { if (peer.IsServer) Client.Post(SendWish); };
        if (Client.Available && Client.IsClient)
        {
            _settings = Config.Register<Settings>(ConfigKind.Client);
            _client = new ClientSide(Log, Context, LoadTable()) { Powers = powers.Concat(guards.Looks).ToDictionary() };
            TakeSettings();
            _settings.Changed += _ => Client.Post(TakeSettings);
            Client.Tick += OnClientTick;
        }
        Context.Tick.Post += OnTick;
        Commands.Register("gearfx", OnCommand, usage: Control.Usage, description: "Effects on weapons and armour: list, force, move, tone down, switch off");
        Log.Info($"gearfx: {_table.Items.Count} items, {(_client is null ? "server only" : $"strength {_client.Tuning.Strength}")}");
    }

    public override void OnUnload()
    {
        // Kiln removes the handlers, the command and the channel with the mod; what plays is stopped here
        _client?.StopAll("the mod unloads");
    }

    private EffectTable LoadTable() => EffectTable.Parse(Encoding.UTF8.GetString(Context.Files.ReadAllBytes(TableFile)).TrimStart('\uFEFF'));

    private void TakeSettings()
    {
        if (_client is null || _settings is null) return;
        _client.Tuning.Strength = _settings.Value.Strength;
        _client.Tuning.On = _settings.Value.Effects;
        _client.Tuning.Cloak = _showCloak = _settings.Value.ShowCloak;
        SendWish();
        _client.Changed();
    }

    /// <summary>In a joined game the world's side moves the clasp, so it has to know. Main thread.</summary>
    private void SendWish() { if (Client.IsRemote) _wishes.SendToServer(new CloakWish(_showCloak)); }

    private bool Hides(EntityId player)
    {
        foreach (var gone in _shows.Keys.Where(p => p.State == NetPeerState.Closed).ToArray()) _shows.Remove(gone);
        foreach (var (peer, show) in _shows) if (peer.Player == player) return !show;
        return !_showCloak && IsHost(player);
    }

    private void OnTick(in TickInfo tick)
    {
        // in a joined game this half runs too, with no players in it: its empty pictures would switch off what the real server sent
        if (Client.Available && Client.IsRemote) return;
        _server.Step(tick, ClientSide.Now);
        _bonuses.Step(tick);
        _powers.Step(tick);
        _cloaks.Step(tick);
        _glide.Step();
    }
    private void OnClientTick(in TickInfo tick) => _client?.Step();

    private void Publish(GearPicture picture)
    {
        // the host's own game takes it straight; the copy it may also get over the channel is dropped by its number
        if (_client is { } c) Client.Post(() => c.Take(picture));
        _net.SendToAll(picture);
    }

    private void Flash(Power p, WorldPosition at) => Flash(p.Set, at);
    private void Flash(string look, WorldPosition at)
    {
        var flash = new GearFlash(_flashSession, ++_flashes, look, at.X, at.Y, at.Z);
        if (_client is { } c) Client.Post(() => c.Take(flash));   // as in Publish
        _net.SendToAll(flash);
    }

    private void OnReady(NetPeer peer)
    {
        if (!peer.IsServer) _net.SendTo(peer, _server.Current);   // someone who joins sees what the others already show
    }

    // ---- /gearfx ----

    private void OnCommand(CommandContext c)
    {
        var who = c.Source.Player;
        var args = c.Count == 0 ? ["list"] : c.Args.ToArray();
        var verb = args[0].ToLowerInvariant();
        switch (verb)
        {
            case "list":
                foreach (var line in _server.Describe()) Say(line);
                foreach (var i in _table.Items) Say($"{i.Key}: {string.Join(", ", i.Effects.Select(e => $"{e.Id} ({e.Block} at {e.Slot})"))}");
                foreach (var line in _client?.Shown ?? ["(this is the server: each player's own kiln.log says what plays there)"]) Say(line);
                return;
            case "power" when c.Count > 1:
                ForEverybody();
                Say(who.IsNone ? "only a player can look at a power" : _powers.Preview(c.Arg(1).ToLowerInvariant(), who));
                return;
            case "power":
                Say(c.Source.Player.IsNone ? "only a player has a set's power" : _powers.Describe(c.Source.Player, ClientSide.Now));
                return;
            case "guard":
                ForEverybody();
                Say(who.IsNone ? "only a player can look at a guard" : _guards.Preview(c.Arg(1), c.Count > 2 && c.Arg(2).Equals("parry", StringComparison.OrdinalIgnoreCase), who));
                return;
            case "drawn":
                ForEverybody();
                _server.Mode = c.Arg(1).ToLowerInvariant() switch { "auto" => DrawnMode.Auto, "off" => DrawnMode.Off, _ => throw new CommandException("say auto or off") };
                Say(_server.Mode == DrawnMode.Auto ? "drawn auto: a weapon that is put away shows nothing" : "drawn off: the selected weapon always counts as drawn");
                return;
            case "reload":
                ForEverybody();
                try { _table = LoadTable(); }
                catch (Exception e) when (e is not CommandException) { throw new CommandException($"{TableFile}: {e.Message}"); }
                _server.ForgetItems();
                Say($"reloaded {_table.Items.Count} items");
                break;
            case "probe":
                Say("the slots' axes follow in your kiln.log");
                break;
            default:
                // on this side's copy first: a refusal is said at once, and the copy stays as the player's
                try { Say(Control.Run(args, _table, new Tuning(), ClientSide.IsSlot)); }
                catch (FormatException e) { throw new CommandException(e.Message); }
                break;
        }
        var typed = string.Join(' ', args);
        if (who.IsNone || IsHost(who)) RunHere(typed);
        else if (!_net.SendTo(who, new GearControl(typed))) throw new CommandException("your game has no Gear Effects mod");

        void ForEverybody() { if (!c.Source.IsAdmin && !IsHost(who)) throw new CommandException("only an admin can change that: it holds for everybody"); }
        void Say(string text) { c.Reply(text); Log.Info($"gearfx: {text}"); }
    }

    private static bool IsHost(EntityId player)
    {
        try { return Game.IsHostPlayer(player); }
        catch { return false; }
    }

    /// <summary>A line for this game's own effects. Any thread.</summary>
    private void RunHere(string line)
    {
        if (_client is not { } c) return;
        Client.Post(() =>
        {
            var a = line.Split(' ', StringSplitOptions.RemoveEmptyEntries);
            if (a.Length == 0) return;
            a[0] = a[0].ToLowerInvariant();
            try
            {
                if (a[0] == "reload") c.Table = LoadTable();
                else if (a[0] == "probe") c.Probe();
                else Log.Info($"gearfx: {Control.Run(a, c.Table, c.Tuning, ClientSide.IsSlot)}");
                if (a[0] is "strength" or "on" or "off" or "cloak") Keep(c.Tuning.Strength, c.Tuning.On, c.Tuning.Cloak);
                if (a[0] == "cloak") { _showCloak = c.Tuning.Cloak; SendWish(); }
            }
            catch (Exception e) { Log.Warn($"gearfx: '{line}': {e.Message}"); }
            c.Changed();
        });
    }

    /// <summary>Into kiln/config/gear-effects-client.json, so that it holds after a restart; configs are written on the tick thread.</summary>
    private void Keep(Strength strength, bool on, bool cloak) => Context.Scheduler.Post(() =>
    {
        if (_settings is not { } s) return;
        s.Value.Strength = strength;
        s.Value.Effects = on;
        s.Value.ShowCloak = cloak;
        s.Save();
    });
}
