from app.services.classifier_service import ClassifierService


def test_classifier_service_decodes_numeric_predictions_to_labels(monkeypatch):
    class DummyModel:
        def predict(self, texts):
            return [4]

        def predict_proba(self, texts):
            return [[0.1, 0.1, 0.1, 0.1, 0.6]]

    service = ClassifierService.__new__(ClassifierService)
    service.model = DummyModel()
    service.labels = ["Invoice", "Legal", "Medical", "Research", "Resume"]

    result = service.classify("resume text")

    assert result["category"] == "Resume"
    assert result["confidence"] == 0.6
