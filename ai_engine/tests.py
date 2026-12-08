from django.test import SimpleTestCase

from .classifier import (
    CATEGORIES,
    _clean_llm_result,
    boost_urgency,
    classify_complaint,
    fallback_classify,
)


class FallbackTests(SimpleTestCase):
    def test_pothole(self):
        self.assertEqual(fallback_classify("big pothole on the main road")["category"], "pothole")

    def test_garbage(self):
        r = fallback_classify("Garbage dump not cleaned for a week, kachra everywhere")
        self.assertEqual(r["category"], "garbage")

    def test_unknown_goes_to_other(self):
        self.assertEqual(fallback_classify("hello world")["category"], "other")

    def test_urgent_words_raise_urgency(self):
        r = fallback_classify("Dangerous open drain near school, children at risk")
        self.assertIn(r["urgency"], ["high", "critical"])


class CleaningTests(SimpleTestCase):
    def test_invalid_values_are_fixed(self):
        r = _clean_llm_result({"category": "alien", "urgency": "super", "confidence": 5})
        self.assertEqual(r["category"], "other")
        self.assertEqual(r["urgency"], "medium")
        self.assertEqual(r["confidence"], 1.0)

    def test_bad_confidence_type(self):
        self.assertEqual(_clean_llm_result({"confidence": "abc"})["confidence"], 0.5)


class BoostTests(SimpleTestCase):
    def test_boost_raises_one_level(self):
        r = boost_urgency({"urgency": "medium", "reason": ""}, "pothole near the school")
        self.assertEqual(r["urgency"], "high")

    def test_boost_stops_at_critical(self):
        r = boost_urgency({"urgency": "critical", "reason": ""}, "accident near hospital")
        self.assertEqual(r["urgency"], "critical")


class ClassifyTests(SimpleTestCase):
    def test_empty_text_does_not_crash(self):
        r = classify_complaint("")
        self.assertEqual(r["source"], "fallback")
        self.assertIn(r["department"], CATEGORIES.values())

    def test_always_returns_required_keys(self):
        r = classify_complaint("Streetlight not working on my street")
        for key in ["category", "department", "urgency", "summary", "confidence", "reason", "source"]:
            self.assertIn(key, r)