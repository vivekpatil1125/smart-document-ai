from pathlib import Path
from typing import List, Tuple

def load_dataset() -> Tuple[List[str], List[str]]:
    """Load real-world documents from local category subfolders."""
    # Explicitly point to the root project dataset directory
    root_dataset = Path(__file__).resolve().parents[2] / "dataset"
    local_dataset = Path("dataset")
    
    if root_dataset.exists() and any(root_dataset.iterdir()):
        base_dir = root_dataset
    else:
        base_dir = local_dataset

    categories = ["Invoice", "Legal", "Medical", "Research", "Resume"]
    
    texts: List[str] = []
    labels: List[str] = []
    
    for category in categories:
        cat_path = base_dir / category
        if not cat_path.exists():
            print(f"Warning: Category folder {cat_path} does not exist.")
            continue
            
        for file_path in cat_path.glob("*.txt"):
            try:
                with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read().strip()
                    if len(content) > 20:
                        texts.append(content)
                        labels.append(category)
            except Exception as e:
                print(f"Error reading {file_path}: {e}")
                
    if not texts:
        raise ValueError(
            f"No text samples found in local directories under {base_dir.absolute()}. "
            f"Ensure folders ({categories}) contain populated .txt files."
        )
        
    return texts, labels