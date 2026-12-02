

 Decision 1: Selecting the Assignment

AI suggested: Both face recognition and PCB inspection were possible approaches.

I decided: Select Task B – PCB Missing Component Detection.

Why: The PCB inspection problem offers a controlled computer vision workflow, explainable image processing and a practical industrial application.

Evidence: Initial project-planning conversation.

 Decision 2: Technology Selection

AI suggested: Consider deep learning object detection, OpenCV and image comparison techniques.

I decided: Start with OpenCV-based image processing and similarity comparison.

Why: The application must work offline and should support new reference boards without requiring model retraining.

Evidence: Algorithm research and implementation tests.

Decision 3: User Interface

AI suggested: A command-line application or web interface.

I decided: Use Streamlit.

Why: Factory inspection users should be able to upload images, annotate components and view results through a simple graphical interface.

Evidence: UI prototype.

Decision 4: Component Annotation

AI suggested: Automatic component detection or manually selected regions.

I decided: Allow users to manually select and name components on the reference board.

Why: This follows the assignment requirements and avoids depending on a fixed trained model or component dataset.

Evidence: Annotation implementation.

Decision 5: Image Alignment

AI suggested: Compare images directly or align them before comparison.

I decided: Align test images with the reference image.

Why:Small shifts can create false differences and incorrect inspection results.

Evidence: Alignment experiments.

Decision 6: Image Comparison

AI suggested:Pixel difference, template matching and structural similarity.

I decided: Use SSIM as one comparison signal, alongside image-difference analysis.

Why: Structural comparison can be more informative than raw pixel differences, although it requires calibration.

Evidence:Comparison experiments.

Decision 7: Uncertain Results

AI suggested: Use a binary present/missing decision.

I decided: Include an uncertain/review state.

Why: A production inspection system should avoid confidently reporting missing components when image quality or alignment is poor.

Evidence:Validation tests.

Decision 8: Offline Processing

AI suggested:Cloud-based image processing could simplify deployment.

I decided:Perform all image processing locally.

Why:The assignment explicitly requires complete offline functionality.

Evidence: Application tested without an internet connection.





