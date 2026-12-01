from mcqfactory.exercises.serialize import SerializableSAMCQ
from mcqfactory.exercises.types import SingleAnswerMCQ
from mcqfactory.generation.llmgen import gen
from mcqfactory.generation.textprocess import build_question
from mcqfactory.llm.gptrequest import request


def simple_chat():
    #prompt = input("prompt>"
    tema = "variables"


    prompt = f"Escribe una pregunta de test para un curso introductorio de Python, dentro del tema de {tema}. Escribe primero la pregunta. Debajo, escribe [Respuesta:] y la respuesta correcta. Debajo, escribe tres distractores, cada uno precedido por la etiqueta [Distractor:]"


    print("prompt:")
    print(prompt)
    answer = request(prompt)
    print("answer:")
    print(answer)


def test_samcq():
    with open("out/test-answer1.txt","rt") as file_in:
        text = file_in.read()
        samcq = SingleAnswerMCQ("x", build_question(text))
        ser_mcq = SerializableSAMCQ(samcq)
        print(ser_mcq.data_row())


def test_correction():
    prompt = """Escribe una pregunta de test para un curso introductorio de Python.

    A continuación, se indican ejemplos de preguntas.
    No utilices los ejemplos dados, inventa otra pregunta.

    Ejemplos:
    ¿Cuál es la forma correcta de asignar un valor a una variable en Python?
    ¿Qué es una variable en Python?
    ¿Cuál es la diferencia entre una variable de tipo entero (int) y una variable de tipo cadena (str) en Python?
    """
    gen.set_prompt(prompt)
    samcq = gen.generate_mcq()
    