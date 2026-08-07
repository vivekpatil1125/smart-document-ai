import os
from pathlib import Path
from datasets import load_dataset

def populate_folders():
    base_dir = Path("dataset")
    categories = ["Invoice", "Legal", "Medical", "Research", "Resume"]
    for cat in categories:
        (base_dir / cat).mkdir(parents=True, exist_ok=True)

    print("Preparing dataset folders for real-world text samples...")
    
    # Example: Pulling a subset of open-access abstracts for Research
    try:
        arxiv = load_dataset("fancyzhx/arxiv_abstracts", split="train[:200]")
        for i, item in enumerate(arxiv):
            path = base_dir / "Research" / f"arxiv_{i}.txt"
            with open(path, "w", encoding="utf-8") as f:
                f.write(item.get("abstract", ""))
    except Exception as e:
        print(f"Notice regarding arXiv dataset download: {e}")

    print("Folders initialized. Ensure each category folder has 150+ robust .txt files.")

if __name__ == "__main__":
    populate_folders()