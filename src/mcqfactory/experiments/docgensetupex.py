"""
Started 2025-09-02
Objective: generate MCQs using existing programming exercises (Doctorado/Repo_DEUSTO).
"""

import argparse
import os
import random


from mcqfactory.experiments.docgensetup import DatasetPart, create_register, generate_exercise
from mcqfactory.experiments.pipelines.exercisegeneratorext import input_data_template
from mcqfactory.resources.digest import DigestRegister
from mcqfactory.utils.utils import gen_timestamp

SINGLE_PLINE_CONFIG_SMALL_1 = {"prompt":"""Escribe una MCQ relacionada con el siguiente bloque de código:

```
{codeblock}
```
                               
Puede referirse al código dado, o a una modificación de este.                                                                          
La pregunta debe referirse a un bloque de código. El código no debe ser sólo ilustrativo, sino que debe ser esencial para entender la pregunta. El código no debe tener comentarios ni nombres que faciliten la comprensión de su funcionamiento.

{question_type}
                                  
El formato en que debes escribir la pregunta es el siguiente: Escribe primero la pregunta, sin las opciones. Debajo, escribe [Respuesta:] y la respuesta correcta. Debajo, escribe tres distractores, cada uno precedido por la etiqueta [Distractor:]

La pregunta no debe resultar obvia, sino suponer un reto para el estudiante. Los distractores deben parecer opciones posibles, pero no ser respuestas válidas. 
    """,
    "name": "doc-egmod-ex",
    "generative-model": "gpt-4o-mini-2024-07-18"}


USER_HOME = os.path.expanduser("~")

EXAMPLES_PATH = os.path.join(USER_HOME,"Documentos/Doctorado/Repo_DEUSTO/exemplos/")


def pick_random_folder(path):
    current_path = path
    while True:
        children = [d for d in os.listdir(current_path) if os.path.isdir(os.path.join(current_path, d))]
        if not children:
            return current_path
        current_path = os.path.join(current_path, random.choice(children))

def pick_example_exercise():
    """
    Starting from EXAMPLES_PATH, choose a random folder until there are no children folders.
    Return the path to that folder.
    """
    return pick_random_folder(EXAMPLES_PATH)



def generate_single_exercise(name):
    #pick an example exercise
    exercise_folder = pick_example_exercise()

    exercise_id = "1"

    #See docgensetup.py 'expand' option
    #limit = 1
    #part = DatasetPart(pline_conf=SINGLE_PLINE_CONFIG_1, count=1, params = {})
    pline_conf = SINGLE_PLINE_CONFIG_SMALL_1

    #e.g. params: idea, question_type, example

    tgt_folder = f"out/docgen2/{gen_timestamp()}/{name}"
    os.makedirs(tgt_folder, exist_ok=True)
    #TODO: this way of constructing register looks coupled. Refactor.

    register = create_register(name, exercise_id, tgt_folder)

    input_data = input_data_template(exercise_id, pline_conf["prompt"], 
                                     {"idea": "uso de listas en Python",
                                          "question_type": "Elige el tipo de pregunta: "},
                                     "doc="+exercise_folder)
    
    #TODO: add info about selected exercise into register-info

    #Is this the function I need?
    generate_exercise(input_data, register, pline_conf)



if __name__ == "__main__":


    parser = argparse.ArgumentParser(prog='docgensetup')
    subparsers = parser.add_subparsers(help='subcommand help', dest="subcommand")
    parser_s = subparsers.add_parser('single', help='single help')

    args = parser.parse_args()

    if args.subcommand == "single":
        print("single")
    
        pass