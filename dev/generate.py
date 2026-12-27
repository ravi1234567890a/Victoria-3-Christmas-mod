"""Regenerates every generated file of the mod from dev/content_*.py."""
import importlib, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mcalib import write_module

MODULES = ["content_wishes", "content_rivalry", "content_cycle", "content_politics", "content_history", "content_world", "content_saga"]

for name in MODULES:
    mod = importlib.import_module(name)
    write_module(mod.m, name)
    print("wrote", mod.m.name, len(mod.m.events), "events", len(mod.m.jes), "journal entries", len(mod.m.mods), "modifiers")
print("done. Now run: python3 dev/validate.py")
