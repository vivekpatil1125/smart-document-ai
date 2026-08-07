from app.ml.model_manager import load_model


def main():
    pipeline, labels = load_model()

    while True:
        text = input("\nEnter Text (exit to quit): ")

        if text.lower() == "exit":
            break

        prediction = pipeline.predict([text])[0]
        label = labels[prediction]
        print(f"\nPredicted Category: {label}")


if __name__ == "__main__":
    main()