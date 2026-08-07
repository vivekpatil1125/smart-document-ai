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


def test_classifier_service_does_not_misclassify_programming_assignment_as_invoice():
    service = ClassifierService.__new__(ClassifierService)
    service.model = None
    service.labels = ["Invoice", "Legal", "Medical", "Research", "Resume"]

    assignment_text = (
        "Assignment 1: Implement a C# payment processing module using ReadOnlySpan<char> "
        "and a financial data processor for a modern application."
    )

    result = service.classify(assignment_text)

    assert result["category"] == "Research"
