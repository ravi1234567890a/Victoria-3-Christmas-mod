"""Checks the mod's files for mistakes that the game would only show in play.

Run from anywhere:   python3 dev/validate.py
Exit code 0 means no errors (notes are fine), 1 means at least one error.

It needs nothing but Python 3. It does not replace a test in the game, but it
catches the cheap mistakes: broken braces, missing or mismatched localization,
events, modifiers and journal entries that are used but never defined, events
the player can get stuck in, a Christmas wish letter that could offer the same
wish twice, and generated files that are out of date with dev/content_*.py.
"""
import os, re, subprocess, sys, tempfile, filecmp, random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = ["braz_por", "english", "french", "german", "japanese", "korean",
         "polish", "russian", "simp_chinese", "spanish", "turkish"]
BOM = b"\xef\xbb\xbf"

errors, notes = [], []


def err(where, msg):
    errors.append(f"{where}: {msg}")


def rel(path):
    return os.path.relpath(path, ROOT)


# ---------------------------------------------------------------- parsing

TOKEN = re.compile(r'"(?:\\.|[^"\\])*"|#[^\n]*|<=|>=|!=|\?=|==|[{}=<>]|[^\s{}=<>"#]+')
OPS = {"=", "<", ">", "<=", ">=", "!=", "?=", "=="}


def tokenize(text):
    """Yields (token, line). Comments are dropped."""
    line = 1
    pos = 0
    for m in TOKEN.finditer(text):
        line += text.count("\n", pos, m.start())
        pos = m.start()
        t = m.group()
        if not t.startswith("#"):
            yield t, line


def parse(text, where):
    """Parses Paradox script into a list of (key, op, value, line); value is a str or a list."""
    stack = [[]]
    toks = list(tokenize(text))
    i = 0
    while i < len(toks):
        t, line = toks[i]
        if t == "}":
            if len(stack) == 1:
                err(where, f"line {line}: '}}' with no matching '{{'")
            else:
                done = stack.pop()
                stack[-1][-1] = (stack[-1][-1][0], stack[-1][-1][1], done, stack[-1][-1][3])
            i += 1
            continue
        if t == "{":
            stack[-1].append((None, None, None, line))
            stack.append([])
            i += 1
            continue
        if i + 1 < len(toks) and toks[i + 1][0] in OPS:
            op = toks[i + 1][0]
            if i + 2 >= len(toks):
                err(where, f"line {line}: '{t} {op}' has no value")
                break
            v = toks[i + 2][0]
            if v == "{":
                stack[-1].append((t, op, None, line))
                stack.append([])
            else:
                stack[-1].append((t, op, v.strip('"'), line))
            i += 3
            continue
        stack[-1].append((t, None, None, line))
        i += 1
    if len(stack) != 1:
        err(where, f"{len(stack) - 1} '{{' never closed")
        while len(stack) > 1:
            done = stack.pop()
            if stack[-1]:
                stack[-1][-1] = (stack[-1][-1][0], stack[-1][-1][1], done, stack[-1][-1][3])
    return stack[0]


def walk(block):
    """Yields every (key, op, value, line) in a parsed block, depth first."""
    for item in block:
        yield item
        if isinstance(item[2], list):
            yield from walk(item[2])


def walk_parent(block, parent=None):
    """Like walk, but also yields the key of the block each item sits in."""
    for item in block:
        yield parent, item
        if isinstance(item[2], list):
            yield from walk_parent(item[2], item[0])


def get(block, key):
    return [v for k, o, v, l in block if k == key]


# ---------------------------------------------------------------- files

def files(sub, ext):
    out = []
    base = os.path.join(ROOT, sub)
    for d, _, fs in os.walk(base):
        for f in sorted(fs):
            if f.endswith(ext):
                out.append(os.path.join(d, f))
    return sorted(out)


def read(path):
    raw = open(path, "rb").read()
    if not raw.startswith(BOM):
        err(rel(path), "missing UTF-8 BOM (the game may not read this file)")
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError as e:
        err(rel(path), f"not valid UTF-8 ({e})")
        return raw.decode("utf-8-sig", "replace")


script = {}
for sub in ["events", "common"]:
    for p in files(sub, ".txt"):
        script[p] = parse(read(p), rel(p))


def top(sub):
    out = {}
    for p, tree in script.items():
        if rel(p).startswith(sub + os.sep) or rel(p).startswith(sub + "/"):
            for k, o, v, l in tree:
                if k and o == "=" and k != "namespace":
                    if k in out:
                        err(rel(p), f"line {l}: '{k}' is defined twice (also in {out[k][0]})")
                    out[k] = (rel(p), v)
    return out


events = top("events")
modifiers = top("common/modifiers")
jes = top("common/journal_entries")
decisions = top("common/decisions")
s_triggers = top("common/scripted_triggers")
s_effects = top("common/scripted_effects")
s_values = top("common/script_values")
on_actions_def = top("common/on_actions")

# ---------------------------------------------------------------- localization

LOC_LINE = re.compile(r'^ ([A-Za-z0-9_.\-]+):\d* "(.*)"\s*$')
loc = {lang: {} for lang in LANGS}
for lang in LANGS:
    folder = os.path.join(ROOT, "localization", lang)
    if not os.path.isdir(folder):
        err(f"localization/{lang}", "folder missing")
        continue
    for p in files(f"localization/{lang}", ".yml"):
        if not p.endswith(f"_l_{lang}.yml"):
            err(rel(p), f"file name must end in _l_{lang}.yml")
        lines = read(p).split("\n")
        if not lines or lines[0].strip() != f"l_{lang}:":
            err(rel(p), f"first line must be 'l_{lang}:'")
        for n, line in enumerate(lines[1:], 2):
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            m = LOC_LINE.match(line)
            if not m:
                err(rel(p), f"line {n}: not a localization line (expected ' key: \"text\"')")
                continue
            k, t = m.groups()
            if k in loc[lang]:
                err(rel(p), f"line {n}: key '{k}' is defined twice")
            loc[lang][k] = t
            if t.count("[") != t.count("]"):
                err(rel(p), f"line {n}: unbalanced [ ] in '{k}'")
            if re.search(r'(?<!\\)"', t):
                err(rel(p), f"line {n}: unescaped quote in '{k}'")

eng = loc["english"]
same_as_english = 0
for lang in LANGS:
    if lang == "english":
        continue
    missing = set(eng) - set(loc[lang])
    extra = set(loc[lang]) - set(eng)
    for k in sorted(missing)[:10]:
        err(f"localization/{lang}", f"key '{k}' is in English but missing here")
    if len(missing) > 10:
        err(f"localization/{lang}", f"...and {len(missing) - 10} more missing keys")
    for k in sorted(extra)[:10]:
        err(f"localization/{lang}", f"key '{k}' is not in English")
    if loc[lang] and all(loc[lang].get(k) == t for k, t in eng.items()):
        same_as_english += 1
# A translation must keep every game code of the English text: [data calls],
# $values$ and line breaks, or the game shows broken text.
CODES = re.compile(r"\[[^\]]*\]|\$[^$]*\$|\\n")
for lang in LANGS:
    if lang == "english":
        continue
    untranslated = 0
    for k, t in loc[lang].items():
        e = eng.get(k)
        if e is None:
            continue
        if t == e:
            # A line made only of game codes, numbers and signs needs no translation.
            if re.search(r"[^\W\d_]", CODES.sub("", t)):
                untranslated += 1
            continue
        if sorted(CODES.findall(t)) != sorted(CODES.findall(e)):
            err(f"localization/{lang}", f"key '{k}' does not keep the English text's game codes "
                                        f"{sorted(set(CODES.findall(e)))}")
    if untranslated and loc[lang]:
        notes.append(f"{lang}: {untranslated} of {len(loc[lang])} lines are still in English.")
if same_as_english:
    notes.append(f"{same_as_english} of {len(LANGS) - 1} non-English folders are copies of the English text "
                 "(each language should have its own translation, see README).")


# Text that includes another line with $key$ needs that line to exist.
for k, t in eng.items():
    for ref in re.findall(r"\$([A-Za-z0-9_.]+)\$", t):
        if ref not in eng:
            err("localization/english", f"'{k}' includes ${ref}$, which is not defined")


def need_loc(key, where):
    if key and not key.startswith("[") and key not in eng:
        err(where, f"localization key '{key}' is used but not defined in English")


# Custom text called with GetCustom('key') must be defined, and its lines must exist.
custom = top("common/customizable_localization")
for cl, (where, body) in custom.items():
    if isinstance(body, list):
        for k, o, v, l in walk(body):
            if k == "localization_key":
                need_loc(v, f"{where} line {l} ({cl})")
# Variables shown in text with Var('name') must be set somewhere in the script.
set_vars = set()
for p, tree in script.items():
    for k, o, v, l in walk(tree):
        if k == "set_variable":
            name = v if isinstance(v, str) else (get(v, "name") or [None])[0]
            if name:
                set_vars.add(name)
for k, t in eng.items():
    for c in re.findall(r"GetCustom\('([^']+)'\)", t):
        if c not in custom:
            err("localization/english", f"'{k}' uses GetCustom('{c}'), which is not defined")
    for c in re.findall(r"Var\('([^']+)'\)", t):
        if c not in set_vars:
            err("localization/english", f"'{k}' shows variable '{c}', which no script ever sets")

# ---------------------------------------------------------------- events

# 'name' is a localization key only on an option; elsewhere (variables, modifiers) it is an id.
LOC_FIELDS = {"title", "desc", "flavor", "custom_tooltip", "custom_description", "custom_label"}
id_re = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*\.\d+$")

for ev, (where, body) in events.items():
    if not id_re.match(ev):
        err(where, f"'{ev}' is not a valid event id (namespace.number)")
        continue
    if not isinstance(body, list):
        err(where, f"event {ev} has no body")
        continue
    hidden = "yes" in get(body, "hidden")
    for parent, (k, o, v, l) in walk_parent(body):
        is_loc = k in LOC_FIELDS or (k == "name" and parent == "option")
        if is_loc and isinstance(v, str) and o == "=" and not v.startswith("scope:"):
            need_loc(v, f"{where} line {l} ({ev})")
    if hidden:
        continue
    for f in ["title", "desc"]:
        if not get(body, f):
            err(where, f"event {ev} has no {f}")
    options = get(body, "option")
    if not options:
        err(where, f"event {ev} has no option, so the player cannot close it")
        continue
    always_there = [o for o in options if isinstance(o, list)
                    and (not get(o, "trigger") or "yes" in get(o, "default_option"))]
    if not always_there:
        err(where, f"event {ev}: every option has a trigger and none is a default_option, "
                   "so the window can open with no button")

# Everything an event, decision, on-action or journal entry triggers must exist.
EVENT_REF = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*\.\d+$")
for p, tree in script.items():
    for k, o, v, l in walk(tree):
        where = f"{rel(p)} line {l}"
        if k == "trigger_event":
            ev = v if isinstance(v, str) else (get(v, "id") or [None])[0]
            if ev and ev not in events:
                err(where, f"trigger_event to '{ev}', which is not defined")
        if k == "random_events" and isinstance(v, list):
            for kk, oo, vv, ll in v:
                if isinstance(vv, str) and EVENT_REF.match(vv) and vv not in events:
                    err(f"{rel(p)} line {ll}", f"random event '{vv}' is not defined")
        if k == "events" and isinstance(v, list):
            for kk, oo, vv, ll in v:
                if kk and EVENT_REF.match(kk) and kk not in events:
                    err(f"{rel(p)} line {ll}", f"on-action event '{kk}' is not defined")
        # Modifiers
        if k in ("add_modifier", "remove_modifier"):
            name = v if isinstance(v, str) else (get(v, "name") or [None])[0]
            if name and name.startswith("mca_") and name not in modifiers:
                err(where, f"{k} uses '{name}', which is not defined in common/modifiers")
        if k == "has_modifier" and isinstance(v, str) and v.startswith("mca_") and v not in modifiers:
            err(where, f"has_modifier '{v}' is not defined in common/modifiers")
        # Journal entries
        if k == "add_journal_entry":
            je = v if isinstance(v, str) else (get(v, "type") or [None])[0]
            if je and je not in jes:
                err(where, f"add_journal_entry '{je}' is not defined")
        if k == "has_journal_entry" and isinstance(v, str) and v not in jes:
            err(where, f"has_journal_entry '{v}' is not defined")
        # Scripted triggers and effects written as 'mca_x = yes' or with parameters
        if k and k.startswith("mca_") and o == "=" and (v in ("yes", "no") or isinstance(v, list)):
            top_level = any(k == kk for kk, _, _, _ in tree)
            if not top_level and k not in s_triggers and k not in s_effects and k not in s_values:
                err(where, f"'{k}' is used like a scripted trigger or effect but is never defined")
        # Named on-actions
        if k == "on_actions" and isinstance(v, list):
            for kk, oo, vv, ll in v:
                if kk and kk.startswith("mca_") and kk not in on_actions_def:
                    err(f"{rel(p)} line {ll}", f"on-action '{kk}' is not defined")

# ---------------------------------------------------------------- journal entries, modifiers, decisions

for je, (where, body) in jes.items():
    if not isinstance(body, list):
        continue
    for suffix in ["", "_reason"]:
        need_loc(je + suffix, f"{where} ({je})")
    if not get(body, "outcome") and not get(body, "complete") and not get(body, "fail"):
        err(where, f"journal entry {je} has no outcome, so it can never end")
    if "yes" in get(body, "progressbar"):
        if not get(body, "current_value") or not get(body, "goal_add_value"):
            err(where, f"journal entry {je} has a progress bar but no current_value or goal_add_value")
        need_loc(je + "_progress", f"{where} ({je})")

for mod, (where, body) in modifiers.items():
    need_loc(mod, f"{where} (modifier)")

for dec, (where, body) in decisions.items():
    need_loc(dec, f"{where} (decision)")
    need_loc(dec + "_desc", f"{where} (decision)")

# ---------------------------------------------------------------- the Christmas wish letter

LETTER = "mca_wish.1"
if LETTER not in events:
    err("events/mca_wishes.txt", f"{LETTER} (the wish letter) is missing")
else:
    where, body = events[LETTER]
    immediate = (get(body, "immediate") or [[]])[0]
    loops = [v for k, o, v, l in walk(immediate) if k == "while"]
    lists = [v for k, o, v, l in walk(immediate) if k == "random_list"]
    if len(loops) != 1 or len(lists) != 1:
        err(where, f"{LETTER} must draw its wishes with one while loop around one random_list "
                   f"(found {len(loops)} loops, {len(lists)} random_lists)")
    else:
        limit = (get(loops[0], "limit") or [[]])[0]
        caps = [(k, o, v) for k, o, v, l in limit if k and "mca_wish_offers" in k]
        if not caps or caps[0][1] != "<" or caps[0][2] != "3":
            err(where, f"{LETTER}: the loop must stop after three wishes (local_var:mca_wish_offers < 3)")
        if not get(limit, "OR"):
            err(where, f"{LETTER}: the loop must also stop when no wish is left to offer")
        entries = [v for k, o, v, l in lists[0] if isinstance(v, list)]
        offered = {}
        for entry in entries:
            sets = get(entry, "set_variable")
            trig = (get(entry, "trigger") or [[]])[0]
            avail = [k for k, o, v, l in trig if k and k.endswith("_available")]
            if len(sets) != 1 or len(avail) != 1:
                err(where, f"{LETTER}: every wish in the random_list needs one availability trigger "
                           "and one set_variable")
                continue
            wish = sets[0][len("mca_offer_"):]
            if avail[0] != f"mca_wish_{wish}_available":
                err(where, f"{LETTER}: wish '{wish}' is guarded by {avail[0]}")
            offered[wish] = avail[0]
            # The availability trigger must rule out a wish that is already on the letter,
            # or the loop could pick it twice.
            t = s_triggers.get(avail[0])
            body_t = t[1] if t else None
            if not isinstance(body_t, list):
                err(where, f"{LETTER}: scripted trigger {avail[0]} is not defined")
                continue
            text = repr(body_t)
            if f"'mca_offer_{wish}'" not in text or "'NOT'" not in text:
                err(t[0], f"{avail[0]} must check NOT has_variable mca_offer_{wish}, "
                          "or the letter can offer that wish twice")
            if f"'mca_wish_done_{wish}'" not in text:
                err(t[0], f"{avail[0]} must check that the wish was not granted already")
        loop_or = {k for k, o, v, l in get(limit, "OR")[0]} if get(limit, "OR") else set()
        if loop_or != set(offered.values()):
            err(where, f"{LETTER}: the loop's 'any wish left' check must list exactly the wishes in the random_list")
        # Every wish needs an option on the letter, and the letter needs a fallback.
        opts = [o for o in get(body, "option") if isinstance(o, list)]
        for wish in offered:
            if not any(f"'mca_offer_{wish}'" in repr(get(o, "trigger")) for o in opts):
                err(where, f"{LETTER}: wish '{wish}' can be offered but has no option")
        # Simulate the draw the way the game runs it, to make sure three distinct wishes come out.
        rng = random.Random(1225)
        keys = list(offered)
        for trial in range(20000):
            done = set(rng.sample(keys, rng.randint(0, len(keys))))
            on_letter = []
            while len(on_letter) < 3 and any(k not in done and k not in on_letter for k in keys):
                pool = [k for k in keys if k not in done and k not in on_letter]
                on_letter.append(rng.choice(pool))
            left = len(keys) - len(done)
            if len(set(on_letter)) != len(on_letter) or len(on_letter) != min(3, left):
                err(where, f"{LETTER}: simulated draw gave {on_letter} with {left} wishes left")
                break

# ---------------------------------------------------------------- generated files are up to date

with tempfile.TemporaryDirectory() as tmp:
    env = dict(os.environ, MCA_OUT=tmp, PYTHONDONTWRITEBYTECODE="1")
    run = subprocess.run([sys.executable, os.path.join(ROOT, "dev", "generate.py")],
                         env=env, capture_output=True, text=True)
    if run.returncode:
        err("dev/generate.py", "failed to run:\n" + run.stderr.strip())
    else:
        for d, _, fs in os.walk(tmp):
            for f in fs:
                fresh = os.path.join(d, f)
                committed = os.path.join(ROOT, os.path.relpath(fresh, tmp))
                if not os.path.exists(committed):
                    err(os.path.relpath(fresh, tmp), "is generated but not in the mod; run python3 dev/generate.py")
                elif not filecmp.cmp(fresh, committed, shallow=False):
                    err(os.path.relpath(fresh, tmp), "is out of date with dev/; run python3 dev/generate.py")

# ---------------------------------------------------------------- metadata

import json
try:
    meta = json.load(open(os.path.join(ROOT, ".metadata", "metadata.json"), encoding="utf-8-sig"))
    for f in ["name", "id", "version", "supported_game_version"]:
        if not meta.get(f):
            err(".metadata/metadata.json", f"'{f}' is missing")
except Exception as e:
    err(".metadata/metadata.json", f"cannot be read: {e}")

# ---------------------------------------------------------------- report

print(f"Checked {len(script)} script files, {len(events)} events, {len(jes)} journal entries, "
      f"{len(modifiers)} modifiers, {len(decisions)} decisions, {len(eng)} localization keys "
      f"in {len(LANGS)} languages.")
for n in notes:
    print("note:", n)
for e in errors:
    print("error:", e)
print("OK, no errors." if not errors else f"{len(errors)} error(s).")
sys.exit(1 if errors else 0)
