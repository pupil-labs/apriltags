import os
from pathlib import Path

import numpy as np
import pytest

from pupil_apriltags import Detector


@pytest.mark.skipif(
    not Path("/proc/self/statm").is_file(), reason="requires Linux procfs"
)
def test_rejected_quads_release_memory():
    # Each thin bar produces a contour with too few maxima to fit a quad.
    tile = np.full((64, 64), 255, dtype=np.uint8)
    tile[8:36, 12:16] = 0
    image = np.tile(tile, (10, 10))
    detector = Detector(nthreads=1, quad_decimate=2.0)

    def resident_bytes():
        pages = int(Path("/proc/self/statm").read_text().split()[1])
        return pages * os.sysconf("SC_PAGE_SIZE")

    # Warm up the allocator before measuring repeated scans of the same image.
    for _ in range(20):
        detector.detect(image)
    before = resident_bytes()
    for _ in range(200):
        detector.detect(image)
    growth = resident_bytes() - before

    # The unpatched library grows by about 11 MiB on Linux x86-64.
    assert growth < 4 * 1024**2, f"RSS grew by {growth} bytes over 200 detections"
