from __future__ import annotations

from typing import Iterable, Optional

import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.linear_model import LogisticRegression


class TransformerDocumentClassifier:
    """
    Embedding-based document classifier using:
    SentenceTransformer + Logistic Regression
    """

    def __init__(
        self,
        model_name: str = "BAAI/bge-small-en-v1.5",
        batch_size: int = 16,
        random_state: int = 42,
    ):
        self.model_name = model_name
        self.batch_size = batch_size
        self.random_state = random_state

        self.embedding_model: Optional[SentenceTransformer] = None

        self.classifier = LogisticRegression(
            C=2.0,
            max_iter=10000,
            random_state=random_state,
            class_weight="balanced",
            solver="lbfgs",
        )

        self.classes_ = None

    def _get_embedding_model(self):
        if self.embedding_model is None:
            self.embedding_model = SentenceTransformer(
                self.model_name,
                device="cpu",
            )
        return self.embedding_model

    def _embed(self, texts: Iterable[str]) -> np.ndarray:
        model = self._get_embedding_model()

        embeddings = model.encode(
            list(texts),
            batch_size=self.batch_size,
            convert_to_numpy=True,
            normalize_embeddings=True,
        )

        return np.asarray(embeddings, dtype=np.float32)

    def fit(self, texts: Iterable[str], labels):
        embeddings = self._embed(texts)

        self.classifier.fit(embeddings, labels)

        self.classes_ = self.classifier.classes_

        return self

    def predict(self, texts):
        embeddings = self._embed(texts)
        return self.classifier.predict(embeddings)

    def predict_proba(self, texts):
        embeddings = self._embed(texts)
        return self.classifier.predict_proba(embeddings)

    def __getstate__(self):
        state = self.__dict__.copy()

        # Don't pickle the transformer model
        state["embedding_model"] = None

        return state

    def __setstate__(self, state):
        self.__dict__.update(state)
        self.embedding_model = None