import json
import unittest
from pathlib import Path
from unittest import mock

from app.ml.dataset_loader import load_dataset


class DatasetLoaderTests(unittest.TestCase):
    def test_load_dataset_returns_texts_and_labels(self):
        with mock.patch("app.ml.dataset_loader.DOC_LAYNET_DIR", Path("/tmp/doclaynet")):
            with mock.patch("app.ml.dataset_loader._find_annotation_files") as find_annotations:
                temp_dir = Path("/tmp/doclaynet")
                temp_dir.mkdir(parents=True, exist_ok=True)
                annotation_path = temp_dir / "train.json"
                annotation_path.write_text(
                    json.dumps(
                        {
                            "images": [
                                {
                                    "id": 1,
                                    "doc_category": "financial_reports",
                                    "collection": "reports",
                                    "doc_name": "sample.pdf",
                                    "page_no": 1,
                                }
                            ]
                        }
                    ),
                    encoding="utf-8",
                )
                find_annotations.return_value = (annotation_path, temp_dir)

                texts, labels = load_dataset()

        self.assertEqual(len(texts), 1)
        self.assertEqual(len(labels), 1)
        self.assertEqual(labels[0], "financial_report")
        self.assertIn("document_name: sample.pdf", texts[0])


if __name__ == "__main__":
    unittest.main()
