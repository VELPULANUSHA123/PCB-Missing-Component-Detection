PCB Inspector AI
Offline PCB Missing Component Detection System

Project Overview
PCB Inspector AI is an offline computer vision application designed to identify missing electronic components on printed circuit boards.

The application allows users to upload a reference PCB image, annotate and name individual components, and compare subsequent PCB images against the saved reference.

 Features
Reference PCB image upload
Interactive component annotation
Component name and coordinate storage
Image preprocessing and alignment
Structural similarity-based comparison
Missing component inspection
Visual highlighting of suspicious locations
Batch inspection of up to three images
Inspection results and CSV export
Fully offline execution

 Technology Stack
  Python
  OpenCV
  NumPy
  Streamlit
  Pillow
  scikit-image
  Pandas

Installation
bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd PCB-Inspector-AI

python -m venv venv
venv\Scripts\activate

pip install -r requirements.txt
Run the Application

bash
streamlit run src/app.py


Open http://localhost:8501 in your browser.

 Architecture
The application consists of an interactive frontend, image preprocessing module, component annotation module, image comparison engine and reporting module.

Offline Capability
All image processing and detection operations execute locally. No external APIs, cloud inference or online services are required at runtime.

Limitations
Detection performance depends on image quality, lighting consistency, alignment and the quality of the manually annotated component regions. The system should be validated on representative boards before industrial deployment.
