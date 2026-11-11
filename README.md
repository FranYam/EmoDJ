# EmoDJ

EmoDJ is an emotion-based music recommendation project that analyzes a user’s text input, identifies the current emotional state, and recommends songs that match or improve that mood. The system combines a deep learning emotion classifier, a rule-based recommendation engine, a Python API, and a Flutter client interface to provide a complete music recommendation experience.

## Project overview

The project is designed to:

- detect emotions from free-text input using a BiLSTM neural network
- map the detected emotion to music categories and recommended moods
- suggest songs from a curated catalog based on the selected mode
- expose recommendations through a REST API for frontend integration
- provide a cross-platform user interface built with Flutter

## Requirements

To run the project locally, you need:

- Python 3.10 or newer
- pip and virtual environment support
- Flutter SDK 3.3.0 or newer (with compatibility below 4.0.0)
- Internet access for YouTube links and package installation

## Main functionalities

- Text-based emotion analysis
- Mood-based recommendations with two modes:
  - stay in the current mood
  - change to a different mood
- Music filtering by category:
  - classic
  - rap
- Song recommendation with configurable result limits
- REST API endpoints for recommendations and health checks
- Frontend client for interacting with the recommendation engine
- Support for probability output from the classifier

## Architecture

The repository is divided into four main parts:

- recommendation_system: Python logic for song catalog loading, emotion mapping, and recommendation generation
- backend_api: FastAPI backend exposing recommendation endpoints
- flutter_app: Flutter frontend user interface
- emotion_model_output: trained model artifacts and metadata used by the classifier

## Tools and technologies used

### Backend and ML

- Python
- FastAPI
- PyTorch
- pandas
- NumPy
- JSON model artifacts
- BiLSTM emotion classification model

### Frontend

- Dart
- Flutter
- Material Design UI
- HTTP client for API requests
- URL launcher for YouTube links

### Data and testing

- CSV-based music catalog
- pytest for automated testing
- FastAPI TestClient for API validation
- Jupyter Notebook for model training and exploration

## Languages

- Python
- Dart
- JSON
- YAML

## Repository structure

```text
EmoDJ/
├── README.md
├── emotion_model_training.ipynb
├── emotion_model_output/
│   ├── emotion_mapping.json
│   ├── preprocessing_parameters.json
│   ├── vocab.json
│   └── emotion_bilstm_model.pt
├── backend_api/
│   ├── __init__.py
│   ├── emotion_classifier.py
│   ├── main.py
│   └── tests/
├── flutter_app/
│   ├── pubspec.yaml
│   ├── analysis_options.yaml
│   └── ...
├── recommendation_system/
│   ├── requirements.txt
│   ├── src/
│   └── tests/
└── pytest.ini
```

## How it works

1. A user enters text such as a mood description or emotional statement.
2. The trained BiLSTM classifier predicts the dominant emotion.
3. The recommendation engine validates the emotion, mode, and category.
4. Relevant songs are selected from the catalog matching the chosen mood and category.
5. The backend returns a structured response with titles, artists, and YouTube links.
6. The Flutter app presents the recommendations to the user.

## Example API flow

The backend exposes endpoints such as:

- GET /health
- POST /recommend
- POST /analyze-and-recommend

These endpoints return JSON containing the detected emotion, selected recommendation mode, category, and song suggestions.

## Setup

### Python backend

From the repository root:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r recommendation_system/requirements.txt
pip install fastapi uvicorn pytest
python -m uvicorn backend_api.main:app --reload --host 127.0.0.1 --port 8000
```

### Flutter app

```bash
cd flutter_app
flutter pub get
flutter run
```

## Notes

This project is a full-stack emotion-driven music recommendation system combining machine learning, rule-based recommendation logic, a REST API, and a mobile/web-friendly frontend. It is intended as a practical example of integrating AI-based emotion detection with personalized music selection.
