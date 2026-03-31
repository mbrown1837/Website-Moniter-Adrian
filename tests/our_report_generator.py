import unittest
from datetime import datetime, timezone
from src import report_generator


class TestReportGenerator(unittest.TestCase):
    def test_generate_json_report(self):
        record = {
            "check_id": "chk-1",
            "site_id": "site-123",
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "status": "completed_no_changes",
            "meta_changes": {"description": {"old": "a", "new": "b"}},
        }
        out = report_generator.generate_json_report(record)
        self.assertIn('chk-1', out)
        self.assertIn('site-123', out)

    def test_generate_csv_report(self):
        records = [
            {
                "check_id": "chk-1",
                "site_id": "site-123",
                "timestamp_utc": "2025-01-01T00:00:00+00:00",
                "status": "completed_no_changes",
                "meta_changes": {"description": {"old": "a", "new": "b"}},
                "link_changes": {"added": ["/a"], "removed": ["/b"]},
            },
            {
                "check_id": "chk-2",
                "site_id": "site-999",
                "timestamp_utc": "2025-01-02T00:00:00+00:00",
                "status": "failed",
                "errors": "Timeout",
            },
        ]
        csv_out = report_generator.generate_csv_report(records)
        self.assertTrue(csv_out.startswith('check_id,site_id,timestamp_utc,status'))
        self.assertIn('chk-1', csv_out)
        self.assertIn('chk-2', csv_out)
        self.assertIn('meta_changes', csv_out)

    def test_generate_detailed_html_report_for_check(self):
        record = {
            "check_id": "chk-html",
            "site_id": "site-777",
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "status": "completed_with_changes",
            "content_diff_score": 0.9,
            "structure_diff_score": 0.95,
            "visual_diff_score": 0.1,
            "semantic_diff_score": 0.88,
            "content_diff_details": ["+ New line", "- Old line"],
            "semantic_diff_details": [(1, "inserted"), (-1, "deleted"), (0, "same")],
            "meta_changes": {"description": {"old": "x", "new": "y"}},
            "link_changes": {"added": ["/new"], "removed": ["/old"]},
            "image_src_changes": {"added_images": ["/img.png"], "removed_images": []},
            "canonical_url_change": {"old": "https://a", "new": "https://b"},
            "significant_change_detected": True,
        }
        html_out = report_generator.generate_detailed_html_report_for_check(
            record, site_name="Demo", site_url="https://demo"
        )
        self.assertIn('<h1>Monitoring Check Report</h1>', html_out)
        self.assertIn('Content Similarity (Difflib)', html_out)
        self.assertIn('Semantic Text Differences (Diff-Match-Patch)', html_out)
        self.assertIn('Meta Tag Changes', html_out)
        self.assertIn('Link Changes', html_out)
        self.assertIn('Image Source Changes', html_out)
        self.assertIn('Canonical URL Change', html_out)


if __name__ == '__main__':
    unittest.main()

