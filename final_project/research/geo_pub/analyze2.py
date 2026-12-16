"""GEO-PUB/2 analysis: the GEO-PUB/1 analysis with the single pre-declared arm contrast of GEO-PUB/2.

    python -m research.geo_pub.analyze2 --run /path/outside/repo/geo-pub2 --out docs/results/geo_pub_2

``analyze.py`` is bound by the GEO-PUB/1 freeze record and is not edited; this
wrapper only replaces its list of arm contrasts.
"""
from __future__ import annotations

from . import analyze

analyze.CONTRASTS = (("L320", "A320"),)

if __name__ == "__main__":
    analyze.main()
