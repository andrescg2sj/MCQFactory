"""
Started 2025-10-07
Objective: generate MCQs using existing generating ideas.
"""


# I need to use process_idea_qtype().

import os
from mcqfactory.experiments.docgensetup import DatasetPart, create_register, generate_exercise, process_idea_qtype
from mcqfactory.experiments.ideapoolgen import IdeaGenerator
from mcqfactory.experiments.pipelines.plineconf import PLINE_CONFIG_DIF, PLINE_CONFIG_DIF_2
from mcqfactory.resources.digest import ExperimentSetDigest
from mcqfactory.exercises.types import QUESTION_TYPES
import csv

from mcqfactory.utils.utils import gen_timestamp

PROMPT_PATTERN_001 = """Escribe una MCQ difícil que involucre la siguiente idea: 
"{idea}"
                                         
La pregunta debe referirse a un bloque de código. El código no debe ser sólo ilustrativo, sino que debe ser esencial para entender la pregunta. El código no debe tener comentarios ni nombres que faciliten la comprensión de su funcionamiento.

{question_type}

{additional_instructions}
                                
El formato en que debes escribir la pregunta es el siguiente: Escribe primero la pregunta, sin las opciones. Debajo, escribe [Respuesta:] y la respuesta correcta. Debajo, escribe tres distractores, cada uno precedido por la etiqueta [Distractor:]
"""


PROMPT_PATTERN_002 = """Escribe una MCQ difícil que involucre la siguiente idea: 
"{idea}"
                                         
La pregunta debe referirse a un bloque de código. El código no debe ser sólo ilustrativo, sino que debe ser esencial para entender la pregunta. El código no debe tener comentarios ni nombres que faciliten la comprensión de su funcionamiento.

{question_type}

Insisto en que el ejercicio debe ser difícil, pudiendo alcanzar una dificultad extrema.

{additional_instructions}
                                
El formato en que debes escribir la pregunta es el siguiente: Escribe primero la pregunta, sin las opciones. Debajo, escribe [Respuesta:] y la respuesta correcta. Debajo, escribe tres distractores, cada uno precedido por la etiqueta [Distractor:]
"""

DEFAULT_INSTRUCTIONS_1 ="""A continuación se dan algunas indicaciones específicas sobre el contenido de la MCQ:
- En el código no debe haber definiciones de clases de objetos.
- No uses las librería "pickle" ni "json".
- No uses dictionary comprehensions.
- No uses funciones anidadas.
- No emples entrada/salida de ficheros binarios.
- No preguntes detalles específicos sobre el uso de args, kwargs.
"""

PLINE_CONFIG_DIF_3 = {"prompt": PROMPT_PATTERN_002,
    "name": "egmod-dif3",
    "generative-model": "gpt-4o-mini-2024-07-18"
    }

PLINE_CONFIG_DIF_4 = {"prompt": PROMPT_PATTERN_001,
    "name": "egmod-dif4",
    "generative-model": "gpt-4o-mini-2024-07-18"
    }

# Example data: (idea, question type index [between 0 and 2])
sample_exercise_data = [("idea1", 0),
                        ("idea2", 1),
                        ("idea3", 2)
                    ]




def generate_exercise_run_specific(part: DatasetPart, digest:ExperimentSetDigest, ideas_and_types, tgt_folder, types=False):
    """
    Generate exercises for a set of ideas and question types.
    """


    for i, (idea, q_type_idx) in enumerate(ideas_and_types):
        if part.count > 0 and i >= part.count:
            break


        q_type = QUESTION_TYPES[q_type_idx]
        print("- processing - q_type_idx:", q_type_idx,"; idea:", idea)
        part.prompt_params["additional_instructions"] = DEFAULT_INSTRUCTIONS_1
        #process_idea_qtype(idea, q_type_idx, q_type, part, digest, tgt_folder)
        register = create_register(part.pline_conf["name"], i, tgt_folder)
        digest.add_register(register=register)
        input_data = process_idea_qtype(idea, part, i, q_type_idx, q_type)
        generate_exercise(input_data, register, part.pline_conf)    


def sample_generate_specific():
    # load ideas and question types
    ideas_and_types = sample_exercise_data
    tgt_folder = "out/2025-10-07-selected-errors"
    part = DatasetPart(pline_conf = PLINE_CONFIG_DIF_3)
    digest = ExperimentSetDigest()

    generate_exercise_run_specific(part, digest, ideas_and_types, tgt_folder)


def load_ideas_from_csv(file_path):
    ideas_and_types = []
    with open(file_path, encoding='utf-8') as csvfile:
        reader = csv.reader(csvfile,delimiter=';')
        header = next(reader)  # Skip header row
        for row in reader:
            idea = row[1]
            q_type_idx = int(row[2])
            ideas_and_types.append((idea, q_type_idx))
    return ideas_and_types


if __name__ == "__main__":
    # Example usage
    ideas_and_types = load_ideas_from_csv("data/examples/round2/selected-error-ideas.csv")
    base_folder = "out/2025-10-07-selected-errors"
    models = ["gpt-4o-mini", "gpt-4o-mini-2024-07-18"]
    tstamp = gen_timestamp()
    for m_i, model in enumerate(models):
        for c_i, config in enumerate([PLINE_CONFIG_DIF, PLINE_CONFIG_DIF_4]):

            subdir = "m%02d-c%02d-%s" % (m_i+1, c_i+1, tstamp)
            tgt_folder = os.path.join(base_folder, subdir)
            if not os.path.exists(tgt_folder):
                os.makedirs(tgt_folder, exist_ok=True)
            pline_conf = config.copy()
            pline_conf["generative-model"] = model
            part = DatasetPart(pline_conf = pline_conf, count=20)
            digest = ExperimentSetDigest()
            generate_exercise_run_specific(part, digest, ideas_and_types, tgt_folder)
