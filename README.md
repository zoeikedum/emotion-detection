# Mood Lens

A web app that predicts emotion from a photo of a face.

**Live demo:** [paste-your-live-link-here](https://emotion-detection-esd9uxstczlduqv43pmfp3.streamlit.app/)

## Features

- Upload, drag and drop, or take a photo with your camera
- Predicted emotion with a confidence score
- Emotion scale across seven emotions
- History of photos checked in the current session

## How it works

The app sends the photo to Google's Gemini model through its API, which reads the facial expression and returns a score for each emotion. Gemini is a pretrained model, so no training was done for this project.

## Built with

- Python
- Streamlit
- Google Gemini API

## Limitations

Scores are the model's estimates and may not reflect how a person really feels. Photos are sent to Google for analysis, so only upload pictures you have permission to use.

## Author

Zoe Ikedum
