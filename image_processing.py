

import cv2
import numpy as np
from PIL import Image


def load_image(uploaded_file):
    """Read an uploaded image and return an RGB NumPy array."""
    image = Image.open(uploaded_file).convert("RGB")
    return np.array(image)


def align_images(reference, test):
    """Align a test PCB image with the reference PCB image."""

    ref_height, ref_width = reference.shape[:2]
    test_height, test_width = test.shape[:2]

    ref_ratio = ref_width / ref_height
    test_ratio = test_width / test_height

    if abs(ref_ratio - test_ratio) > 0.03:
        raise ValueError(
            "The reference and test images have different "
            "aspect ratios. Use similar photographs."
        )

    if test.shape[:2] != reference.shape[:2]:
        test = cv2.resize(test, (ref_width, ref_height))

    ref_gray = cv2.cvtColor(reference, cv2.COLOR_RGB2GRAY)
    test_gray = cv2.cvtColor(test, cv2.COLOR_RGB2GRAY)

    ref_gray = cv2.GaussianBlur(ref_gray, (5, 5), 0)
    test_gray = cv2.GaussianBlur(test_gray, (5, 5), 0)

    warp_matrix = np.eye(2, 3, dtype=np.float32)

    criteria = (
        cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT,
        150,
        1e-6
    )

    try:
        correlation, warp_matrix = cv2.findTransformECC(
            ref_gray,
            test_gray,
            warp_matrix,
            cv2.MOTION_AFFINE,
            criteria
        )

        aligned = cv2.warpAffine(
            test,
            warp_matrix,
            (ref_width, ref_height),
            flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP,
            borderMode=cv2.BORDER_CONSTANT
        )

        if correlation < 0.30:
            raise ValueError(
                "Image alignment quality is too low. "
                "Try photographs taken from a similar position."
            )

        return aligned, float(correlation)

    except cv2.error as error:
        raise ValueError(
            "Could not align the PCB images. "
            "Try clearer photographs with similar camera angles."
        ) from error
