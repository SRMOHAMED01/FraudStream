import unittest
import sys
from pathlib import Path

PROJECTOR_SRC = Path(__file__).resolve().parents[2] / "services" / "projector" / "src"
sys.path.insert(0, str(PROJECTOR_SRC))

from fraudprojector.repository import ProjectionResult
from fraudprojector.settings import ProjectorSettings


class TestProjector(unittest.TestCase):
    def test_default_topics_and_dsn_are_explicit(self):
        settings = ProjectorSettings()
        self.assertEqual(settings.topic, "fraud.transactions.scored.v1")
        self.assertIn("fraudstream", settings.dsn)

    def test_projection_statuses_are_distinct(self):
        self.assertEqual(ProjectionResult("INSERTED").status, "INSERTED")
        self.assertEqual(ProjectionResult("DUPLICATE").status, "DUPLICATE")
        self.assertEqual(ProjectionResult("CONFLICT", "HASH_MISMATCH").reason_code, "HASH_MISMATCH")


if __name__ == "__main__":
    unittest.main()
