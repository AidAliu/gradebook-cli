# tests/test_service.py
import json
import os
import tempfile
import unittest
from unittest.mock import patch

from gradebook import service
import gradebook.storage as storage


class ServiceTests(unittest.TestCase):
    def setUp(self):
        # Create a temp JSON file and point storage.DEFAULT_PATH to it
        self.tmpdir = tempfile.TemporaryDirectory()
        self.data_file = os.path.join(self.tmpdir.name, "gradebook.json")

        # Patch the DEFAULT_PATH used by storage.load_data/save_data
        self._patcher = patch.object(storage, "DEFAULT_PATH", self.data_file)
        self._patcher.start()

        # Start with a clean structure
        self._write({
            "students": [],
            "courses": [],
            "enrollments": []
        })

    def tearDown(self):
        self._patcher.stop()
        self.tmpdir.cleanup()

    # ---------- Helpers ----------
    def _read(self):
        with open(self.data_file, "r", encoding="utf-8") as f:
            return json.load(f)

    def _write(self, data):
        os.makedirs(os.path.dirname(self.data_file), exist_ok=True)
        with open(self.data_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    # ---------- Tests ----------

    def test_add_student_happy_path(self):
        new_id = service.add_student("Alice")
        data = self._read()

        self.assertEqual(new_id, 1)
        self.assertEqual(len(data["students"]), 1)
        self.assertEqual(data["students"][0]["name"], "Alice")

    def test_add_grade_happy_path(self):
        # Prepare student, course, enrollment
        sid = service.add_student("Alice")
        service.add_course("CS101", "Intro to CS")
        service.enroll(sid, "CS101")

        # Add a grade
        service.add_grade(sid, "CS101", 95)

        data = self._read()
        enr = next(e for e in data["enrollments"]
                   if e["student_id"] == sid and e["course_code"] == "CS101")
        self.assertEqual(enr["grades"], [95])

    def test_compute_average_happy_path(self):
        sid = service.add_student("Alice")
        service.add_course("CS101", "Intro to CS")
        service.enroll(sid, "CS101")

        # Two grades -> average should be 95.0
        service.add_grade(sid, "CS101", 90)
        service.add_grade(sid, "CS101", 100)

        avg = service.compute_average(sid, "CS101")
        self.assertAlmostEqual(avg, 95.0, places=3)

    def test_add_grade_raises_if_not_enrolled(self):
        sid = service.add_student("Alice")
        service.add_course("CS101", "Intro to CS")
        # No enroll call here

        with self.assertRaises(ValueError) as ctx:
            service.add_grade(sid, "CS101", 80)

        self.assertIn("Enrollment not found", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
