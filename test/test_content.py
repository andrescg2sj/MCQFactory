import os
import unittest

from mcqfactory.experiments.content import load_ideas

CONTENT_PATH = "data/content"

MINIMUM_IDEAS = 10

class TestContent(unittest.TestCase):

    def test_load_ideas(self):
        filenames = os.listdir(CONTENT_PATH)
        self.assertIn("topics2.csv", filenames)
        self.assertIn("topics3.csv", filenames)

        idea_sets = dict()
        for filename in filenames:
            path = os.path.join(CONTENT_PATH, filename)
            ideas = list(load_ideas(path))
            idea_sets[filename] = ideas
            #See devel repo
            #self.assertGreater(len(ideas), MINIMUM_IDEAS)
        
        self.assertEqual(87, len(idea_sets["topics3.csv"]))

