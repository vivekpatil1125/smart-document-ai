from app.ml.embedding_classifier import TransformerDocumentClassifier


def build_pipeline():
    """Build the embedding-based document classifier."""
    return TransformerDocumentClassifier()