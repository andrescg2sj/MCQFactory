"""
See `docs/AutoReviewer.md` for more information about this module.
"""

from mcqfactory.pipeline.pipeline import OutputConsumer, Pipeline


#TODO: Create another class (ExerciseEvaluator) that 
class SampledAnswerEvaluator(Pipeline):

    system_prompt = "Eres un experto evaluador de preguntas de opción múltiple en Python."

    examples_intro = """A continuación tienes varios ejemplos, que son preguntas y respuestas que ya han sido evaluadas.
    
EJEMPLOS:
"""

    user_prompt = """Te voy a proponer una pregunta y una posible respuesta para esa pregunta. Te indicaré primero la respuesta y luego la pregunta.
Tu tarea es indicar si la respuesta indicada es una respuesta acertada para la pregunta. 
Responde sólo SI o NO. "SI" significa que la respuesta es correcta y "NO" significa que la respuesta no es correcta.

RESPUESTA A EVALUAR: {answer}

PREGUNTA A EVALUAR:
{question}

{examples_intro}

{examples}
"""

    def __init__(self, name,storage):
        super().__init__(name,storage=storage)


    def run(self, input_data:dict, output: OutputConsumer):
        """
        expected: input_data {"question": ... , "answer": ... }
        """
        self.chatbot.restart(self.system_prompt)
        string_params = input_data.copy()
        if input_data["examples"] == "":
            string_params["examples_intro"] = ""
        else:
            string_params["examples_intro"] = self.examples_intro
        prompt = self.user_prompt.format(**string_params)
        result = self.ask("check-answer", prompt)
        output.consume(result)
        

