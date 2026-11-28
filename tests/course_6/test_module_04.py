"""Unit tests for Module 04: Automating a Complete Pipeline from Data to Report."""

import unittest
from course_6_automating_real_world_tasks.modules.module_04_final_project.practice import (
    example_function,
)


class TestModule04(unittest.TestCase):
    def test_example(self):
        self.assertTrue(example_function())


if __name__ == "__main__":
    unittest.main()
