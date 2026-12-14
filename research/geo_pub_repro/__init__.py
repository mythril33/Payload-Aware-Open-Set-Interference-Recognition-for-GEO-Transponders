"""Reproduction of the GEO-PUB/1 and GEO-PUB/2 trainings and bit-level comparison with the committed records.

This package lives outside ``research/geo_pub`` on purpose: every ``*.py`` file
in that directory is hashed into the GEO-PUB freeze records, so nothing may be
added there. ``compare`` is read-only and imports neither torch nor the
simulator; ``stages`` drives the existing ``research.geo_pub`` command-line
stages as subprocesses and never bypasses their own guards.
"""
