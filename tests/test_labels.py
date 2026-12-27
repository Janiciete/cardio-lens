"""Synthetic CL-004 policy tests. No project data required."""
import io
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cardiolens.labels import (AnnotationError, CLASSES, MAX_ANNOTATION_CHARS,
                               map_codes, parse_annotations, read_catalog)


CATALOG = """,diagnostic,diagnostic_class,form,rhythm
NORM,1.0,NORM,,
IMI,1,MI,,
OTHER_MI,1,MI,,
NDT,1,STTC,1,
LAFB,1,CD,,
LVH,1,HYP,,
SR,,,,1
FORM,0,NORM,1,
"""


class ParseTests(unittest.TestCase):
    def test_zero_and_boundaries(self):
        self.assertEqual(parse_annotations(" {'A':0.0,'B':50,'C':100.0} "),
                         {"A": 0.0, "B": 50, "C": 100.0})
        self.assertEqual(parse_annotations("{}"), {})

    def test_reject_non_dictionaries(self):
        for text in (None, "", "   ", "{", "[]", "('IMI',)", "None", "{'A'}"):
            with self.subTest(text=text), self.assertRaises(AnnotationError):
                parse_annotations(text)

    def test_reject_nonliteral_or_empty_keys(self):
        for text in ("{1: 23}", "{' ': 23}", "{**x}", "{unknown: 23}", "{b'IMI':0}"):
            with self.subTest(text=text), self.assertRaisesRegex(AnnotationError, "invalid_code"):
                parse_annotations(text)

    def test_duplicate_keys_are_not_silently_overwritten(self):
        with self.assertRaisesRegex(AnnotationError, "duplicate_code"):
            parse_annotations("{'IMI':0,'IMI':100}")

    def test_invalid_likelihoods_even_on_unknown_codes(self):
        for value in ("-1", "100.01", "1e400", "nan", "float('inf')", "False", "True",
                      "None", "'90'", "[]", "{'A':0}", "1+2", "2j"):
            with self.subTest(value=value), self.assertRaisesRegex(AnnotationError, "invalid_likelihood"):
                parse_annotations("{'IMI':100,'UNKNOWN':" + value + "}")

    def test_executable_expressions_never_run(self):
        for text in ("__import__('sys').exit()", "{'X': __import__('sys').exit()}",
                     "{'X': y for y in range(100)}"):
            with self.assertRaises(AnnotationError):
                parse_annotations(text)

    def test_input_bound(self):
        with self.assertRaisesRegex(AnnotationError, "too_long"):
            parse_annotations("{'" + "a" * MAX_ANNOTATION_CHARS + "':0}")


class MappingTests(unittest.TestCase):
    def setUp(self):
        self.catalog = read_catalog(io.StringIO(CATALOG))

    def test_class_order_and_each_singleton(self):
        self.assertEqual(CLASSES, ("NORM", "MI", "STTC", "CD", "HYP"))
        for index, code in enumerate(("NORM", "IMI", "NDT", "LAFB", "LVH")):
            mapped = map_codes({code: 0.0}, self.catalog)
            self.assertEqual(mapped.target, tuple(int(i == index) for i in range(5)))

    def test_non_diagnostic_never_produces_norm(self):
        for codes in ({}, {"SR": 100}, {"FORM": 50}, {"UNLISTED": 100}):
            self.assertEqual(map_codes(codes, self.catalog).target, (0, 0, 0, 0, 0))

    def test_multi_label_order_and_deduplication(self):
        codes = {"IMI": 0, "OTHER_MI": 80, "LVH": 100, "SR": 0}
        result = map_codes(codes, self.catalog)
        self.assertEqual(result.target, (0, 1, 0, 0, 1))
        self.assertEqual(result.non_diagnostic, 1)
        self.assertFalse(result.contradictory)
        self.assertEqual(result, map_codes(dict(reversed(codes.items())), self.catalog))

    def test_explicit_norm_and_abnormal_both_retained(self):
        result = map_codes({"IMI": 100, "NORM": 0}, self.catalog)
        self.assertTrue(result.contradictory)
        self.assertEqual(result.target, (1, 1, 0, 0, 0))
        self.assertFalse(map_codes({"NORM": 100, "SR": 0}, self.catalog).contradictory)

    def test_unknown_preserves_mapped_findings_without_guessing_case(self):
        result = map_codes({"MI?": 0, "norm": 100, "NDT": 80}, self.catalog)
        self.assertEqual(result.unknown, ("MI?", "norm"))
        self.assertEqual(result.target, (0, 0, 1, 0, 0))

    def test_invalid_or_duplicate_catalog_rows_block(self):
        for row in ("UNUSED,1,,,", "UNUSED,1,OTHER,,", "IMI,1,MI,,", "X,yes,MI,,",
                    ",1,MI,,", "X,1"):
            with self.subTest(row=row), self.assertRaises(ValueError):
                read_catalog(io.StringIO(CATALOG + row))

    def test_bad_catalog_schema(self):
        for text in ("", "code,diagnostic,diagnostic_class\n", ",diagnostic,diagnostic\n",
                     ",diagnostic,diagnostic_class\n"):
            with self.assertRaises(ValueError):
                read_catalog(io.StringIO(text))


if __name__ == "__main__":
    unittest.main()
