
"""
See `docs/AutoReviewer.md` for more information about this module.

See also comments for ÀutoReviewer.

This module contains the `CustomExerciseReviewer` class. 
An object of this class evaluates an exercise, with a configurable prompt.

TODO: Should the prompt be set at construction time or as a parameter 
to the run() function (as it is now)? 
"""

from mcqfactory.pipeline.pipeline import OutputConsumer
from mcqfactory.examples.autorev.exerciseeviewer import ExerciseReviewer


#TODO: Create another class (ExerciseEvaluator) that 
class CustomExerciseReviewer(ExerciseReviewer):
    """
    An object of this class evaluates an exercise, with a configurable prompt. 
    """

    system_prompt = "Eres un experto evaluador de ejercicios de respuesta múltiple en Python."

    default_instructions = """Te voy a proponer una pregunta y una posible respuesta para esa pregunta. Te indicaré primero la respuesta y luego la pregunta.
Tu tarea es indicar si la respuesta indicada es una respuesta acertada para la pregunta. Responde sólo SI o NO.
"""

    prompt_format = """{instructions}

RESPUESTA: {answer}

PREGUNTA:
{question}
"""

    def __init__(self, name,storage):
        super().__init__(name,storage=storage)


    def run(self, input_data:dict, output: OutputConsumer):
        """
        expected: input_data {"question": ... , "answer": ... }
        """
        self.chatbot.restart(self.system_prompt)
        prompt_args = input_data.copy()
        if not "instructions" in prompt_args:
            prompt_args["instructions"] = self.default_instructions

        prompt = self.prompt_format.format(**prompt_args)
        result = self.ask("check-answer", prompt)
        output.consume(result)
        

