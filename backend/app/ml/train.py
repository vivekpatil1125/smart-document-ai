from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder

from app.ml.dataset_loader import load_dataset
from app.ml.embedding_classifier import TransformerDocumentClassifier
from app.ml.model_manager import save_model


def main():
    print("Loading local document dataset...\n")

    texts, labels = load_dataset()

    print(f"Total Documents : {len(texts)}")
    print(f"Class Distribution :")
    for label in sorted(set(labels)):
        print(f"  - {label}: {labels.count(label)}")
    print()

    encoder = LabelEncoder()
    y = encoder.fit_transform(labels)

    X_train, X_test, y_train, y_test = train_test_split(
        texts,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y,
    )

    print(f"Train/Test Split : {len(X_train)} train, {len(X_test)} test\n")

    classifier = TransformerDocumentClassifier(
        model_name="BAAI/bge-small-en-v1.5",
        batch_size=16,
    )

    print("Training classifier...\n")
    classifier.fit(X_train, y_train)

    predictions = classifier.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)
    print(f"Accuracy : {accuracy:.2%}\n")
    print("Classification Report:\n")
    print(classification_report(y_test, predictions, target_names=encoder.classes_))
    print("Confusion Matrix:\n")
    print(confusion_matrix(y_test, predictions))

    save_model(classifier, encoder.classes_)
    print("\nModel saved successfully.")


if __name__ == "__main__":
    main()