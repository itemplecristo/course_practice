"""Unit tests for Module 03: Automating Email Delivery & PDF Generation."""

import unittest
from course_6_automating_real_world_tasks.modules.module_03_automatic_emailing.practice import (
    example_function,
)


class TestModule03(unittest.TestCase):
    def test_example(self):
        self.assertTrue(example_function())


if __name__ == "__main__":
    unittest.main()
