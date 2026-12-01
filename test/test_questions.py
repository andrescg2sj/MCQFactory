



import unittest

from mcqfactory.questions.question import single_answer_from_labeled_options
from test import OPTIONS_EXAMPLE

class TestQuestions(unittest.TestCase):

    def test_sanswer_l_options(self):
        options = OPTIONS_EXAMPLE
        sing_ans = single_answer_from_labeled_options(options)

        self.assertEqual("esta es la buena", sing_ans["answer"], "La respuesta correcta no está bien seleccionada")
        self.assertEqual(3, len(sing_ans["distractors"]), "Número incorrecto de distractores")
                