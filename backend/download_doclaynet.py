from datasets import load_dataset

dataset = load_dataset(
    "docling-project/DocLayNet",
    cache_dir="datasets/doclaynet_cache"
)

print(dataset)