"""
See `docs/AutoReviewer.md` for more information about this module.
"""


from mcqfactory.pipeline.pipeline import OutputConsumer, Pipeline


#TODO: Create another class (ExerciseEvaluator) that 
class InstructionsOptimizerPipeline(Pipeline):

    system_prompt = """Eres un experto optimizador de prompts. El contexto de trabajo son preguntas de opción múltiple referidas a una asginatura de programación.
Los prompts que vas a optimizar sirven para revisar distintos aspectos de estas preguntas de opción múltiple, para determinar si cumplen o una determinada caracterísitica o 
presentan un determinado error.
Cuando se te pida que optimices un prompt, debes ofrecer un prompt mejor que los que se te han proporcionado para realizar este tipo de tarea. 
No añadas ningún comentario. Tampoco añadas la tasa (rate) correspondiente. Escribe sólo el prompt.
"""


    user_prompt = """Se te va a proporcinar una lista de prompts y sus puntuaciones.
Tu tarea es escribir un nuevo prompt que sea mejor que los anteriores, es decir, que tenga un porcentaje de acierto (rate) más alto.
{task_details}

La lista de prompts y puntuaciones de ejemplo se encuentra a continuación:
    
{instructions_list}
"""

    def __init__(self, name,storage):
        super().__init__(name,storage=storage)


    def run(self, input_data:dict, output: OutputConsumer):
        """
        expected: input_data {"instructions_list": ... }
        """
        self.chatbot.restart(self.system_prompt)
        string_params = input_data.copy()
        if not "task_details" in string_params:
            string_params["task_details"] = ""
        prompt = self.user_prompt.format(**string_params)
        result = self.ask("check-answer", prompt)
        output.consume(result)
        

