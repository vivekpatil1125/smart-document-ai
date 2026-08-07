from app.ml.model_manager import load_model

pipeline, labels = load_model()

while True:

    text = input("\nEnter Text (exit to quit): ")

    if text.lower() == "exit":
        break

    prediction = pipeline.predict([text])[0]

    print(f"\nPredicted Category: {labels[prediction]}")