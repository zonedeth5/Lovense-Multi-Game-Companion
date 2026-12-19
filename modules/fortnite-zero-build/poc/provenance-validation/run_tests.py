"""Deterministic offline runner for FTNZB provenance cases P01-P15."""
import unittest

if __name__ == "__main__":
    suite = unittest.defaultTestLoader.discover(start_dir=".", pattern="test_provenance_validator.py")
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    raise SystemExit(0 if result.wasSuccessful() else 1)
