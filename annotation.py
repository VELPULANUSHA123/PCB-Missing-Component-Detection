


from PIL import Image
from streamlit_drawable_canvas import st_canvas
import streamlit as st


def draw_component_boxes(image, key):
    """Show the PCB image and allow rectangle drawing."""

    height, width = image.shape[:2]

    scale = min(1.0, 900 / width, 650 / height)
    canvas_width = max(1, int(width * scale))
    canvas_height = max(1, int(height * scale))

    display_image = Image.fromarray(image).convert("RGB")
    display_image = display_image.resize(
        (canvas_width, canvas_height)
    )

    result = st_canvas(
        fill_color="rgba(0, 150, 255, 0.15)",
        stroke_width=3,
        stroke_color="#00A6FF",
        background_image=display_image,
        update_streamlit=True,
        height=canvas_height,
        width=canvas_width,
        drawing_mode="rect",
        key=key
    )

    return result, scale, canvas_width, canvas_height


def extract_rectangles(canvas_result, scale, original_width, original_height):
    """Read drawn rectangles and convert them to original image coordinates."""

    rectangles = []

    if canvas_result is None or canvas_result.json_data is None:
        return rectangles

    data = canvas_result.json_data
    objects = data.get("objects", [])

    # Diagnostic information: helps identify what the canvas returned.
    object_types = [
        str(obj.get("type", "unknown")).lower()
        for obj in objects
    ]

    st.caption(f"Canvas objects received: {len(objects)}")
    st.caption(f"Canvas object types: {object_types}")

    for obj in objects:
        object_type = str(obj.get("type", "")).lower()

        if object_type not in ("rect", "rectangle"):
            continue

        left = float(obj.get("left", 0))
        top = float(obj.get("top", 0))
        obj_width = float(obj.get("width", 0))
        obj_height = float(obj.get("height", 0))

        scale_x = float(obj.get("scaleX", 1))
        scale_y = float(obj.get("scaleY", 1))

        x = round(left / scale)
        y = round(top / scale)
        w = round((obj_width * scale_x) / scale)
        h = round((obj_height * scale_y) / scale)

        x = max(0, min(x, original_width - 1))
        y = max(0, min(y, original_height - 1))
        w = max(1, min(w, original_width - x))
        h = max(1, min(h, original_height - y))

        rectangles.append([x, y, w, h])

    return rectangles


