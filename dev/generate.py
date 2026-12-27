"""Regenerates every generated file of the mod from dev/content_*.py."""
import importlib, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mcalib import write_module, resolve_summaries

# content_album comes last: it writes the Christmas Album, which counts entries from
# every other module, and the text of the option summaries that all of them use.
MODULES = ["content_wishes", "content_rivalry", "content_cycle", "content_politics", "content_history",
           "content_world", "content_saga", "content_album"]

loaded = [importlib.import_module(name) for name in MODULES]
keys, mods, values = resolve_summaries([x.m for x in loaded])
for x in loaded:
    if hasattr(x, "finish"):
        x.finish(keys)
for name, x in zip(MODULES, loaded):
    write_module(x.m, name)
    print("wrote", x.m.name, len(x.m.events), "events", len(x.m.jes), "journal entries", len(x.m.mods), "modifiers")
print("done. Now run: python3 dev/validate.py")
