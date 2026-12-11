import unittest
from copy import deepcopy

from fastapi import HTTPException

from src.app import activities, signup_for_activity


class SignupCapacityTests(unittest.TestCase):
    def setUp(self):
        self.original_activities = deepcopy(activities)
        activities.clear()
        activities.update(
            {
                "Chess Club": {
                    "description": "Chess",
                    "schedule": "Fridays",
                    "max_participants": 2,
                    "participants": ["student1@mergington.edu"],
                }
            }
        )

    def tearDown(self):
        activities.clear()
        activities.update(self.original_activities)

    def test_signup_succeeds_when_a_spot_remains(self):
        response = signup_for_activity(
            "Chess Club",
            "student2@mergington.edu",
        )

        self.assertEqual(
            response,
            {"message": "Signed up student2@mergington.edu for Chess Club"},
        )
        self.assertEqual(len(activities["Chess Club"]["participants"]), 2)

    def test_signup_is_rejected_when_activity_is_full(self):
        activities["Chess Club"]["participants"].append("student2@mergington.edu")

        with self.assertRaises(HTTPException) as error:
            signup_for_activity("Chess Club", "student3@mergington.edu")

        self.assertEqual(error.exception.status_code, 409)
        self.assertEqual(error.exception.detail, "Activity is full")
        self.assertEqual(len(activities["Chess Club"]["participants"]), 2)

    def test_duplicate_signup_still_returns_existing_error(self):
        with self.assertRaises(HTTPException) as error:
            signup_for_activity("Chess Club", "student1@mergington.edu")

        self.assertEqual(error.exception.status_code, 400)
        self.assertEqual(error.exception.detail, "Student is already signed up")


if __name__ == "__main__":
    unittest.main()
