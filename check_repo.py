"""Keeps secrets, personal data and game files out of this repository. Python 3.9 or later, git, nothing else.

  python check_repo.py             all tracked files, and every commit no remote has yet
  python check_repo.py --history   all tracked files, and every commit of the branch (the GitHub workflow)
  python check_repo.py --pre-push  the same for what is being pushed (hooks/pre-push calls it; git gives the refs on stdin)

Of a commit it reads author, committer, message and every file version it adds, so something added and deleted again is found too.
Prints file and line for each finding and ends with 1 (2: the check itself failed). More words to refuse, one a line: .private-words (never tracked)."""
import os, re, subprocess, sys

NAME, MAIL = "matenm", "120199613+matenm@users.noreply.github.com"      # the only author and committer
LARGEST = 1 << 20                                                       # bytes; sources are smaller
RULES = [(what, re.compile(p.encode(), f)) for what, p, f in (
    ("e-mail address", r"(?<![\w.+-])[\w.+-]{1,64}@[A-Za-z0-9][A-Za-z0-9-]{0,62}(?:\.[A-Za-z0-9-]{1,63}){0,8}\.[A-Za-z]{2,}\b", 0),
    ("user folder", r"[A-Za-z]:[\\/]+Users[\\/]|/[A-Za-z]/Users/|(?<![\w.$}])/(?:home|Users)/[\w.-]+", re.I),
    ("absolute path", r"(?<![A-Za-z0-9])[A-Za-z]:(?:\\{1,2}(?![nrt0\\\"' ])|/(?!/))[\w.$-]{2,}|(?<![A-Za-z0-9])[C-Zc-z]:\\{1,2}[nrt0][\w.$-]+\\{1,2}[\w.$-]|/mnt/[a-z]/[\w.-]{2,}|(?:^|(?<=[\s\"'=(;:]))/[c-z]/[\w.-]{2,}", re.M),
    ("Steam id", r"\b7656119\d{10}\b", 0),
    ("home network address", r"\b(?:192\.168|10\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01]))\.\d{1,3}\.\d{1,3}\b", 0),
    ("AI attribution", r"^(?:co-authored-by|claude-session)\s*:|generated with \[?(?:claude|chatgpt|copilot|codex|gemini)", re.I | re.M),
    ("access token", r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_\w{20,}|glpat-[\w-]{16,}|npm_[A-Za-z0-9]{30,}|xox[abprs]-[\w-]{10,}|sk-[\w-]{20,}|msy_\w{16,}|A[KS]IA[A-Z0-9]{16}|AIza[\w-]{30,}|eyJ[\w-]{10,}\.eyJ[\w-]{10,}\.[\w-]+)", 0),
    ("webhook address", r"discord(?:app)?\.com/api/webhooks/\d+|hooks\.slack\.com/services/\w+", re.I),
    ("password or key in a setting", r"(?:passw(?:or)?d|passphrase|secret|token|api[_-]?key)[\"']?\s*[:=]\s*(?:[\"'][^\"'\s$<{%]{6,}[\"']|(?=[A-Za-z_.-]*\d)[A-Za-z0-9_+/=-]{16,})", re.I),
    ("password in an address", r"(?<![a-z0-9+.-])[a-z][a-z0-9+.-]{0,20}://[^\s/:@\"']{1,100}:[^\s/@\"'$<{]{1,200}@", re.I),
    ("private key", r"-{5}BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY", 0),
)]
KINDS = re.compile(r"\.(?:kfc|kfc_resources|dat|glb|gltf|fbx|obj|blend\d*|npy|npz|bin|bc\d\w*|dds|ktx2?|exr|dll|exe|pdb|so|zip|7z|rar|gz|mp4|mov|wav|ogg|mp3|log|pem|pfx|p12|key|env|sav)$", re.I)
ENV = {"release/sw.env"}                                                # settings of the pack, no secrets: its text is checked like any other
GAME = re.compile(r"(?:^|/)types\.json$|\.(?:emf|snapshot)\.json$", re.I)  # exports of the game's data
found = []


def git(*a, data=None):
    r = subprocess.run(["git", *a], capture_output=True, input=data)
    if r.returncode: fail("git %s: %s" % (" ".join(a[:2]), r.stderr.decode("utf-8", "replace").strip()))
    return r.stdout


def fail(text): print("check_repo: " + text, file=sys.stderr); sys.exit(2)



def say(where, what, text=b""):
    line = "%s: %s%s" % (where, what, ": " + ascii(text.decode("utf-8", "replace"))[1:-1][:60] if text else "")
    if line not in found: found.append(line)


def words():
    top = git("rev-parse", "--show-toplevel").decode().strip(); os.chdir(top)
    if git("ls-files", ".private-words").strip(): say(".private-words:1", "this file must not be tracked")
    if not os.path.exists(".private-words"): return
    for w in open(".private-words", encoding="utf-8"):
        if w.strip() and not w.startswith("#"): RULES.append(("private word", re.compile(rb"(?<![^\W_])" + re.escape(w.strip().encode()) + rb"(?![^\W_])", re.I)))


def scan(where, b):
    """findings in the text b with their line; a secret itself is not printed"""
    for what, r in RULES:
        for m in r.finditer(b):
            if m.group().decode("utf-8", "replace") == MAIL: continue
            secret = what not in ("user folder", "absolute path")            # an "address" can be the end of name:password@host
            say("%s:%d" % (where, b.count(b"\n", 0, m.start()) + 1), what, b"" if secret else m.group())


def picture(where, b):
    """what a camera or a program writes beside the picture itself"""
    if b[:8] == b"\x89PNG\r\n\x1a\n":
        i = 8
        while i + 8 <= len(b):
            kind = b[i + 4:i + 8]
            if kind in (b"tEXt", b"zTXt", b"iTXt", b"eXIf", b"tIME", b"caBX"): say(where + ":1", "the picture carries a %s block" % kind.decode())
            i += 12 + int.from_bytes(b[i:i + 4], "big")
            if kind == b"IEND": break
        if i < len(b): say(where + ":1", "more data after the end of the picture")
        return True
    if b[:3] == b"\xff\xd8\xff":
        i = 2
        while i + 4 <= len(b) and b[i] == 0xFF and b[i + 1] != 0xDA:
            if b[i + 1] in (0xE1, 0xEB, 0xED, 0xFE): say(where + ":1", "the picture carries a %s block" % {0xE1: "EXIF/XMP", 0xEB: "C2PA", 0xED: "IPTC", 0xFE: "comment"}[b[i + 1]])
            i += 2 + int.from_bytes(b[i + 2:i + 4], "big")
        return True
    return False


def gif(where, b):
    """reads a GIF block by block: only pictures and the loop count may be in it, and nothing after its end"""
    def blocks(i):
        out = b""
        while b[i]: out += b[i + 1:i + 1 + b[i]]; i += 1 + b[i]
        return i + 1, out
    table = lambda f: 3 * (2 << (f & 7)) if f & 128 else 0
    try:
        i = 13 + table(b[10])
        while b[i] != 0x3B:
            if b[i] == 0x2C: i, _ = blocks(i + 11 + table(b[i + 9]))
            elif b[i] == 0x21:
                kind = b[i + 1]; i, text = blocks(i + 2)
                if kind != 0xF9 and not (kind == 0xFF and text[:11] == b"NETSCAPE2.0" and len(text) == 14): say(where + ":1", "the picture carries a text block")
            else: raise ValueError
        if i + 1 != len(b): say(where + ":1", "something follows the end of the picture")
    except (IndexError, ValueError): say(where + ":1", "not a whole GIF")


def file(name, b, note=""):
    where = name + note; scan("name of " + where, name.encode())
    if re.fullmatch(r"docs/media/[a-z0-9-]+\.gif", name) and b[:6] == b"GIF89a":   # the moving pictures of the mod's page
        if len(b) > 8 << 20: say(where + ":1", "larger than 8 MB")
        return gif(where, b)
    if KINDS.search(name) and name not in ENV: say(where + ":1", "this kind of file does not belong here"); return
    if GAME.search(name): say(where + ":1", "an export of the game's data"); return
    if len(b) > LARGEST: say(where + ":1", "larger than %d KB" % (LARGEST >> 10)); return
    if b[:4] in (b"glTF", b"DDS "): say(where + ":1", "a model or texture under another name")
    if not picture(where, b) and b"\0" in b and b[:2] not in (b"\xff\xfe", b"\xfe\xff"): say(where + ":1", "a binary file")
    scan(where, b)
    if b[:2] in (b"\xff\xfe", b"\xfe\xff"): scan(where, b.decode("utf-16", "replace").encode())


def tracked():
    names = [n for n in git("ls-files", "-z").decode("utf-8").split("\0") if n]
    for n in names:
        if os.path.isfile(n):
            with open(n, "rb") as f: file(n, f.read())
    return len(names)


def commits(*which):
    ids = git("rev-list", *which).decode().split(); seen = set()
    for c in ids:
        short = "commit " + c[:10]; who = git("show", "-s", "--format=%an%x00%ae%x00%cn%x00%ce%x00%B", c).split(b"\0", 4)
        for role, name, mail in (("author", *who[:2]), ("committer", *who[2:4])):
            if (name.decode("utf-8", "replace"), mail.decode("utf-8", "replace")) != (NAME, MAIL): say(short, "its %s is not %s <%s>" % (role, NAME, MAIL))
        scan(short + " message", who[4])
        for row in git("diff-tree", "-r", "-z", "-m", "--root", "--no-commit-id", "--no-renames", "--diff-filter=d", "--format=", c).decode("utf-8").split("\0:"):
            if not row.strip("\0"): continue
            head, name = row.lstrip(":").rstrip("\0").split("\0")[:2]; mode, blob = head.split()[1], head.split()[3]
            if mode == "160000" or (blob, name) in seen: continue
            seen.add((blob, name)); file(name, git("cat-file", "blob", blob), " (%s)" % short)
    return len(ids)


def pushed():
    n = 0
    for row in sys.stdin.read().split("\n"):
        if not row.strip(): continue
        _, new, ref, old = row.split(); scan("name of " + ref, ref.encode())
        if not new.strip("0"): continue                                 # a branch is deleted
        if git("cat-file", "-t", new).strip() == b"tag":
            t = git("cat-file", "tag", new); m = re.search(rb"^tagger (.*) <(.*)> ", t, re.M); scan("tag " + ref, t.split(b"\n\n", 1)[-1])
            if not m or (m[1].decode(), m[2].decode()) != (NAME, MAIL): say("tag " + ref, "its tagger is not %s <%s>" % (NAME, MAIL))
        known = old.strip("0") and not subprocess.run(["git", "cat-file", "-e", old], capture_output=True).returncode
        n += commits(new, "^" + old) if known else commits(new, "--not", "--remotes")
    return n


if __name__ == "__main__":
    mode = sys.argv[1:] or [""]
    if mode not in ([""], ["--history"], ["--pre-push"]): print(__doc__); sys.exit(2)
    words(); files = tracked()
    born = not subprocess.run(["git", "rev-parse", "-q", "--verify", "HEAD"], capture_output=True).returncode
    n = pushed() if mode == ["--pre-push"] else 0 if not born else commits("HEAD") if mode == ["--history"] else commits("HEAD", "--not", "--remotes")
    for x in found: print(x)
    print("check_repo: %d files and %d commits, %s" % (files, n, "%d findings" % len(found) if found else "nothing found")); sys.exit(bool(found))
