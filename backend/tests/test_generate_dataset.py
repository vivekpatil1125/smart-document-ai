import json

from app.ml.dataset_loader import load_dataset


def test_doclaynet_loader_reads_annotations_from_archive(tmp_path, monkeypatch):
    archive_path = tmp_path / "DocLayNet_core.zip"
    extracted_root = tmp_path / "DocLayNet"
    extracted_root.mkdir(parents=True, exist_ok=True)
    (extracted_root / "COCO").mkdir(parents=True, exist_ok=True)

    annotation_payload = {
        "images": [
            {
                "id": 1,
                "file_name": "page1.png",
                "width": 1025,
                "height": 1025,
                "doc_category": "financial_reports",
                "collection": "reports",
                "doc_name": "sample.pdf",
                "page_no": 1,
            }
        ]
    }

    (extracted_root / "COCO" / "train.json").write_text(
        json.dumps(annotation_payload),
        encoding="utf-8",
    )

    archive_path.write_bytes(b"fake-archive")

    monkeypatch.setattr("app.ml.dataset_loader.DOC_LAYNET_DIR", extracted_root)
    monkeypatch.setattr("app.ml.dataset_loader.DEFAULT_ARCHIVE_PATH", archive_path)
    monkeypatch.setattr("app.ml.dataset_loader._download_doclaynet_archive", lambda: archive_path)
    monkeypatch.setattr("app.ml.dataset_loader._extract_archive_if_needed", lambda base_dir: None)

    texts, labels = load_dataset()

    assert len(texts) == 1
    assert labels == ["financial_report"]
    assert "document_name: sample.pdf" in texts[0]
