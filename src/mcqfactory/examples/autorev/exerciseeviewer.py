"""
See `docs/AutoReviewer.md` for more information about this module.

The semantics of this class is very specific.
We could easily generalize this class, in a way that it serves
 for different review elements just by changing the prompt.
In other words, do we need a different class for each prompt/review element?

Rather than "AnswerEvaluator", maybe we need an ElementAutoReviewer class.
"""

from mcqfactory.pipeline.pipeline import BufferConsumer, OutputConsumer, Pipeline
from mcqfactory.pipeline.plstorage import Storage
from mcqfactory.examples.autorev.setuputils import threshold
from mcqfactory.questions.question import get_best_option, single_answer_from_labeled_options


#TODO: Abstract class?
class ExerciseReviewer(Pipeline):

    default_system_prompt = "Eres un experto evaluador de ejercicios de respuesta múltiple en Python."

    default_user_prompt = """Te voy a proponer una pregunta y una posible respuesta para esa pregunta. Te indicaré primero la respuesta y luego la pregunta.
                    Tu tarea es indicar si la respuesta indicada es una respuesta acertada para la pregunta. Responde sólo SI o NO.

                    RESPUESTA: {answer}

                    PREGUNTA:
                    {question}
                    """
    
    exercise_template="""PREGUNTA:{question}

RESPUESTA_CORRECTA:{answer}

{distractors}
"""

    def __init__(self,name, user_prompt=default_user_prompt,system_prompt=default_system_prompt, storage=Storage()):
        super().__init__(name,storage=storage)
        self.system_prompt = system_prompt
        self.user_prompt = user_prompt


    def run(self, input_data:dict, output: OutputConsumer):
        """
        expected: input_data {"question": ... , "answer": ... }
        """
        self.chatbot.restart(self.system_prompt)
        prompt = self.user_prompt.format(**input_data)
        result = self.ask("check-answer", prompt)
        output.consume(result)

    @classmethod
    def format_exercise(cls, exercise):
        sa_exercise = single_answer_from_labeled_options(exercise["options"])
        distractors = "\n\n".join([f"DISTRACTOR_{i}:{dist}" for i, dist in enumerate(sa_exercise["distractors"])])
        return cls.exercise_template.format(question=exercise["question"], answer=sa_exercise["answer"], distractors=distractors)


         


    def review(self, exercise : dict, params : dict = {}):
        input_data = params.copy()
        input_data["question"] =  exercise["question"]
        input_data["answer"] =  get_best_option(exercise["options"])["text"]
        input_data["formatted_exercise"] = self.format_exercise(exercise)
        output = BufferConsumer()
        self.run(input_data, output)

        result = output.buffer
        return threshold(result)



#DEPRECATED
def check_answer_ex(reviewer : ExerciseReviewer, question : str, answer : str, params: dict):
    """
    cf. `check_answer(...)` in `sampledar.py`
    """
    input_data = params.copy()
    input_data["question"] =  question
    input_data["answer"] =  answer
    output = BufferConsumer()
    reviewer.run(input_data, output)

    result = output.buffer
    return threshold(result)
        

