"""Tiny generator for the Merry Christmas, Austin! mod.

Each content module (dev/content_*.py) describes events, journal entries and
modifiers as Python data with their English text side by side. generate.py
writes the game files and the localization from them. Edit the content
modules, then run:  python3 dev/generate.py
"""
import os, re, textwrap

# MCA_OUT lets dev/validate.py regenerate into a scratch folder to check that
# the committed files are up to date.
ROOT = os.environ.get("MCA_OUT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ICON = "gfx/interface/icons/timed_modifier_icons/"
EVICON = "gfx/interface/icons/event_icons/"
LANGS = ["braz_por", "english", "french", "german", "japanese", "korean",
         "polish", "russian", "simp_chinese", "spanish", "turkish"]


# Event art that fits the country: for the videos the mod uses most, a country
# whose capital is in Asia, the Middle East, Africa or Latin America (or a later
# era) gets a matching Victoria 3 video instead. The first block whose trigger
# holds is shown; the last block has no trigger. Every video here is one of the
# game's own.
ROTATE = {
    "unspecific_world_fair": [("mca_art_asia = yes", "asia_farmers_market"),
                              ("mca_art_middle_east = yes", "middleeast_upperclass_party"),
                              ("mca_art_africa = yes", "africa_city_center"),
                              ("mca_art_latin_america = yes", "southamerica_aristocrats")],
    "europenorthamerica_rich_and_poor": [("mca_art_asia = yes", "asia_poor_people_moving"),
                                         ("mca_art_middle_east = yes", "middleeast_middleclass_cafe"),
                                         ("mca_art_africa = yes", "africa_city_center"),
                                         ("mca_art_latin_america = yes", "southamerica_aristocrats")],
    "europenorthamerica_capitalists_meeting": [("mca_art_asia = yes", "asia_farmers_market"),
                                               ("mca_art_middle_east = yes", "middleeast_upperclass_party"),
                                               ("mca_art_africa = yes", "africa_diplomats_negotiating"),
                                               ("mca_art_latin_america = yes", "southamerica_aristocrats")],
    "europenorthamerica_london_center": [("mca_art_asia = yes", "asia_farmers_market"),
                                         ("mca_art_middle_east = yes", "middleeast_middleclass_cafe"),
                                         ("mca_art_africa = yes", "africa_city_center"),
                                         ("mca_art_latin_america = yes", "southamerica_aristocrats")],
    "unspecific_ruler_speaking_to_people": [("mca_art_asia = yes", "asia_union_leader"),
                                            ("mca_art_africa = yes", "africa_leader_arguing"),
                                            ("mca_art_latin_america = yes", "southamerica_election")],
    "unspecific_signed_contract": [("mca_art_asia = yes", "asia_politician_parliament_motion"),
                                   ("mca_art_africa = yes", "africa_diplomats_negotiating")],
    "europenorthamerica_springtime_of_nations": [("mca_art_asia = yes", "asia_sepoy_mutiny"),
                                                 ("mca_art_africa = yes", "africa_public_protest")],
    "unspecific_military_parade": [("game_date >= 1900.1.1", "europenorthamerica_before_the_battle")],
    "southamerica_factory_opening": [("game_date >= 1885.1.1", "unspecific_gears_pistons")],
    "middleeast_battlefield_trenches": [("game_date < 1880.1.1", "europenorthamerica_before_the_battle")],
}


def event_images(video, tabs=1):
    """The event_image lines for a video, with the regional and era variants first."""
    t = "\t" * tabs
    lines = [f'{t}event_image = {{\n{t}\ttrigger = {{ {trig} }}\n{t}\tvideo = "{alt}"\n{t}}}'
             for trig, alt in ROTATE.get(video, [])]
    lines.append(f'{t}event_image = {{ video = "{video}" }}')
    return "\n".join(lines)


# ---------------------------------------------------------------- shared registries
# Filled while the content modules are imported; dev/generate.py reads them before
# it writes anything, so a module can use what another module defines.
ALL_MODS = {}      # modifier key -> its modifier types (dict of name -> number)
SUM_PENDING = {}   # placeholder number -> the option's effect text
ALBUM = {}         # Christmas Album category -> set of "seen" flags


def ind(text, n):
    text = textwrap.dedent(text).strip("\n")
    return "\n".join(("\t" * n + l) if l.strip() else "" for l in text.split("\n"))


class Module:
    """One generated content area: some events, JEs, modifiers, decisions and text."""

    def __init__(self, name, namespace=None):
        self.name = name
        self.namespace = namespace
        self.events = []
        self.jes = []
        self.mods = []
        self.decisions = []
        self.values = []
        self.loc = []          # (key, text)
        self.on_actions = []   # raw text
        self.triggers = []     # raw scripted triggers
        self.effects = []      # raw scripted effects
        self.customloc = []    # raw customizable localization

    # ---------- localization
    def L(self, key, text):
        self.loc.append((key, text))

    # ---------- modifiers
    def mod(self, key, name, desc, icon="modifier_flag_positive.dds", **types):
        ALL_MODS[key] = types
        body = "".join(f"\t{k} = {v}\n" for k, v in types.items())
        self.mods.append(f'{key} = {{\n\ticon = "{ICON}{icon}"\n{body}}}\n')
        self.L(key, name)
        self.L(key + "_desc", desc)
        return key

    # ---------- events
    def event(self, eid, title, desc, flavor, options, video, icon="event_default.dds",
              trigger="is_player = yes", immediate="", extra="", portrait=False,
              descs=None, after="", hidden=False, album=None):
        """options: list of dicts {text, effect, trigger, default, key}
        descs: optional list of (trigger, text) for a first_valid desc; the last may have trigger None."""
        ns = self.namespace
        k = f"{ns}.{eid}"
        # album: ("event", category) marks the event as seen in the Christmas Album when it
        # fires; ("option", category) marks each option as its own album entry when picked.
        if album and album[0] == "event":
            flag = f"mca_seen_{ns}_{eid}"
            ALBUM.setdefault(album[1], set()).add(flag)
            immediate = f"mca_album_mark = {{ FLAG = {flag} CAT = {album[1]} }}\n" + textwrap.dedent(immediate).strip("\n")
        lines = [f"{k} = {{", "\ttype = country_event", "\tplacement = root"]
        if hidden:
            lines.append("\thidden = yes")
        else:
            lines.append(f"\ttitle = {k}.t")
            if descs:
                lines.append("\tdesc = {\n\t\tfirst_valid = {")
                for n, (trig, text) in enumerate(descs):
                    dk = f"{k}.d{n}"
                    self.L(dk, text)
                    if trig:
                        lines.append(f"\t\t\ttriggered_desc = {{\n\t\t\t\ttrigger = {{\n" + ind(trig, 5) + f"\n\t\t\t\t}}\n\t\t\t\tdesc = {dk}\n\t\t\t}}")
                    else:
                        lines.append(f"\t\t\ttriggered_desc = {{\n\t\t\t\tdesc = {dk}\n\t\t\t}}")
                lines.append("\t\t}\n\t}")
            else:
                lines.append(f"\tdesc = {k}.d")
                self.L(f"{k}.d", desc)
            lines.append(f"\tflavor = {k}.f")
            lines.append(event_images(video))
            if portrait:
                lines.append("\tgui_window = event_window_1char_tabloid")
                lines.append("\tleft_icon = scope:austin")
                lines.append('\ton_opened_soundeffect = "event:/SFX/Events/misc/1Character_Banner"')
            lines.append('\ton_created_soundeffect = "event:/SFX/UI/Alerts/event_appear"')
            lines.append(f'\ticon = "{EVICON}{icon}"')
            lines.append("\tduration = 3")
            self.L(f"{k}.t", title)
            self.L(f"{k}.f", flavor)
        if extra:
            lines.append(ind(extra, 1))
        lines.append("\ttrigger = {\n" + ind(trigger, 2) + "\n\t}")
        imm = immediate
        if portrait:
            imm = "mca_save_austin_scope = yes\n" + textwrap.dedent(imm)
        if imm.strip():
            lines.append("\timmediate = {\n" + ind(imm, 2) + "\n\t}")
        letters = "abceghijklmnopqrsuvwxyz"  # no d, f or t: those are the desc, flavor and title keys
        if not hidden:
            if not any(o.get("default") for o in options):
                options[0]["default"] = True
            for n, o in enumerate(options):
                ok = f"{k}.{o.get('key', letters[n])}"
                self.L(ok, o["text"])
                body = [f"\t\tname = {ok}"]
                if o.get("trigger"):
                    body.append("\t\ttrigger = {\n" + ind(o["trigger"], 3) + "\n\t\t}")
                if o.get("default"):
                    body.append("\t\tdefault_option = yes")
                eff = o.get("effect", "")
                if album and album[0] == "option":
                    flag = f"mca_seen_{ns}_{eid}_{o.get('key', letters[n])}"
                    ALBUM.setdefault(album[1], set()).add(flag)
                    eff = textwrap.dedent(eff).strip("\n") + f"\nmca_album_mark = {{ FLAG = {flag} CAT = {album[1]} }}"
                if eff.strip():
                    # A one-line summary of Cheer, money, authority and legitimacy goes first;
                    # dev/generate.py fills it in once every module is loaded.
                    n_sum = len(SUM_PENDING)
                    SUM_PENDING[n_sum] = eff
                    body.append(f"\t\t#MCA_SUM_{n_sum}#")
                    body.append(ind(eff, 2))
                lines.append("\toption = {\n" + "\n".join(body) + "\n\t}")
        if after.strip():
            lines.append("\tafter = {\n" + ind(after, 2) + "\n\t}")
        lines.append("}\n")
        self.events.append("\n".join(lines))
        return k

    # ---------- journal entries
    def je(self, key, name, reason, goal, body, icon="event_industry.dds", group="je_group_objectives"):
        self.jes.append(f"{key} = {{\n\ticon = \"{EVICON}{icon}\"\n\tgroup = {group}\n" + ind(body, 1) +
                        "\n\tshould_be_pinned_by_default_uninvolved_or_context = yes\n}\n")
        self.L(key, name)
        self.L(key + "_reason", reason)
        self.L(key + "_goal", goal)
        self.L(key + "_status", goal)
        self.L(key + "_progress", goal)

    def decision(self, key, name, desc, body):
        self.decisions.append(f"{key} = {{\n" + ind(body, 1) + "\n\tai_chance = {\n\t\tvalue = 0\n\t}\n}\n")
        self.L(key, name)
        self.L(key + "_desc", desc)


def esc(text):
    return text.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


def write_bom(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8-sig", newline="\n") as f:
        f.write(text)


def write_module(m, source):
    ns = m.namespace
    head = f"# Generated by dev/generate.py from dev/{source}.py. Edit that file, not this one.\n\n"
    if m.events:
        write_bom(f"{ROOT}/events/{m.name}.txt", head + f"namespace = {ns}\n\n" + "\n".join(m.events))
    if m.jes:
        write_bom(f"{ROOT}/common/journal_entries/{m.name}.txt", head + "\n".join(m.jes))
    if m.mods:
        write_bom(f"{ROOT}/common/modifiers/{m.name}.txt", head + "\n".join(m.mods))
    if m.decisions:
        write_bom(f"{ROOT}/common/decisions/{m.name}.txt", head + "\n".join(m.decisions))
    if m.values:
        write_bom(f"{ROOT}/common/script_values/{m.name}.txt", head + "\n".join(m.values))
    if m.triggers:
        write_bom(f"{ROOT}/common/scripted_triggers/{m.name}.txt", head + "\n".join(m.triggers))
    if m.effects:
        write_bom(f"{ROOT}/common/scripted_effects/{m.name}.txt", head + "\n".join(m.effects))
    if m.on_actions:
        write_bom(f"{ROOT}/common/on_actions/{m.name}.txt", head + "\n".join(m.on_actions))
    if m.customloc:
        write_bom(f"{ROOT}/common/customizable_localization/{m.name}.txt", head + "\n".join(m.customloc))
    seen = set()
    for k, t in m.loc:
        if k in seen:
            raise SystemExit(f"duplicate loc key {k}")
        seen.add(k)
    for lang in LANGS:
        # Translations live in dev/translations/<lang>/, keyed like the game files.
        # A key with no translation falls back to the English text.
        tr = {} if lang == "english" else load_translations(lang, m.name)
        out = []
        for k, t in m.loc:
            out.append(f' {k}: "{tr[k]}"' if k in tr else f' {k}: "{esc(t)}"')
        write_bom(f"{ROOT}/localization/{lang}/{m.name}_l_{lang}.yml", f"l_{lang}:\n" + "\n".join(out) + "\n")


SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOC_LINE = re.compile(r'^ ([A-Za-z0-9_.\-]+):\d* "(.*)"\s*$')


def load_translations(lang, name):
    """Reads dev/translations/<lang>/<name>_l_<lang>.yml (already escaped game text)."""
    path = f"{SRC}/dev/translations/{lang}/{name}_l_{lang}.yml"
    out = {}
    if os.path.exists(path):
        for line in open(path, encoding="utf-8-sig"):
            mt = LOC_LINE.match(line)
            if mt:
                out[mt.group(1)] = mt.group(2)
    return out


# ---------------------------------------------------------------- option summaries
# Each option that costs or gives money, authority or legitimacy starts its tooltip with
# one line that sums it up, for example "In short: Christmas Cheer +10 · Treasury: 1% of
# GDP · Authority +25". The key encodes the line (mca_sum_c10_t1_a25), so the hand-written
# events can use the same keys; content_album.py writes the text for every key in use.
SUM_KEY = re.compile(r"\bmca_sum_[a-z0-9_]+")
MONEY_CODES = {0.005: "05", 0.01: "1", 0.015: "15", 0.02: "2"}


def _blocks(text):
    """Top-level 'name = { ... }' blocks of a script file, as name -> body text."""
    out, depth, name, start = {}, 0, None, 0
    for mt in re.finditer(r"#[^\n]*|\{|\}|^([A-Za-z0-9_]+)\s*=\s*\{", text, re.M):
        tok = mt.group(0)
        if tok.startswith("#"):
            continue
        if mt.group(1) and depth == 0:
            name, start, depth = mt.group(1), mt.end(), 1
        elif tok.endswith("{"):
            depth += 1
        elif tok == "}":
            depth -= 1
            if depth == 0 and name:
                out[name] = text[start:mt.start()]
                name = None
    return out


def _hand_files(sub):
    folder = os.path.join(SRC, sub)
    for f in sorted(os.listdir(folder)):
        p = os.path.join(folder, f)
        if f.endswith(".txt") and "Generated by dev/generate.py" not in open(p, encoding="utf-8-sig").read(200):
            yield open(p, encoding="utf-8-sig").read()


def _value_table(modules):
    """Script value name -> (share of GDP, scaled by the rival's strength)."""
    texts = list(_hand_files("common/script_values")) + [v for mm in modules for v in mm.values]
    table = {}
    for text in texts:
        for name, body in _blocks(text).items():
            if not re.search(r"value\s*=\s*gdp\b", body):
                continue
            if re.search(r"multiply\s*=\s*var:", body):
                table[name] = None  # depends on a variable: no fixed share to show
                continue
            mults = re.findall(r"multiply\s*=\s*(-?[0-9.]+)", body)
            share = float(mults[0]) if mults else 1.0
            table[name] = (share, "mca_rival_strength" in body)
    return table


def _mod_table():
    table = dict(ALL_MODS)
    for text in _hand_files("common/modifiers"):
        for name, body in _blocks(text).items():
            table[name] = {k: float(v) for k, v in re.findall(r"(\w+)\s*=\s*(-?[0-9.]+)", body)}
    return table


def summary_key(effect, mods, values):
    """The mca_sum_ key for an option's effects, or None when no line is needed."""
    if re.search(r"\brandom_list\b|\brandom\s*=\s*\{", effect):
        return None  # the outcome is uncertain, so a sum would mislead
    cheer = sum(int(n) * (-1 if minus else 1)
                for minus, n in re.findall(r"\bmca_cheer_(minus_)?(\d+)\s*=\s*yes", effect))
    money, rival = 0.0, False
    if any(values.get(n, ()) is None for n in re.findall(r"add_treasury\s*=\s*(?:\{\s*value\s*=\s*)?(\w+)", effect)):
        return None
    for name, mult in re.findall(r"add_treasury\s*=\s*\{\s*value\s*=\s*(\w+)\s+multiply\s*=\s*(-?[0-9.]+)\s*\}", effect):
        if name in values:
            money += values[name][0] * float(mult)
            rival |= values[name][1]
    for name in re.findall(r"add_treasury\s*=\s*([A-Za-z_]\w*)", effect):
        if name in values:
            money += values[name][0]
            rival |= values[name][1]
    auth = legit = 0
    for name in re.findall(r"add_modifier\s*=\s*\{\s*name\s*=\s*(\w+)", effect):
        t = mods.get(name, {})
        auth += int(round(float(t.get("country_authority_add", 0))))
        legit += int(round(float(t.get("country_legitimacy_base_add", 0))))
    if not (money or auth or legit):
        return None
    parts = []
    if cheer:
        parts.append(f"c{cheer}" if cheer > 0 else f"cm{-cheer}")
    if money:
        code = MONEY_CODES.get(round(abs(money), 4))
        if code is None:
            raise SystemExit(f"no summary text for a treasury change of {money} of GDP")
        parts.append(("tr" if rival else "t") + ("g" if money > 0 else "") + code)
    if auth:
        parts.append(f"a{auth}" if auth > 0 else f"am{-auth}")
    if legit:
        parts.append(f"l{legit}" if legit > 0 else f"lm{-legit}")
    return "mca_sum_" + "_".join(parts)


def summary_text(key):
    """The localization text for a mca_sum_ key: references to translated words, and numbers."""
    out = []
    for tok in key[len("mca_sum_"):].split("_"):
        mt = re.fullmatch(r"(cm|c|am|a|lm|l)(\d+)", tok)
        if mt:
            label = {"c": "cheer", "a": "authority", "l": "legitimacy"}[mt.group(1)[0]]
            out.append(f"${'mca_sum_' + label}$ {'-' if mt.group(1).endswith('m') else '+'}{mt.group(2)}")
        else:
            out.append(f"$mca_sum_w_{tok}$")
    return "$mca_sum_lead$ " + " · ".join(out)


def money_atoms():
    """The words for each treasury change a summary can show (key suffix -> English)."""
    pct = {"05": "0.5", "1": "1", "15": "1.5", "2": "2"}
    dbl = {"05": "1", "1": "2", "15": "3", "2": "4"}
    atoms = {}
    for c, p in pct.items():
        atoms[f"t{c}"] = f"Treasury -{p}% of GDP"
        atoms[f"tg{c}"] = f"Treasury +{p}% of GDP"
        atoms[f"tr{c}"] = f"Treasury -{p}% to -{dbl[c]}% of GDP, by the rival's size"
        atoms[f"trg{c}"] = f"Treasury +{p}% to +{dbl[c]}% of GDP, by the rival's size"
    return atoms


def resolve_summaries(modules):
    """Puts the summary line into every generated option. Returns the keys in use."""
    mods, values = _mod_table(), _value_table(modules)
    used = set()
    for mm in modules:
        def fill(mt):
            key = summary_key(SUM_PENDING[int(mt.group(1))], mods, values)
            if key:
                used.add(key)
                return f"\t\tcustom_tooltip = {key}"
            return "\x00"
        mm.events = [re.sub(r"\t\t#MCA_SUM_(\d+)#", fill, e).replace("\x00\n", "") for e in mm.events]
    for text in _hand_files("events"):
        used.update(SUM_KEY.findall(text))
    return sorted(used), mods, values
