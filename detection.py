



import cv2
import numpy as np

from skimage.metrics import structural_similarity


def prepare_roi(image, box):
    """
    Extract and preprocess a component region.

    box format: [x, y, width, height]
    """

    x, y, w, h = [int(value) for value in box]

    height, width = image.shape[:2]

    # Check whether coordinates are valid
    if x < 0 or y < 0 or w <= 0 or h <= 0:
        raise ValueError("Invalid component rectangle.")

    if x + w > width or y + h > height:
        raise ValueError("Component rectangle is outside the image.")

    roi = image[y:y + h, x:x + w]

    if roi.size == 0:
        raise ValueError("Empty component region.")

    # Convert to grayscale if necessary
    if len(roi.shape) == 3:
        roi = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)

    return roi


def calculate_similarity(reference_roi, test_roi):
    """
    Calculate structural similarity between two component regions.
    """

    # Both regions must have identical dimensions
    if reference_roi.shape != test_roi.shape:
        test_roi = cv2.resize(
            test_roi,
            (reference_roi.shape[1], reference_roi.shape[0])
        )

    # Normalize brightness and contrast
    reference_normalized = cv2.equalizeHist(reference_roi)
    test_normalized = cv2.equalizeHist(test_roi)

    # Select a valid odd SSIM window size
    min_dimension = min(reference_roi.shape)

    if min_dimension < 3:
        raise ValueError(
            "Component rectangle is too small for reliable comparison."
        )

    window_size = min(7, min_dimension)

    if window_size % 2 == 0:
        window_size -= 1

    # Calculate structural similarity
    score = structural_similarity(
        reference_normalized,
        test_normalized,
        data_range=255,
        win_size=window_size
    )

    return float(score)


def check_component(
    reference_gray,
    test_gray,
    component,
    threshold=0.65
):
    """
    Compare one marked component between reference and test PCB.

    Returns:
        name
        status
        score
        similarity
        box
        reason
    """

    name = component.get("name", "Unknown component")
    box = component.get("box")

    if box is None:
        return {
            "name": name,
            "status": "REVIEW",
            "score": 0.0,
            "similarity": 0.0,
            "box": [0, 0, 0, 0],
            "reason": "Component coordinates are missing."
        }

    try:

        # Extract corresponding component regions
        reference_roi = prepare_roi(reference_gray, box)
        test_roi = prepare_roi(test_gray, box)

        # Calculate similarity
        score = calculate_similarity(
            reference_roi,
            test_roi
        )

        score = max(-1.0, min(1.0, score))

        # Classify the result conservatively
        if score >= threshold:

            status = "PRESENT"

            reason = (
                "Test region is sufficiently similar "
                "to the reference region."
            )

        else:

            status = "REVIEW"

            reason = (
                "Region differs from the reference. "
                "Manual verification is required."
            )

        return {
            "name": name,
            "status": status,
            "score": round(score, 3),
            "similarity": round(score, 3),
            "box": box,
            "reason": reason
        }

    except (ValueError, cv2.error) as error:

        return {
            "name": name,
            "status": "REVIEW",
            "score": 0.0,
            "similarity": 0.0,
            "box": box,
            "reason": str(error)
        }


def check_all_components(
    reference_gray,
    test_gray,
    components,
    threshold=0.65
):
    """
    Inspect every component saved during reference setup.
    """

    results = []

    for component in components:

        result = check_component(
            reference_gray,
            test_gray,
            component,
            threshold
        )

        results.append(result)

    return results


def draw_results(image, results):
    """
    Draw inspection rectangles on the test PCB image.
    """

    output = image.copy()

    for result in results:

        x, y, w, h = result["box"]

        status = result["status"]
        name = result["name"]

        if status == "PRESENT":
            color = (0, 200, 0)

        elif status == "MISSING":
            color = (0, 0, 255)

        else:
            color = (0, 165, 255)

        cv2.rectangle(
            output,
            (x, y),
            (x + w, y + h),
            color,
            3
        )

        label = f"{name}: {status}"

        cv2.putText(
            output,
            label,
            (x, max(20, y - 10)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            color,
            2
        )

    return output


