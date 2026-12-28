import unittest

from detection import compter_tentatives, detecter_brute_force


class TestDetectionExamples(unittest.TestCase):
    def test_counts_repeated_source_ip(self):
        lines = [
            "Failed password for admin from 192.168.1.10",
            "Failed password for root from 192.168.1.10",
        ]
        self.assertEqual(compter_tentatives(lines), {"192.168.1.10": 2})

    def test_detects_threshold(self):
        self.assertEqual(
            detecter_brute_force({"192.168.1.10": 5}),
            {"192.168.1.10": 5},
        )


if __name__ == "__main__":
    unittest.main()
