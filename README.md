# Urine Color-Based Health Monitoring App

A lightweight desktop application that analyzes urine color from images to provide simple health condition indications.  
The system performs image processing using HSV color space and stores analysis results with timestamps for monitoring changes over time.

---

## Overview

Urine color can reflect hydration status, diet, or possible health conditions.  
This project aims to build a simple self-check tool that allows users to quickly analyze urine color using only an image.

Unlike traditional urinalysis methods that require medical devices or test strips, this application works entirely through image analysis without additional hardware or internet connection.

The program runs locally on a desktop environment and provides instant results based on color classification.

---

## Key Features

- Upload urine image
- Convert image to HSV color space
- Extract center 100×100 pixel region
- Calculate average HSV values
- Classify urine condition based on Hue value
- Save results with timestamp
- View previous analysis records
- Delete stored records

---

## System Architecture

The system operates in the following pipeline:

1. Image upload  
2. Extract center 100×100 pixel region  
3. Convert cropped image to HSV color space  
4. Compute average H, S, V values  
5. Classify urine condition based on Hue value  
6. Save analysis result with timestamp  
7. Allow user to view or delete stored records  

---

## Technologies Used

Python  
OpenCV – Image processing and HSV color extraction  
Kivy – Cross-platform GUI framework  
JSON – Local data storage  
datetime – Timestamp logging  

---

## Image Processing Method

1. The user uploads a urine image.
2. The program crops a 100×100 pixel region from the center of the image.
3. The cropped image is converted from RGB to HSV color space.
4. Average H, S, V values are calculated.
5. The average Hue value is used to classify the urine condition.

HSV color space is used instead of RGB because it separates color information from brightness, making it more stable under different lighting conditions.

---

## Example Conditions Detected

The system uses predefined hue ranges to classify urine color conditions such as:

- Normal hydration
- Dehydration
- Possible hematuria
- Liver-related color changes
- Infection indicators

These classifications are intended only as general health indicators and not medical diagnoses.

---

## Results

The application provides the following functions:

- Image selection and analysis
- Display of predicted urine condition
- Storage of results with timestamps
- Record viewing by date
- Deletion of specific records

Users can track changes in urine color history through saved records.

---

## Limitations

- Results depend on lighting conditions and camera quality
- Background color or container color may affect analysis
- Limited number of urine conditions supported
- No clinical medical validation
- Currently supports desktop environment only

---

## Future Work

- Develop mobile version using KivyMD
- Apply machine learning models for improved classification
- Expand supported urine conditions
- Add graphical tracking of health records
- Use real medical datasets for calibration

---

## Conclusion

This project demonstrates that simple image processing techniques can be used to build a lightweight health monitoring tool.

Although the system has limitations, it shows potential for developing accessible self-check health applications that require no additional hardware or medical infrastructure.

---

## Authors

Pusan National University  
Team Project

Jang Yongjun  
Jeon Hyunchan  
Lee Dongyeol
