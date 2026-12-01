


import unittest
import os

from mcqfactory.pipeline.pipeline import StubChatBot
from mcqfactory.pipeline.storageutils import PrintStorage
from mcqfactory.experiments.pipelines.exercisegeneratormod import ExerciseGeneratorMod
from mcqfactory.experiments.extendedconsumers import PrintConsumer


class TestQuestions(unittest.TestCase):

    def setUp(self):
        # Avoid crash caused by ChatBot initialization
        os.environ["OPENAI_API_KEY"] = ""     
        #FIXME: Refactor: don't load openai unless necessary


    def test_egmod_pipeline(self):


        chatbot = StubChatBot()
        
        input_data = {"exercise-id": "void",
                      "idea": "Los bloques if sirven para comprobar condiciones.",
                      "model_id": 4,
                      "model": "Un ejercicio que pregunta por el resultado de un programa"}
        
        storage = PrintStorage()



        egmod = ExerciseGeneratorMod("egtest",storage)
        egmod.set_chatbot(chatbot)

        consumer = PrintConsumer()
        egmod.run(input_data, consumer)
        
        
        
    pass