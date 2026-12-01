



import unittest

from mcqfactory.exercises.types import QUESTION_TYPES
from mcqfactory.postproc.parselogs import calc_exercise_model_id, compare_versions, get_idea_for_exercise, get_ideas_list, get_prompts


NUM_EXERCISES = 663

class TestQuestions(unittest.TestCase):

    def test_compare_versions(self):


        self.assertEqual(compare_versions("","4"), 1, " "" vs 4 should return 1")

        self.assertEqual(compare_versions("0.3","0.3.4"), 1, " 0.3 vs 0.3.4 should return 1")

        self.assertEqual(compare_versions("0.3","0.3"), 0, " "" equal versions should return 0")


    def test_calc_exercise_model(self):

        prompts = list(get_prompts())
        self.assertEqual(NUM_EXERCISES, len(prompts), "Número de prompts recuperados del log.")

        for i in range(NUM_EXERCISES):

            model_id = calc_exercise_model_id(i)

            self.assertGreater(prompts[i].find(QUESTION_TYPES[model_id]), -1, "prompt %d does no use model %d" % (i, model_id))


    def test_get_ideas(self):

        ideas = get_ideas_list()
        for i, idea in enumerate(ideas):
            picked = get_idea_for_exercise(i)
            self.assertEqual(picked[0],idea, "Comparando idea %d" %i)
        
            


