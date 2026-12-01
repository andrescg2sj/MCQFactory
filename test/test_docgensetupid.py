



import unittest
from mcqfactory.experiments.docgensetupid import load_ideas_from_csv

TEST_PATH = "data/test/round2/selected-error-ideas.csv"

class TestDocGenSetupId(unittest.TestCase):

    def test_load_ideas_from_csv(self):
        ideas_and_types = load_ideas_from_csv(TEST_PATH)
        self.assertEqual(len(ideas_and_types), 18)
        self.assertEqual(ideas_and_types[0], ("Aplicar la recursividad en la resolución de problemas prácticos en programación.", 0))
        #self.assertEqual(ideas_and_types[1], ("idea2", 1))
        #self.assertEqual(ideas_and_types[2], ("idea3", 2))
