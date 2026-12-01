

from mcqfactory.llm.gptrequest import request

from mcqfactory.generation.llmgen import BUGenerator,MCQGenerator
from mcqfactory.utils import gen_timestamp

class PromptMutator(BUGenerator):

    def __init__(self, temperature=1,store="simplegen/meta.csv"):
        BUGenerator.__init__(self, temperature=temperature,store=store)

        self.metaprompt_base = """A continuación se dan algunos ejemplos de prompts, precedidos de una puntuación. 
        Genera un nuevo prompt similar, pero modificado en algún aspecto, de forma que la puntuación del nuevo prompt sea máxima o superior a las de los ejemplos.
        Escribe sólo el nuevo prompt, no la puntuación que le corresponde.

        """

    def build_meta_prompt(self, scores, prompts):
        metaprompt = self.metaprompt_base
        for s, p in zip(scores, prompts):
            metaprompt += f"""puntuación: {s}
            prompt: {p}

            """
        self.set_prompt(metaprompt)

    def generate_new_prompt(self, scores, prompts):
        self.build_meta_prompt(scores, prompts)

        answer = self.run_request()
        return answer


if __name__ == "__main__":
    mutator = PromptMutator()

    task =     "Escribe una pregunta de test para un curso introductorio de Python\n"
    
    MCQ_format = "Escribe primero la pregunta. Debajo, escribe [Respuesta:] y la respuesta correcta. Debajo, escribe tres distractores, cada uno precedido por la etiqueta [Distractor:]"


    tstamp = gen_timestamp()
    filename = f"simplegen/questions-{tstamp}.csv"
    quest_gen = BUGenerator(store=filename)


    scores = []
    prompts = []

    for j in range(5):
        prompt = task + MCQ_format
        quest_gen.set_prompt(prompt)
        
        score = 0
        for i in range(5):
            mcq = quest_gen.run_request()
            print("Generated exercise:")
            print(mcq)
            print()
            feedback = input("evaluation(0/1):")
            quest_gen.backup.store("feedback", feedback)
            value = int(feedback)
            score += value
        scores.append(score)
        prompts.append(task)

        task = mutator.generate_new_prompt(scores,prompts)
        print("new task:")
        print(task)


        


    pass