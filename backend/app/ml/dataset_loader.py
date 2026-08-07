from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[3]
DATASET_DIR = BASE_DIR / "dataset"


def load_dataset():
    """
    Loads all text files from the dataset folder.

    Returns:
        texts  -> List[str]
        labels -> List[str]
    """

    texts = []
    labels = []

    for category in DATASET_DIR.iterdir():

        if not category.is_dir():
            continue

        for file in category.glob("*.txt"):

            text = file.read_text(encoding="utf-8")

            texts.append(text)

            labels.append(category.name)

    return texts, labels