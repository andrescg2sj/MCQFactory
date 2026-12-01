
import os
from mcqfactory.exercises.serialize import MCQWwiter
from mcqfactory.generation.llmgen import MCQGenerator
from mcqfactory.utils.text.basic import escape
from mcqfactory.utils import gen_timestamp

class SampledMCQGenerator(MCQGenerator):

    def __init__(self, chatbot=None, store="out/advgen.csv"):
        MCQGenerator.__init__(self, chatbot=chatbot,store=store)
        self.question_count = 1

    def generate_main_points(self, notes):
        self.chatbot.restart()
        prompt = """A continuación se dan algunas notas referentes a un tema específico de una clase de programación. Escribe un texto que explique de forma organizada las ideas impicadas en estas notas.
        
        """


        prompt += notes
        self.backup.store("solicita-explica", prompt)
        answer = self.chatbot.ask(prompt)
        self.backup.store("explica", answer)
        
        prompt = """Enumera de forma sumaria las ideas principales que debería aprender un alumno sobre el tema mencionado. No escribas níngún párrafo introductorio ni posterior."""
        self.backup.store("slicita-principal", prompt)

        answer = self.chatbot.ask(prompt)
        self.backup.store("principales", answer)
        parts = answer.split("\n")
        return [paragraph.strip() for paragraph in parts if paragraph.strip() != ""]



    def create_questions(self, notes):
        mcqs = [] 

        parts = self.generate_main_points(notes) 



        for concept in parts:
            if not concept.strip() == "":
                
                print("concept:",concept)
                new_prompt = f"""
                            Genera una pregunta de opción múltiple que evalúe el aprendizaje de la siguiente idea: {concept}
                            
                            Escribe primero la pregunta, sin las opciones. Debajo, escribe [Respuesta:] y la respuesta correcta. Debajo, escribe tres distractores, cada uno precedido por la etiqueta [Distractor:]
                            """
                #self.backup.store("principales", new_prompt)
                #answer = self.chatbot.ask(new_prompt)
                #print("answer:")
                #print(answer)
                self.set_prompt(new_prompt)
                #TODO generate MCQ
                mcqs.append(self.generate_mcq())
        return mcqs


    def questions_from_slide(self, fullpath,qwriter: MCQWwiter):
        with open(fullpath,"rt") as file_in:
            text = file_in.read()

        mcqs = self.create_questions(text)

        for question in mcqs:
            s_id = "%d" % self.question_count
            self.question_count += 1
            qwriter.write(s_id, question)




    def run(self, output_filename):
        with open(output_filename, "wt") as file_out:
            writer = MCQWwiter(file_out)

            path = "data/examples/prog-subject/out/"
            #for filename in os.listdir(path)[1:2]:
            filename = os.listdir(path)[2]
            print("file:", filename)
            fullpath = os.path.join(path,filename)
            self.questions_from_slide(fullpath,writer)

 



    #def generate_mcq(self):
    #    super().generate_mcq()

def generation_example():
    timestamp = gen_timestamp()
    model_filename = f"genlog-{timestamp}.csv"
    questions_filename = f"slide-quest-{timestamp}.csv"
    print("creating:", model_filename)
    smcqg = SampledMCQGenerator(store=model_filename)
    smcqg.run(questions_filename)

if __name__ == "__main__":

    generation_example()
    pass