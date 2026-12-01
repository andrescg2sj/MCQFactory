import unittest

from mcqfactory.examples.autorev.exerciseeviewer import ExerciseReviewer
from test import OPTIONS_EXAMPLE

EXERCISE_EXAMPLE = {"question": "what is Python?", "options": OPTIONS_EXAMPLE}

class TestExerciseReviewer(unittest.TestCase):

    def test_format_exercise(self):
        exercise = EXERCISE_EXAMPLE
        formatted = ExerciseReviewer.format_exercise(exercise)
        self.assertIsInstance(formatted, str, "Unexpected type for formatted.")
        contents = [exercise["question"]] + [item["text"] for item in exercise["options"]]
        for item in contents:
            self.assertIn(item, formatted, f"'{item}' not found in formatted exercise")
                
