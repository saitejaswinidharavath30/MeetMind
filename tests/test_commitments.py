
import sys
import os
import unittest
import tempfile

sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from backend import commitments


class TestCommitments(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()

        commitments.DB_NAME = os.path.join(
            self.temp_dir.name, "test.db"
        )

        commitments.create_table()

    def tearDown(self):
        self.temp_dir.cleanup()

    # Test 1: Add commitment
    def test_add_commitment(self):
        result = commitments.add_commitment(
            "Rahul", "Send demo", "2099-12-20"
        )
        self.assertEqual(
            result, "Commitment added successfully!"
        )

    # Test 2: View pending commitment
    def test_pending_commitment(self):
        commitments.add_commitment(
            "Rahul", "Send demo", "2099-12-20"
        )

        pending = commitments.get_pending_commitments()
        self.assertEqual(len(pending), 1)

    # Test 3: Complete commitment
    def test_complete_commitment(self):
        commitments.add_commitment(
            "Rahul", "Send demo", "2099-12-20"
        )

        result = commitments.complete_commitment(1)
        self.assertTrue(result)

    # Test 4: Overdue commitment
    def test_overdue_commitment(self):
        commitments.add_commitment(
            "Rahul", "Send demo", "2000-01-01"
        )

        overdue = commitments.get_overdue_commitments()
        self.assertEqual(len(overdue), 1)

    # Test 5: Empty contact name
    def test_empty_contact_name(self):
        with self.assertRaises(ValueError):
            commitments.add_commitment(
                "", "Send demo", "2099-12-20"
            )

    # Test 6: Empty task
    def test_empty_task(self):
        with self.assertRaises(ValueError):
            commitments.add_commitment(
                "Rahul", "", "2099-12-20"
            )

    # Test 7: Invalid deadline
    def test_invalid_deadline(self):
        with self.assertRaises(ValueError):
            commitments.add_commitment(
                "Rahul", "Send demo", "20-12-2026"
            )

    # Test 8: Delete commitment
    def test_delete_commitment(self):
        commitments.add_commitment(
            "Rahul", "Send demo", "2099-12-20"
        )

        result = commitments.delete_commitment(1)

        self.assertTrue(result)
        self.assertEqual(
            len(commitments.get_commitments()), 0
        )


if __name__ == "__main__":
    unittest.main()
