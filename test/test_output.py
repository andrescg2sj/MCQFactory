
import unittest

from mcqfactory.exercises.types import SingleAnswerMCQ
from mcqfactory.pipeline.output import CountFilenameFactory, MCQWriter
#from mcqfactory.experiments.exercisegeneratormod import ExerciseGeneratorMod


class TestOutput(unittest.TestCase):


    def test_filename_factory(self):

        fname_factory = CountFilenameFactory("./exercise.json")

        fname1 = fname_factory.generate_filename()

        fname2 = fname_factory.generate_filename()
        self.assertEqual("./exercise-0.json", fname1, "First exercise")
        self.assertEqual("./exercise-1.json", fname2, "Second exercise")


    def test_write_mcq(self):

        metadata = {"pipeline": "test-pipeline", "register": "0"}
        path = "out/test/"
        writer = MCQWriter(path)
        data = {"question": "What is a Python?",
                "answer": "A programming language",
                "distractors" : ["an animal", "a comedy group", "a subject"]}
        mcq = SingleAnswerMCQ("model-stamp",data)
        filename = writer.consume_mcq(mcq,metadata)
        self.assertTrue(filename.startswith(path),"Generated filename")
