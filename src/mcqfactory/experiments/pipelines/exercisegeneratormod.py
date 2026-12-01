#TODO: Create two different classes (pipelines) to use the whole pipeline or 
# just the final part (from mcqfactory.ne idea), or make the class configurable?
from mcqfactory.exercises.types import QUESTION_TYPES
from mcqfactory.pipeline.pipeline import OutputConsumer, Pipeline


DEFAULT_PROMPTS = {"elaborate": """A continuación se dan algunas notas referentes a un tema específico de una clase de program
ación. Escribe un texto que explique de forma organizada las ideas impicadas en estas notas.
        
        """,
        "main-ideas":"""Enumera de forma sumaria las ideas principales que debería aprender un alumno sobre el tema mencionado
. No escribas níngún párrafo introductorio ni posterior.""",
        "gen-ex-template": """
                    Genera una pregunta de opción múltiple. {model} El objetivo de la pregunta es evaluar el aprendizaje de la
 siguiente idea: {idea}
                
                    Escribe primero la pregunta, sin las opciones. Debajo, escribe [Respuesta:] y la respuesta correcta. Debaj
o, escribe tres distractores, cada uno precedido por la etiqueta [Distractor:]
                    """}

#TODO: Inherit from mcqfactory.examples.pipelines.ExerciseGenerator?
class ExerciseGeneratorMod(Pipeline):

    def __init__(self, name,storage, prompts = {}):
        super().__init__(name,storage=storage)
        self.prompts = DEFAULT_PROMPTS

        for key in prompts:
            if key in self.prompts:
                self.prompts[key] = prompts[key]


    def generate_main_points(self, notes):
        self.chatbot.restart()
        prompt = self.prompts["elaborate"]

        prompt += notes

        answer = self.chatbot.bu_ask("elaborate",prompt)


        prompt = self.prompts["main-ideas"]


        answer = self.chatbot.bu_ask("main-ideas", prompt)

        parts = answer.split("\n")
        return [paragraph.strip() for paragraph in parts if paragraph.strip() != ""]



    #def generate_questions_for_slide(filename,smcqg, counter, base_path, output_filename_pattern, json_filename=None):
    def generate_questions_from_slide(self, source_id, slide_text, output : OutputConsumer):

        notes = slide_text
        points = self.generate_main_points(notes)

        for i, idea in enumerate(points):
            #print("idea:", idea)

            for j, model in enumerate(QUESTION_TYPES):
                mcq_text = self.generate_exercise(i, model, idea)

                #TODO: think how register keys are defined.
                register = "%s.%d.%d" % (source_id, i, j)

                metadata = {"source-slide": source_id, "point": i, "model": j,
                            "pipeline": self.name, "register": register, "type": "full-exercise"}

                output.consume(mcq_text, metadata)



    def generate_exercise(self, model_id, model, idea):

        new_prompt = self.prompts["gen-ex-template"].format(model=model, idea=idea)

        self.storage.store("model_id", model_id)
        self.storage.store("model", model)
        self.storage.store("idea", idea)

        #FIXME: should we include the idea_id?
        key = f"gen-ex_i?_m{model_id}"
        mcq_text = self.chatbot.bu_ask(key, new_prompt)
        return mcq_text

    def run(self, input_data, output: OutputConsumer):
        #self.generate_questions_from_slide(input_data["source-id"], input_data["slide-text"],output)
        mcq_text = self.generate_exercise(input_data["model_id"], input_data["model"], input_data["idea"])

        register = "exercise-id:%s;model:%s" % (input_data["exercise-id"], input_data["model_id"])

        #TODO
        metadata = {"model": input_data["model_id"],
                    "pipeline": self.name, "register": register, "type": "full-exercise"}

        output.consume(mcq_text, metadata)