
import unittest
from mcqfactory.experiments.docgensetup import DatasetPart, process_idea_general, process_idea_qtype
from mcqfactory.experiments.pipelines.plineconf import DOC_PLINE_CONFIG_1


class TestDocGenSetup(unittest.TestCase):


    def testing_process_idea_general(self):
        part = DatasetPart(DOC_PLINE_CONFIG_1, count = 1,prompt_params= {})
        input_data = process_idea_general("Aprender funciones", part, 1)
        self.assertIn("exercise-id", input_data)
        self.assertIn("gen-ex-template", input_data)
        self.assertIn("prompt-parameters", input_data)


    def testing_process_idea_qtype(self):
        part = DatasetPart(DOC_PLINE_CONFIG_1, count = 1,prompt_params= {})
        input_data = process_idea_qtype("Aprender funciones", part, 1, 0, "Resultado de una operación")
        self.assertIn("exercise-id", input_data)
        self.assertIn("gen-ex-template", input_data)
        self.assertIn("prompt-parameters", input_data)
        self.assertIn("register-info", input_data)
