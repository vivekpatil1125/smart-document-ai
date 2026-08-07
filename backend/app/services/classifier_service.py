import re
from numbers import Integral, Real
from typing import Optional, Tuple

from app.ml.model_manager import load_model


class ClassifierService:
    KEYWORD_RULES = {
        "Resume": [
            "resume", "cv", "experience", "skills", "education", "employment",
            "candidate", "profession", "developer", "engineer", "software",
            "project", "work history", "job"
        ],
        "Invoice": [
            "invoice", "billing", "payment", "amount", "due", "charges",
            "receipt", "billed", "subtotal", "tax", "total"
        ],
        "Medical": [
            "patient", "symptoms", "diagnosis", "treatment", "medical",
            "clinic", "prescription", "doctor", "hospital", "care"
        ],
        "Legal": [
            "contract", "agreement", "clause", "legal", "court", "lawsuit",
            "terms", "signature", "liability", "jurisdiction"
        ],
        "Research": [
            "research", "study", "experiment", "analysis", "methodology",
            "findings", "hypothesis", "dataset", "conclusion", "publication"
        ],
    }

    def __init__(self):
        # load_model() returns:
        # (trained_model, class_labels)
        self.model, self.labels = load_model()

        print("\n========== MODEL LOADED ==========")
        print("Model Type :", type(self.model))
        print("Labels     :", self.labels)
        print("==================================\n")

    def _keyword_classify(self, text: str) -> Optional[Tuple[str, float]]:
        normalized = re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()
        if not normalized:
            return None

        # Prefer strong resume/medical/legal/research signals over generic invoice words.
        if any(term in normalized for term in ["assignment", "leetcode", "algorithm", "c#", "java", "python", "array", "linked list", "function", "class", "method", "code"]):
            if any(term in normalized for term in ["resume", "skills", "experience", "education", "employment", "candidate"]):
                return "Resume", 0.6
            return "Research", 0.55

        scores = {}
        for category, keywords in self.KEYWORD_RULES.items():
            score = 0
            for keyword in keywords:
                if keyword in normalized:
                    score += 1
            if score > 0:
                scores[category] = score

        if not scores:
            return None

        best_category, best_score = max(scores.items(), key=lambda item: item[1])
        if best_score < 2:
            return None

        # Avoid spurious invoice classification from generic financial wording in non-invoice documents.
        if best_category == "Invoice" and "invoice" not in normalized and "bill" not in normalized and "payment" not in normalized:
            return None

        confidence = min(0.99, 0.2 + (best_score / 10.0))
        return best_category, round(confidence, 4)

    def classify(self, text: str):

        if not text or not text.strip():
            raise ValueError("No text could be extracted from the uploaded PDF.")

        print("\n========== CLASSIFICATION ==========")
        print("Text Length :", len(text))

        keyword_result = self._keyword_classify(text)
        if keyword_result is not None:
            category, confidence = keyword_result
            print("Keyword-based classification :", category)
            print("Confidence :", confidence)
            print("====================================\n")
            return {
                "category": category,
                "confidence": confidence,
            }

        # Predict encoded class
        prediction = self.model.predict([text])[0]
        print("Prediction Index :", prediction)

        # Convert encoded class back to label when the model returns an index.
        if isinstance(prediction, Integral):
            category = str(self.labels[int(prediction)])
        elif isinstance(prediction, Real):
            category = str(self.labels[int(prediction)])
        else:
            category = str(prediction)

        print("Category :", category)

        confidence = None

        # Probability (if supported)
        if hasattr(self.model, "predict_proba"):
            probabilities = self.model.predict_proba([text])[0]
            confidence = float(max(probabilities))
            print("Confidence :", confidence)

        print("====================================\n")

        response = {
            "category": category
        }

        if confidence is not None:
            response["confidence"] = round(confidence, 4)

        return response


classifier_service = ClassifierService()