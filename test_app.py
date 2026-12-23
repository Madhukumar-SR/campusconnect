import unittest
from app import dataset, recruitment, Circular, analytics
class CampusTests(unittest.TestCase):
    def test_data(self):
        self.assertEqual(len(dataset()),480)
        self.assertEqual(dataset(),dataset())
    def test_eligibility(self):
        r=recruitment(Circular(text="Python SQL CGPA >= 7 no active backlogs",skills="Python",cgpa=6,backlogs=0))
        self.assertEqual(r["eligibility"],"does not meet extracted criteria")
        self.assertIn("SQL",r["missing_skills"])
    def test_short(self):
        self.assertIn("classification",recruitment(Circular(text="x")))
    def test_analytics(self):
        self.assertEqual(sum(r["count"] for r in analytics()["yearly"]),480)
