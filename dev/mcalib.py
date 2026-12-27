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
        body = "".join(f"\t{k} = {v}\n" for k, v in types.items())
        self.mods.append(f'{key} = {{\n\ticon = "{ICON}{icon}"\n{body}}}\n')
        self.L(key, name)
        self.L(key + "_desc", desc)
        return key

    # ---------- events
    def event(self, eid, title, desc, flavor, options, video, icon="event_default.dds",
              trigger="is_player = yes", immediate="", extra="", portrait=False,
              descs=None, after="", hidden=False):
        """options: list of dicts {text, effect, trigger, default, key}
        descs: optional list of (trigger, text) for a first_valid desc; the last may have trigger None."""
        ns = self.namespace
        k = f"{ns}.{eid}"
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
            lines.append(f'\tevent_image = {{ video = "{video}" }}')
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
                if o.get("effect", "").strip():
                    body.append(ind(o["effect"], 2))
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
