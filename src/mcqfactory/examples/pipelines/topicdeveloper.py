from mcqfactory.pipeline.pipeline import OutputConsumer, Pipeline
from mcqfactory.pipeline.plstorage import Storage


class TopicDeveloper(Pipeline):

    system_prompt = "Eres un experto en el lenguaje de programación Python."

    DEFAULT_USER_PROMPT = """A continuación se indica un tema de una asignatura de programación. Tu tarea es devolver una lista de objetivos de aprendizaje que sería necesario conocer para dominar ese tema.

                    Tema: {topic}
                    """

    def __init__(self, name,storage=Storage(),user_prompt=DEFAULT_USER_PROMPT):
        super().__init__(name,storage=storage)
        self.user_prompt = user_prompt


    def run(self, input_data:dict, output: OutputConsumer):
        """
        expected: input_data {"topic": ...  }
        """
        self.chatbot.restart(self.system_prompt)
        prompt = self.user_prompt.format(**input_data)
        result = self.ask("develop-topic", prompt)
        output.consume(result)


class ListParser(OutputConsumer):

    def __init__(self):
        self.items = []

    @staticmethod
    def parse_items(text):
        for item in text.splitlines():
            item = item.strip()
            if item != "":
                yield item

    def consume(self, output : str, metadata =dict()):
        """
        return: None 
        """
        self.items = list(self.parse_items(output))


SECOND_LEVEL = """Escribe una lista no numerada de los aspectos que puede implicar aprender la siguiente competencia: {topic}"""