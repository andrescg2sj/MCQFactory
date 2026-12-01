from mcqfactory.questions.question import generate_labelled_options, single_answer_from_labeled_options


QUESTION_TYPES = ["La pregunta se referirá al resultado de un bloque de código de ejemplo, que debes generar junto con la pregunta.",
                    "La pregunta se referirá a un bloque de código de ejemplo, al que faltará algún elemento o línea. Debes generar dicho código junto con la pregunta.",
                    "La pregunta se referirá a un bloque de código de ejemplo, y a la entrada que el usuario debería introducir para obtener un resultado concreto. Debes generar dicho código junto con la pregunta."]


class SingleAnswerMCQ:
    #TODO: Refactor? should MCQ contain the model_stamp?

    def __init__(self, model_stamp, data):
        self.model_stamp = model_stamp
        self.question = data["question"]
        self.answer = data["answer"]
        self.distractors = data["distractors"]

    def dict_with_labelled_options(self):
        data = dict()
        data["question"] = self.question
        options = generate_labelled_options(self.answer, self.distractors)
        data["options"] = options
        return data
    
    @classmethod
    def from_labeled_options(cls, question, labeled_options, model_stamp=""):
        
        data = single_answer_from_labeled_options(labeled_options).copy()
        data["question"] = question
        return SingleAnswerMCQ(model_stamp, data)