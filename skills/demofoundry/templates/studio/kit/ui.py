"""Kit markup for {{PRODUCT}}: component functions and anchors.

Units: 1x logical px. Components describe how things look; position comes from
the caller. Child ids are ``<instance id>-<part>``. Every constant cites its
source (Figma node, recording time, screenshot).

Colours, fonts, sizes and words live in ``tokens.json``, once: ``T.size('col_w')``, ``T.text('save')``,
``T.var('accent')``. The CSS reads the same values as ``var(--{{PREFIX}}-col-w)``.
"""
import os

from demofoundry import tokens

T = tokens.load(os.path.dirname(os.path.abspath(__file__)))
