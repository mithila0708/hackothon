import cv2
import numpy as np
import os

def preprocess_image(image_path, output_dir):
    """
    Applies computer vision techniques using OpenCV:
    - Grayscale conversion
    - Denoising (Bilateral filter)
    - Thresholding (Adaptive thresholding / Otsu's binarization)
    Returns: filepath of the processed image.
    """
    # Read the image
    img = cv2.imread(image_path)
    if img is None:
        raise ValueError("Could not read image from path: " + image_path)
        
    # 1. Convert to grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # 2. Denoising to smooth out pixelation
    denoised = cv2.bilateralFilter(gray, 9, 75, 75)
    
    # 3. Apply thresholding (Otsu's binarization) to create a clean black & white image
    _, thresholded = cv2.threshold(denoised, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    
    # Generate processed filename
    base_name = os.path.basename(image_path)
    processed_name = "cv_" + base_name
    processed_path = os.path.join(output_dir, processed_name)
    
    # Save the processed image
    cv2.imwrite(processed_path, thresholded)
    
    return processed_path
