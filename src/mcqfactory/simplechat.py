
from mcqfactory.generation.config import SYSTEM_ROLE
from mcqfactory.generation.llmgen import ChatBot
from random import choice
import os
import argparse

def test():


    chatbot = ChatBot(system_role=SYSTEM_ROLE)
    prompt = "Genera una pregunta de opción múltiple adecuada para un curso introductorio de Python. La pregunta debe evaluar conceptos básicos como sintaxis, variables, estructuras de control o funciones. Incluye cuatro opciones de respuesta, de las cuales solo una debe ser correcta."

    answer = chatbot.ask(prompt)
    print(answer)
    
def test10():

    chatbot = ChatBot(system_role=SYSTEM_ROLE)
    prompt = "Genera diez preguntas de opción múltiple adecuada para un curso introductorio de Python. La pregunta debe evaluar conceptos básicos como sintaxis, variables, estructuras de control o funciones. Incluye cuatro opciones de respuesta, de las cuales solo una debe ser correcta."

    answer = chatbot.ask(prompt)
    print(answer)
    
    #new_prompt = 
    #answer.chatbot()
    #with open()


def generate_text():

    chatbot = ChatBot(system_role=SYSTEM_ROLE)

    prompt = """A continuación se dan algunas notas referentes a un tema específico de una clase de programación. Escribe un texto que explique de forma organizada las ideas impicadas en estas notas.
    
    """
    #Ejercicios Prog I/Ejercicios de ejemplo/Prog I
    path = "data/examples/prog-subject/out/"
    files = os.listdir(path)
    filename = choice(files)

    with open(os.path.join(path,filename)) as file_in:
        text = file_in.read()

    prompt += text
    print("prompt:")
    print(prompt)
    answer = chatbot.ask(prompt)
    print(answer)
    
    prompt = """Enumera de forma sintética las ideas principales que debería aprender un alumno sobre el tema mencionado. No escribas níngún párrafo introductorio ni posterior."""

    answer = chatbot.ask(prompt)
    print("answer:")
    print(answer)
    parts = answer.split("\n")



    new_prompt = """
                Genera una pregunta de opción múltiple que evalúe el aprendizaje de alguna de las ideas mencionadas. Incluye cuatro opciones de respuesta, de las cuales solo una debe ser correcta."
                """
    print("prompt:")
    print(new_prompt)
    answer = chatbot.ask(new_prompt)
    print("answer:")
    print(answer)


def chat():
    chatbot = ChatBot(system_role="Eres un asistente especializado en conocimiento técnico y científico.")


if __name__ == "__main__":

    parser = argparse.ArgumentParser(prog='simplechat',
                    description='simple chatbot test')
    
    parser.add_argument('--test', action="store_true")
    parser.add_argument('--chat',action="store_true")
    parser.add_argument('--generate',action="store_true")

    args = parser.parse_args()

    if args.test:
        test()
    elif args.chat:
        chat()
    elif args.generate:
        generate_text()

        #test10()
    #prompt = input("prompt>")

