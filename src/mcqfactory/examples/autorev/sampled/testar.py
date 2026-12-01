import random
from mcqfactory.pipeline.pipeline import OutputConsumer
from mcqfactory.examples.autorev.exerciseeviewer import ExerciseReviewer


#TODO: Create another class (ExerciseEvaluator) that 
class TestAnswerEvaluator(ExerciseReviewer):


    def __init__(self, name,storage):
        super().__init__(name,storage=storage)


    def run(self, input_data:dict, output: OutputConsumer):
        result = random.choice(["SI", "NO"])
        output.consume(result)
        

