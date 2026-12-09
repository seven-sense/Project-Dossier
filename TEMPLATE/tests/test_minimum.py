"""The three tests every dossier needs (R7). Rename, fill in, and delete the skips.

Run with: python3 -m unittest discover tests
"""
import unittest


class Minimum(unittest.TestCase):
    @unittest.skip("fill in: what happens with an empty input?")
    def test_empty_input(self):
        ...  # e.g. an empty folder, an empty file, no rows: a clear message and exit status 1, no traceback

    @unittest.skip("fill in: what happens with a broken input?")
    def test_broken_input(self):
        ...  # e.g. a corrupt file, a missing column, a wrong type: logged with the block's error event

    @unittest.skip("fill in: one contract from docs/03-contracts.md")
    def test_contract_k1(self):
        ...  # build the K1 example from 03-contracts.md and check the shape the next block expects


if __name__ == "__main__":
    unittest.main()
