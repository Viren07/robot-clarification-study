"""One place that resolves a scene id to its text, across the three generations of scenes.

  S1-S31   build_paired.SC          the original scenes
  S32-S37  scenes_g                 written for the batch G pilot
  S38-S47  scenes_new               written for the remaining 210

Three modules held scenes and two builders each reached for a different one, so a new batch
could only use the scenes its own module knew about.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))


def scene_text(n):
    from scenes_new import SCENES as NEW
    if n in NEW:
        return NEW[n]
    from scenes_g import SCENES as G
    if n in G:
        return G[n]
    from build_paired import scene_text as original
    return original(n)


def available():
    from scenes_new import SCENES as NEW
    from scenes_g import SCENES as G
    from build_paired import SC
    return sorted(set(SC) | set(G) | set(NEW))
