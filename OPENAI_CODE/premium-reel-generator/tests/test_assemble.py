from __future__ import annotations

import numpy as np

from reel_generator.assemble import _alpha_blend


def test_alpha_blend_clips_overlay_at_frame_edge() -> None:
    base = np.zeros((3, 3, 3), dtype=np.uint8)
    overlay = np.zeros((3, 3, 4), dtype=np.uint8)
    overlay[..., :3] = (200, 100, 50)
    overlay[..., 3] = 255
    _alpha_blend(base, overlay, 2, 2)
    assert tuple(base[2, 2]) == (200, 100, 50)
    assert int(base[:2].sum()) == 0
