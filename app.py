


import os
import sys
import json
import io

import cv2
import numpy as np
import pandas as pd
import streamlit as st

from PIL import Image

# Make sure Python can find the other files inside src
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from image_processing import load_image, align_images
from annotation import draw_component_boxes, extract_rectangles
from detection import check_component


# ==========================================================
# 1. CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="PCB Inspector AI",
    page_icon="🔬",
    layout="wide"
)

BASE_DIR = os.path.dirname(CURRENT_DIR)

REFERENCE_DIR = os.path.join(
    BASE_DIR, "data", "reference"
)

OUTPUT_DIR = os.path.join(
    BASE_DIR, "outputs"
)

REFERENCE_PATH = os.path.join(
    REFERENCE_DIR, "reference_pcb.png"
)

COMPONENTS_PATH = os.path.join(
    REFERENCE_DIR, "components.json"
)

os.makedirs(REFERENCE_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)


# ==========================================================
# 2. HELPER FUNCTIONS
# ==========================================================

def load_saved_reference():
    """Load the saved reference PCB image."""

    if not os.path.exists(REFERENCE_PATH):
        return None

    image = cv2.imread(REFERENCE_PATH)

    return image


def load_saved_components():
    """Load previously saved component information."""

    if not os.path.exists(COMPONENTS_PATH):
        return []

    try:
        with open(COMPONENTS_PATH, "r") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        return []


def save_reference(image, components):
    """Save reference PCB and component information."""

    success = cv2.imwrite(REFERENCE_PATH, image)

    if not success:
        raise ValueError("Could not save the reference PCB image.")

    with open(COMPONENTS_PATH, "w") as file:
        json.dump(components, file, indent=4)


def convert_to_rgb(image):
    """Convert OpenCV BGR image to RGB for Streamlit."""

    return cv2.cvtColor(image, cv2.COLOR_BGR2RGB)


def draw_inspection_results(image, results):
    """Draw colored rectangles around inspected components."""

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
            (x, max(25, y - 10)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            color,
            2
        )

    return output


def create_csv_report(results):
    """Create a downloadable CSV report."""

    dataframe = pd.DataFrame(results)

    return dataframe.to_csv(index=False).encode("utf-8")


# ==========================================================
# 3. HEADER
# ==========================================================

st.title("🔬 PCB Inspector AI")

st.subheader("PCB Missing Component Detection")

st.write(
    "Upload a complete reference PCB, mark its components, "
    "and inspect test PCB images."
)

st.info(
    "All image processing is performed locally on your computer."
)

st.divider()


# ==========================================================
# 4. SIDEBAR NAVIGATION
# ==========================================================

page = st.sidebar.radio(
    "Navigation",
    [
        "Home",
        "Reference Setup",
        "PCB Inspection",
        "Inspection Reports"
    ]
)

st.sidebar.divider()

st.sidebar.success("Offline Computer Vision Project")


# ==========================================================
# 5. HOME PAGE
# ==========================================================

if page == "Home":

    st.header("Welcome to PCB Inspector AI")

    st.write(
        """
        PCB Inspector AI is an offline computer vision application
        that compares PCB images and checks marked component regions.
        """
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Image Processing", "OpenCV")
    col2.metric("Comparison", "SSIM")
    col3.metric("Interface", "Streamlit")

    st.subheader("How to use the application")

    st.markdown(
        """
        1. Upload a complete reference PCB image.
        2. Draw rectangles around the components.
        3. Enter names for the components.
        4. Save the reference image.
        5. Upload up to three test PCB images.
        6. Start inspection.
        7. Download the inspection report.
        """
    )

    st.warning(
        "First complete the Reference Setup."
    )


# ==========================================================
# 6. REFERENCE SETUP
# ==========================================================

elif page == "Reference Setup":

    st.header("Reference PCB Setup")

    uploaded_reference = st.file_uploader(
        "Upload your complete reference PCB image",
        type=["jpg", "jpeg", "png"],
        key="reference_upload"
    )

    if uploaded_reference is None:

        st.info("Please upload a reference PCB image.")

    else:

        try:

            reference = load_image(uploaded_reference)

            if reference is None:
                st.error("Unable to read the uploaded image.")

            else:

                height, width = reference.shape[:2]

                st.success("Reference PCB image loaded.")

                st.write(
                    f"Image dimensions: {width} × {height}"
                )

                st.subheader("Mark PCB components")

                st.write(
                    "Draw a rectangle around each component "
                    "you want the application to inspect."
                )

                # Draw rectangles
                canvas_key = (
                    f"pcb_canvas_{uploaded_reference.name}_"
                    f"{uploaded_reference.size}"
                )

                canvas_result, scale, canvas_width, canvas_height = (
                    draw_component_boxes(
                        reference,
                        key=canvas_key
                    )
                )

                # Extract rectangle coordinates
                boxes = extract_rectangles(
                    canvas_result,
                    scale,
                    width,
                    height
                )

                # Show rectangle count
                st.write(
                    f"Canvas objects received: "
                    f"{len(canvas_result.json_data.get('objects', [])) if canvas_result.json_data else 0}"
                )

                st.write(
                    f"Detected rectangles: {len(boxes)}"
                )

                # ------------------------------------------
                # COMPONENT NAME FIELDS
                # ------------------------------------------

                if boxes:

                    st.success(
                        f"{len(boxes)} rectangles detected."
                    )

                    st.subheader("Enter component names")

                    component_names = []

                    for index, box in enumerate(boxes):

                        name = st.text_input(
                            f"Name for rectangle {index + 1}",
                            value=f"Component {index + 1}",
                            key=(
                                f"component_name_{uploaded_reference.name}_"
                                f"{uploaded_reference.size}_{index}"
                            )
                        )

                        component_names.append(name.strip())

                        x, y, w, h = box

                        st.caption(
                            f"Coordinates: x={x}, y={y}, "
                            f"width={w}, height={h}"
                        )

                    st.divider()

                    # --------------------------------------
                    # SAVE REFERENCE
                    # --------------------------------------

                    if st.button(
                        "Save Reference and Components",
                        type="primary"
                    ):

                        if any(name == "" for name in component_names):

                            st.error(
                                "Please enter a name for every component."
                            )

                        else:

                            components = []

                            for index, box in enumerate(boxes):

                                components.append({
                                    "name": component_names[index],
                                    "box": box
                                })

                            save_reference(
                                reference,
                                components
                            )

                            st.success(
                                "Reference PCB and component names "
                                "saved successfully!"
                            )

                            st.write(
                                f"Total saved components: {len(components)}"
                            )

                            st.info(
                                "Now select PCB Inspection from the sidebar."
                            )

                else:

                    st.warning(
                        "No rectangles detected. "
                        "Draw a rectangle around a component first."
                    )

        except Exception as error:

            st.error(
                f"Reference setup error: {error}"
            )


# ==========================================================
# 7. PCB INSPECTION
# ==========================================================

elif page == "PCB Inspection":

    st.header("PCB Component Inspection")

    reference = load_saved_reference()

    components = load_saved_components()

    if reference is None or len(components) == 0:

        st.warning(
            "Reference PCB not found. "
            "Please complete Reference Setup first."
        )

    else:

        st.success(
            f"Reference PCB loaded with {len(components)} components."
        )

        st.subheader("Saved components")

        component_table = pd.DataFrame([
            {
                "Component Name": item["name"],
                "Coordinates": str(item["box"])
            }
            for item in components
        ])

        st.dataframe(
            component_table,
            use_container_width=True
        )

        # Similarity threshold
        threshold = st.slider(
            "Similarity threshold",
            min_value=0.30,
            max_value=0.95,
            value=0.65,
            step=0.05
        )

        st.caption(
            "This is an initial threshold. Test and calibrate it "
            "using real complete and missing-component images."
        )

        # Upload test images
        test_files = st.file_uploader(
            "Upload up to 3 test PCB images",
            type=["jpg", "jpeg", "png"],
            accept_multiple_files=True,
            key="test_upload"
        )

        if test_files:

            if len(test_files) > 3:

                st.error(
                    "You can upload a maximum of three images."
                )

            else:

                st.success(
                    f"{len(test_files)} test image(s) uploaded."
                )

                if st.button(
                    "Start PCB Inspection",
                    type="primary"
                ):

                    all_results = []

                    for image_number, test_file in enumerate(test_files):

                        st.divider()

                        st.subheader(
                            f"Test Image {image_number + 1}: "
                            f"{test_file.name}"
                        )

                        try:

                            test_image = load_image(test_file)

                            if test_image is None:

                                st.error(
                                    "Unable to read this test image."
                                )

                                continue

                            # ----------------------------------
                            # ALIGN TEST IMAGE
                            # ----------------------------------

                            aligned_image, alignment_score = align_images(
                                reference,
                                test_image
                            )

                            st.write(
                                f"Alignment correlation: "
                                f"{alignment_score:.3f}"
                            )

                            # ----------------------------------
                            # CONVERT TO GRAYSCALE
                            # ----------------------------------

                            reference_gray = cv2.cvtColor(
                                reference,
                                cv2.COLOR_BGR2GRAY
                            )

                            test_gray = cv2.cvtColor(
                                aligned_image,
                                cv2.COLOR_BGR2GRAY
                            )

                            # ----------------------------------
                            # CHECK EACH COMPONENT
                            # ----------------------------------

                            component_results = []

                            for component in components:

                                result = check_component(
                                    reference_gray,
                                    test_gray,
                                    component,
                                    threshold
                                )

                                similarity = float(
                                    result.get(
                                        "score",
                                        result.get("similarity", 0.0)
                                    )
                                )

                                status = result.get(
                                    "status",
                                    "REVIEW"
                                )

                                if status not in [
                                    "PRESENT",
                                    "MISSING",
                                    "REVIEW"
                                ]:

                                    status = "REVIEW"

                                component_result = {
                                    "name": component["name"],
                                    "status": status,
                                    "similarity": round(similarity, 3),
                                    "box": component["box"]
                                }

                                component_results.append(
                                    component_result
                                )

                                all_results.append({
                                    "Image": test_file.name,
                                    "Component": component["name"],
                                    "Status": status,
                                    "Similarity": round(similarity, 3)
                                })

                            # ----------------------------------
                            # DISPLAY RESULT IMAGE
                            # ----------------------------------

                            result_image = draw_inspection_results(
                                aligned_image,
                                component_results
                            )

                            st.image(
                                convert_to_rgb(result_image),
                                caption="PCB Inspection Result",
                                use_container_width=True
                            )

                            # ----------------------------------
                            # DISPLAY COUNTS
                            # ----------------------------------

                            present_count = sum(
                                item["status"] == "PRESENT"
                                for item in component_results
                            )

                            missing_count = sum(
                                item["status"] == "MISSING"
                                for item in component_results
                            )

                            review_count = sum(
                                item["status"] == "REVIEW"
                                for item in component_results
                            )

                            col1, col2, col3 = st.columns(3)

                            col1.metric(
                                "Present",
                                present_count
                            )

                            col2.metric(
                                "Missing",
                                missing_count
                            )

                            col3.metric(
                                "Needs Review",
                                review_count
                            )

                            # ----------------------------------
                            # COMPONENT TABLE
                            # ----------------------------------

                            st.subheader(
                                "Component Inspection Details"
                            )

                            result_table = pd.DataFrame([
                                {
                                    "Component": item["name"],
                                    "Status": item["status"],
                                    "Similarity": item["similarity"]
                                }
                                for item in component_results
                            ])

                            st.dataframe(
                                result_table,
                                use_container_width=True
                            )

                            # ----------------------------------
                            # SAVE OUTPUT IMAGE
                            # ----------------------------------

                            output_path = os.path.join(
                                OUTPUT_DIR,
                                f"inspection_{image_number + 1}.png"
                            )

                            cv2.imwrite(
                                output_path,
                                result_image
                            )

                            if missing_count > 0:

                                st.error(
                                    "Possible missing components detected. "
                                    "Please verify the result."
                                )

                            elif review_count > 0:

                                st.warning(
                                    "Some components need manual review."
                                )

                            else:

                                st.success(
                                    "All marked component regions appear "
                                    "similar to the reference."
                                )

                        except Exception as error:

                            st.error(
                                f"Inspection error for {test_file.name}: "
                                f"{error}"
                            )

                    st.session_state["inspection_results"] = all_results

                    if all_results:

                        st.success(
                            "PCB inspection completed."
                        )


# ==========================================================
# 8. INSPECTION REPORTS
# ==========================================================

elif page == "Inspection Reports":

    st.header("Inspection Reports")

    if "inspection_results" not in st.session_state:

        st.info(
            "No inspection results available. "
            "Run an inspection first."
        )

    else:

        results = st.session_state["inspection_results"]

        if len(results) == 0:

            st.info("No results available.")

        else:

            report_df = pd.DataFrame(results)

            st.dataframe(
                report_df,
                use_container_width=True
            )

            csv_data = create_csv_report(results)

            st.download_button(
                label="Download CSV Report",
                data=csv_data,
                file_name="pcb_inspection_report.csv",
                mime="text/csv"
            )


# ==========================================================
# 9. FOOTER
# ==========================================================

st.divider()

st.caption(
    "PCB Inspector AI | Offline Computer Vision Project"
)

