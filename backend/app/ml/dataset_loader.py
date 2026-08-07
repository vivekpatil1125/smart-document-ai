import json
import time
import zipfile
from pathlib import Path
from typing import Dict, List, Tuple

import requests

BASE_DIR = Path(__file__).resolve().parents[3]
DOC_LAYNET_DIR = BASE_DIR / "datasets" / "DocLayNet"
DEFAULT_ARCHIVE_PATH = BASE_DIR / "datasets" / "DocLayNet_core.zip"
DOC_LAYNET_URL = "https://codait-cos-dax.s3.us.cloud-object-storage.appdomain.cloud/dax-doclaynet/1.0.0/DocLayNet_core.zip"

DOC_CATEGORY_MAPPING: Dict[str, str] = {
    "financial_reports": "financial_report",
    "scientific_articles": "scientific_article",
    "laws_and_regulations": "legal_document",
    "government_tenders": "government_tender",
    "manuals": "manual",
    "patents": "patent",
}


def _download_doclaynet_archive() -> Path:
    """Download the DocLayNet archive into the datasets folder."""
    DOC_LAYNET_DIR.mkdir(parents=True, exist_ok=True)
    DEFAULT_ARCHIVE_PATH.parent.mkdir(parents=True, exist_ok=True)

    if DEFAULT_ARCHIVE_PATH.exists():
        return DEFAULT_ARCHIVE_PATH

    print(f"Downloading DocLayNet archive from {DOC_LAYNET_URL}...")

    last_error: Exception | None = None
    for attempt in range(3):
        try:
            response = requests.get(DOC_LAYNET_URL, stream=True, timeout=(10, 1800))
            response.raise_for_status()

            with DEFAULT_ARCHIVE_PATH.open("wb") as handle:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        handle.write(chunk)

            print(f"Saved DocLayNet archive to {DEFAULT_ARCHIVE_PATH}")
            return DEFAULT_ARCHIVE_PATH
        except Exception as exc:  # pragma: no cover - defensive loop
            last_error = exc
            if attempt < 2:
                time.sleep(2)
                continue

    raise RuntimeError(f"Failed to download DocLayNet archive: {last_error}")


def _extract_archive_if_needed(base_dir: Path) -> None:
    """Extract the DocLayNet archive into the expected directory if needed."""
    if (base_dir / "COCO" / "train.json").exists() or (base_dir / "train.json").exists():
        return

    archive_path = _download_doclaynet_archive()
    with zipfile.ZipFile(archive_path) as archive:
        archive.extractall(base_dir)

    if not any((base_dir / path).exists() for path in ["COCO", "train.json", "val.json", "test.json"]):
        nested_candidates = [path for path in base_dir.rglob("train.json") if path.is_file()]
        if nested_candidates:
            return


def _find_annotation_files(base_dir: Path) -> Tuple[Path, Path]:
    """Locate the COCO annotation JSON files for train/val/test."""
    candidates = [
        base_dir / "COCO" / "train.json",
        base_dir / "COCO" / "val.json",
        base_dir / "COCO" / "test.json",
        base_dir / "train.json",
        base_dir / "val.json",
        base_dir / "test.json",
    ]

    for candidate in candidates:
        if candidate.exists():
            return candidate, candidate.parent.parent / "PNG"

    _extract_archive_if_needed(base_dir)

    for candidate in candidates:
        if candidate.exists():
            return candidate, candidate.parent.parent / "PNG"

    nested_candidates = sorted([path for path in base_dir.rglob("train.json") if path.is_file()])
    if nested_candidates:
        annotation_path = nested_candidates[0]
        return annotation_path, annotation_path.parent.parent / "PNG"

    raise FileNotFoundError(
        "Could not locate DocLayNet COCO annotation files. "
        f"Expected files under {base_dir} or archive {DEFAULT_ARCHIVE_PATH}"
    )


def _load_doclaynet_records() -> List[Tuple[str, str]]:
    """Create document-level samples from DocLayNet image metadata.

    DocLayNet is a layout-analysis dataset rather than a document-category
    dataset. The closest document-level label is the high-level doc_category
    field in each COCO image record. We use that as the class label and use
    the page metadata and document name as the text sample.
    """
    records: List[Tuple[str, str]] = []

    annotation_path, image_dir = _find_annotation_files(DOC_LAYNET_DIR)

    if not annotation_path.exists():
        raise FileNotFoundError(f"DocLayNet annotation file not found: {annotation_path}")

    with annotation_path.open("r", encoding="utf-8") as handle:
        payload = json.load(handle)

    for image_record in payload.get("images", []):
        doc_category = image_record.get("doc_category", "unknown")
        mapped_label = DOC_CATEGORY_MAPPING.get(doc_category, doc_category)

        text_parts = [
            f"document_name: {image_record.get('doc_name', 'unknown')}",
            f"page_number: {image_record.get('page_no', 0)}",
            f"collection: {image_record.get('collection', 'unknown')}",
            f"category: {mapped_label}",
        ]

        records.append(("\n".join(text_parts), mapped_label))

    return records


def load_dataset() -> Tuple[List[str], List[str]]:
    """Load document-level samples from DocLayNet."""
    records = _load_doclaynet_records()

    texts = [text for text, _ in records]
    labels = [label for _, label in records]

    if not texts:
        raise ValueError(f"No DocLayNet records were found in {DOC_LAYNET_DIR}")

    return texts, labels