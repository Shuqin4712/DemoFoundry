"""Kit markup for {{PRODUCT}}: component functions and anchors.

Units: 1x logical px. Components describe how things look; position comes from
the caller. Child ids are ``<instance id>-<part>``. Every constant cites its
source (Figma node, recording time, screenshot).

Mark every function that returns markup ``@component`` (geometry functions stay unmarked), and
name the states it shows in ``map.json``: ``df kit map`` then lists it for the next episode.

Colours, fonts, sizes and words live in ``tokens.json``, once: ``T.size('col_w')``, ``T.text('save')``,
``T.var('accent')``. The CSS reads the same values as ``var(--{{PREFIX}}-col-w)``.
"""
import os

from demofoundry import tokens
from demofoundry.productmap import component  # noqa: F401  (decorate components with @component)

T = tokens.load(os.path.dirname(os.path.abspath(__file__)))
