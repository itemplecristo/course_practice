"""Unit tests for Module 02: Interacting with Web Services & REST APIs."""

import unittest
from course_6_automating_real_world_tasks.modules.module_02_web_services.practice import (
    example_function,
)


class TestModule02(unittest.TestCase):
    def test_example(self):
        self.assertTrue(example_function())


if __name__ == "__main__":
    unittest.main()
