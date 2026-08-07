import joblib
from app.ml.config import PIPELINE_PATH, LABELS_PATH


def save_model(pipeline, labels):

    PIPELINE_PATH.parent.mkdir(parents=True, exist_ok=True)

    joblib.dump(pipeline, PIPELINE_PATH)
    joblib.dump(labels, LABELS_PATH)


def load_model():

    pipeline = joblib.load(PIPELINE_PATH)
    labels = joblib.load(LABELS_PATH)

    return pipeline, labels