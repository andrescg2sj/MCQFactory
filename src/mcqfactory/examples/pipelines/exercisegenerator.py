from mcqfactory.exercises.types import QUESTION_TYPES
from mcqfactory.generation.genutils import EXTENDED_TAG_SET, llm_label_exercise
from mcqfactory.pipeline.pipeline import OutputConsumer, Pipeline


class ExerciseGenerator(Pipeline):

    def __init__(self, name,storage):
        super().__init__(name,storage=storage)


    def generate_main_points(self, notes):
        self.chatbot.restart()
        prompt = """A continuación se dan algunas notas referentes a un tema específico de una clase de programación. Escribe un texto que explique de forma organizada las ideas impicadas en estas notas.
        
        """

        prompt += notes
        #self.backup.store("elaborate/request", prompt)
        answer = self.chatbot.bu_ask("elaborate",prompt)
        #self.backup.store("elaborate/answer", answer)

        prompt = """Enumera de forma sumaria las ideas principales que debería aprender un alumno sobre el tema mencionado. No escribas níngún párrafo introductorio ni posterior."""

        #self.backup.store("main-ideas/request", prompt)
        answer = self.chatbot.bu_ask("main-ideas", prompt)
        #self.backup.store("main-ideas/answer", answer)
        parts = answer.split("\n")
        return [paragraph.strip() for paragraph in parts if paragraph.strip() != ""]



    #def generate_questions_for_slide(filename,smcqg, counter, base_path, output_filename_pattern, json_filename=None):
    def generate_questions_from_slide(self, source_id, slide_text, output : OutputConsumer, default_tags = False):
        #print("open:", filename)
        #with open(os.path.join(base_path, filename),"rt") as file_in:
        #    notes = file_in.read()
        notes = slide_text
        points = self.generate_main_points(notes)

        #base, _ = os.path.splitext(filename)
        #questions_filename = output_filename_pattern.format(base=base)
        #questions_filename = f"data/extypes/extypes-{timestamp}-{base}.csv"

        #with open(questions_filename, "wt") as file_out:
        #    qwriter = MCQWwiter(file_out)
        for i, idea in enumerate(points):
            #print("idea:", idea)

            for j, model in enumerate(QUESTION_TYPES):
                mcq_text = self.generate_exercise(i, model, idea)
                #qwriter.write(str(counter), mcq)

                #TODO: think how register keys are defined.
                register = "%s.%d.%d" % (source_id, i, j)

                metadata = {"source-slide": source_id, "point": i, "model": j,
                            "pipeline": self.name, "register": register}

                if default_tags:
                    tags = llm_label_exercise(mcq_text, EXTENDED_TAG_SET, self.chatbot)
                    metadata["default-labels"] = {"tags": tags}
                    print("assign default-labels. tags=", tags)


                output.consume(mcq_text, metadata)

                #count += 1
                #counter.increase()
                #print("--- question ---")
                    #print(mcq.question)
                    #print("answer>", mcq.answer)
                    #print("distractors>",mcq.distractors)


    def generate_exercise(self, model_id, model, idea):
        new_prompt = f"""
                    Genera una pregunta de opción múltiple. {model} El objetivo de la pregunta es evaluar el aprendizaje de la siguiente idea: {idea}
                
                    Escribe primero la pregunta, sin las opciones. Debajo, escribe [Respuesta:] y la respuesta correcta. Debajo, escribe tres distractores, cada uno precedido por la etiqueta [Distractor:]
                    """

        #mcqgen.set_prompt(new_prompt)
        #mcq = mcqgen.generate_mcq()

        key = f"gen-ex_i{idea}_m{model_id}"
        mcq_text = self.chatbot.bu_ask(key, new_prompt)
        return mcq_text

    def run(self, input_data:dict, output: OutputConsumer):
        #TODO: log input data? log configuration parameters?
        def_tags = input_data.get("add-default-tags", False)
        print("def_tags:", def_tags)
        self.generate_questions_from_slide(input_data["source-id"], input_data["slide-text"],output, def_tags)