from pathlib import Path

# Project Root
BASE_DIR = Path(__file__).resolve().parents[3]

# Model Directory
MODEL_DIR = BASE_DIR / "backend" / "trained_models"

# Saved Files
PIPELINE_PATH = MODEL_DIR / "pipeline.pkl"
LABELS_PATH = MODEL_DIR / "labels.pkl"