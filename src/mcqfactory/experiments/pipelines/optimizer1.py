"""
See `genalternative.py`, class Optimizer.
"""


from mcqfactory.generation.alternatives import MODIFY_2, SOLVING_PROMPT
from mcqfactory.pipeline.pipeline import BufferConsumer, OutputConsumer, Pipeline


#TODO: Should SOLVING_PROMPT be in this file, or in a database?

def concat_list(text, items: list):
    for cmt in items:
        text += "- "+ cmt + "\n"
    return text
     



class Optimizer1(Pipeline):

    def __init__(self, name, storage):
        super().__init__(name, storage)


  #See  generation.alternatives
    def gen_solving_instructions(self, comments):
        prompt = concat_list(SOLVING_PROMPT, comments)

        return self.ask("solving-instructions", prompt)



    #See generation.alternatives
    def improve_exercise(self, exercise,comments):
        data = {"exercise": exercise, "comments":comments}
        buffer = BufferConsumer()
        self.run(data, buffer)
        return buffer.buffer


    def run(self, input_data : dict, output: OutputConsumer, metadata=dict()):
        solver = self.gen_solving_instructions(input_data["comments"])
        exercise = input_data["exercise"]
        prompt = MODIFY_2.format(**{"instructions": solver, "example": exercise["question"]})
        answer = self.ask("improve-exercise", prompt)
        output.consume(answer,metadata)