#TODO: Create another class (ExerciseEvaluator) that 
from mcqfactory.pipeline.pipeline import OutputConsumer, Pipeline


class SimpleRefiner(Pipeline):

    system_prompt = "Eres un experto evaluador de ejercicios de respuesta múltiple en Python."

    create_distractors_pt = """Te voy a proporcionar la pregunta de una MCQ. Tu tarea es escribir diez distractores alternativos, que sean incorrectos, pero suficientemente plausibles para confundir a la persona que intenta resolver la MCQ.

Cada distractor debe estar precedido por el marcador [Distractor:]. Las respuestas no deben estar numeradas.

PREGUNTA:
{question}
    """

    sort_distractors_pt = """Devuelve la siguiente lista de distractores ordenada, de forma que los distractores más plausibles (con más posibilidades de confundir a la persona que responde la pregunta) queden en los primeros lugares.

    No escribas ningún párrafo introductorio, sólo la lista de distractores.
    
    {distractors}"""

    def __init__(self, name,storage):
        super().__init__(name,storage=storage)


    def run(self, input_data:dict, output: OutputConsumer):
        """
        expected: input_data {"question": ... }
        """
        self.chatbot.restart(self.system_prompt)
        prompt = self.create_distractors_pt.format(**input_data)
        distractors = self.ask("check-answer", prompt)

        sort_prompt = self.sort_distractors_pt.format(distractors=distractors)
        sorted_dst = self.ask("check-answer", sort_prompt)
        output.consume(sorted_dst)