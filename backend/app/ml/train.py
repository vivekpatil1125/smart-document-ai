from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
from sklearn.preprocessing import LabelEncoder

from app.ml.pipeline_builder import build_pipeline
from app.ml.model_manager import save_model
from app.ml.dataset_loader import load_dataset


def main():

    print("Loading Custom Dataset...\n")

    texts, labels = load_dataset()

    print(f"Total Documents : {len(texts)}")

    print(f"Categories : {set(labels)}\n")

    encoder = LabelEncoder()

    y = encoder.fit_transform(labels)

    X_train, X_test, y_train, y_test = train_test_split(
        texts,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y,
    )

    pipeline = build_pipeline()

    print("Training Model...\n")

    pipeline.fit(X_train, y_train)

    predictions = pipeline.predict(X_test)

    print(f"Accuracy : {accuracy_score(y_test, predictions):.2%}\n")

    print(classification_report(y_test, predictions))

    save_model(
        pipeline,
        encoder.classes_,
    )


if __name__ == "__main__":
    main()