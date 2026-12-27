"""Optional ruled-table check for the isolated OCR worker."""


def inspect_grid(gray):
    """Count intersections of long rules in one grayscale uint8 region."""
    import cv2
    import numpy as np

    if gray.ndim != 2 or gray.dtype != np.uint8 or not gray.size:
        raise ValueError("Expected an 8-bit grayscale image")
    h, w = gray.shape
    if min(h, w) < 64:
        return {"crossings": 0, "rows": 0, "columns": 0}
    ink = cv2.adaptiveThreshold(
        gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 21, 10
    )

    def rules(mask):
        kernel = np.ones((1, mask.shape[1] // 10), np.uint8)
        return cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)

    cross = rules(ink) & rules(ink.T).T
    _, _, _, centers = cv2.connectedComponentsWithStats(cross)
    centers = centers[1:]  # Exclude background.

    def axes(values, extent):
        if not len(values):
            return 0
        return 1 + int(np.count_nonzero(np.diff(np.sort(values)) > 0.006 * extent))

    return {
        "crossings": len(centers),
        "rows": axes(centers[:, 1], h),
        "columns": axes(centers[:, 0], w),
    }
