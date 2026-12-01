"""

See: egmodexp.py
"""

import argparse
import os
import random

from mcqfactory.exercises.types import QUESTION_TYPES
from mcqfactory.pipeline.plstorage import CSVStorage
from mcqfactory.experiments.content import load_ideas, load_topics_as_dict
from mcqfactory.experiments.utils import gen_tstamp_folder
from mcqfactory.experiments.pipelines.exercisegeneratormod import ExerciseGeneratorMod
from mcqfactory.experiments.extendedconsumers import PackageConsumer
from mcqfactory.resources.digest import ExperimentSetDigest
from mcqfactory.utils.text.basic import separator
from mcqfactory.utils.text.micromdtohtml import END_LINE
from mcqfactory.utils.utils import gen_timestamp


TOPICS_PATH = os.path.expanduser("~/Documentos/Doctorado/Datos2025/topics2.csv")


#This set is different form types.QUESTION_TYPES. 
#TODO: Track which exercises have been created with this types. Move types to XML configuration?
#MODEL_SET = [""] + EXERCISE_MODELS
QUESTION_TYPE_SET = ["",
            "La pregunta se referirá al resultado del bloque de código de ejemplo.",
            "Al bloque de código le faltará algún elemento o línea, y la pregunta interrogará por la línea faltante.",
            "El código adjunto debe incluir una instrucción que permita la entrada de datos por parte de usuario, y el enunciado preguntará por la entrada de usuario que cause un determinado comportamiento o resultado del programa."]


PLINE_CONFIG_1 = {"prompt":"""Genera una pregunta de opción múltiple. {model} El objetivo de la pregunta es evaluar el aprendizaje de la siguiente idea: {idea}
                    Al generar la pregunta, cuida los siguientes aspectos: la pregunta del enunciado debe ser coherente y tener sentido, y no ser confusa o ambigua. El enunciado no debe contener información que revele la respuesta. Los distractores deben parecer opciones posibles, pero no ser respuestas válidas.
                
                    Escribe primero la pregunta, sin las opciones. Debajo, escribe [Respuesta:] y la respuesta correcta. Debajo, escribe tres distractores, cada uno precedido por la etiqueta [Distractor:]
                    """,
                    "name": "egmod1",
                    "generative-model": "gpt-4o-mini",
                    "skip": 5}

#Ver promptlba: data/chats/chat-20250314-165720.json
PLINE_CONFIG_2 = {"prompt":"""Escribe una MCQ tal que su resolución correcta demuestra la siguiente competencia: {idea}
                  
La pregunta debe referirse a un bloque de código. El código no debe ser sólo ilustrativo, sino que debe ser esencial para entender la pregunta. El código no debe tener comentarios ni nombres que faciliten la comprensión de su funcionamiento.

{model}
                                  
El formato en que debes escribir la pregunta es el siguiente: Escribe primero la pregunta, sin las opciones. Debajo, escribe [Respuesta:] y la respuesta correcta. Debajo, escribe tres distractores, cada uno precedido por la etiqueta [Distractor:]
                    """,
                    "name": "egmod-oi2",
                    "generative-model": "gpt-4o-mini"}

PLINE_CONFIG_COMB_1 = {"prompt":"""Escribe una MCQ que involucre las siguientes ideas: 
{idea}
                                         
La pregunta debe referirse a un bloque de código. El código no debe ser sólo ilustrativo, sino que debe ser esencial para entender la pregunta. El código no debe tener comentarios ni nombres que faciliten la comprensión de su funcionamiento.

{model}
                                  
El formato en que debes escribir la pregunta es el siguiente: Escribe primero la pregunta, sin las opciones. Debajo, escribe [Respuesta:] y la respuesta correcta. Debajo, escribe tres distractores, cada uno precedido por la etiqueta [Distractor:]
                    """,
                    "name": "egmod-oi-comb1",
                    "generative-model": "gpt-4o-mini"}


PLINE_CONFIG_COMB_2 = {"prompt":"""Escribe una MCQ extremadamente difícil que involucre las siguientes ideas: 
{idea}
                                         
La pregunta debe referirse a un bloque de código. El código no debe ser sólo ilustrativo, sino que debe ser esencial para entender la pregunta. El código no debe tener comentarios ni nombres que faciliten la comprensión de su funcionamiento.

{model}
                                  
El formato en que debes escribir la pregunta es el siguiente: Escribe primero la pregunta, sin las opciones. Debajo, escribe [Respuesta:] y la respuesta correcta. Debajo, escribe tres distractores, cada uno precedido por la etiqueta [Distractor:]
                    """,
                    "name": "egmod-oi-comb2",
                    "generative-model": "gpt-4o-mini"}

PLINE_CONFIG_3 = {"prompt":"""Escribe una MCQ extremadamente difícil que involucre la siguiente idea: 
{idea}
                                         
La pregunta debe referirse a un bloque de código. El código no debe ser sólo ilustrativo, sino que debe ser esencial para entender la pregunta. El código no debe tener comentarios ni nombres que faciliten la comprensión de su funcionamiento.

{model}
                                  
El formato en que debes escribir la pregunta es el siguiente: Escribe primero la pregunta, sin las opciones. Debajo, escribe [Respuesta:] y la respuesta correcta. Debajo, escribe tres distractores, cada uno precedido por la etiqueta [Distractor:]
                    """,
                    "name": "egmod-oi-comb3",
                    "generative-model": "gpt-4o-mini"}



def run(ex_id: str, model_id : str, model : str,idea : str, exreg_filename, result_filename, pline_conf : dict):
    """
    pline_conf: {"prompt": ..., "name": ...}
    """
    
    input_data = {"exercise-id": ex_id,
                  "idea": idea,
                    "model_id": model_id,
                    "model": model,
                    "gen-ex-template": pline_conf["prompt"]}
    


    name = pline_conf["name"]
    storage = CSVStorage(exreg_filename)

    egmod = ExerciseGeneratorMod(name,storage, prompts={"gen-ex-template": pline_conf["prompt"]})
    if "generative-model" in pline_conf:
        egmod.change_generative_model(pline_conf["generative-model"])

    print("model:", egmod.chatbot.model)
    consumer = PackageConsumer(filename=result_filename)
    egmod.run(input_data, consumer)


def run_ex(ex_id: str, model_id : str, model : str,ideas : list, exreg_filename, result_filename, pline_conf : dict):
    """
    Used to insert serveal ideas into the prompt
    pline_conf: {"prompt": ..., "name": ...}
    """

    combined_ideas = "".join(["- "+line + END_LINE for line in ideas])
    
    input_data = {"exercise-id": ex_id,
                  "idea": combined_ideas,
                    "model_id": model_id,
                    "model": model}
    


    name = pline_conf["name"]
    storage = CSVStorage(exreg_filename)

    egmod = ExerciseGeneratorMod(name,storage, prompts={"gen-ex-template": pline_conf["prompt"]})
    if "generative-model" in pline_conf:
        egmod.change_generative_model(pline_conf["generative-model"])

    print("model:", egmod.chatbot.model)
    consumer = PackageConsumer(filename=result_filename)
    egmod.run(input_data, consumer)


def run_all(pline_conf, ideas_filename_csv, limit=-1):

    digest = ExperimentSetDigest()

    tgt_folder = gen_tstamp_folder()

    #for ex_id, idea in get_ideas(ex_ids_list):
    for num, idea in enumerate(load_ideas(ideas_filename_csv)):
        if limit > 0 and num > limit:
            break
        qst_type_id = num % len(QUESTION_TYPE_SET)
        
        print("num execise:", num)
        print("idea:", idea)
        print("q. type id:", qst_type_id)
        print("question type:", QUESTION_TYPE_SET[qst_type_id])

        ex_id = str(num)

        name = pline_conf["name"]
        exreg_filename = os.path.join(tgt_folder, f"execreg-{name}-{num}.csv")
        result_filename = os.path.join(tgt_folder, f"result-{name}-{num}.json")
        digest.add_register(exreg_filename, result_filename)
        run(ex_id, str(qst_type_id), QUESTION_TYPES[qst_type_id], idea, exreg_filename, result_filename, pline_conf)    
        print(separator())
    digest.write(tgt_folder)


def create_combined_exercise(pline_conf, ideas, num,tgt_folder, digest):
        print("num execise:", num)
        print("ideas:")
        for i in ideas:
            print("  ", i)
        ex_id = str(num)

        name = pline_conf["name"]
        exreg_filename = os.path.join(tgt_folder, f"execreg-{name}-{num}.csv")
        result_filename = os.path.join(tgt_folder, f"result-{name}-{num}.json")
        digest.add_register(exreg_filename, result_filename)
        run_ex(ex_id, "-", "", ideas, exreg_filename, result_filename, pline_conf)    


def create_combined_datasubset(pline_conf, topics, number, digest, tgt_folder):

    for num in range(number):

        model_id = num % len(QUESTION_TYPE_SET)

        chosen_topics = random.choices(topics,k=2)
        
        ideas = []
        for ct in chosen_topics:
            picked_idea = random.choice(ct["ideas"])
            ideas.append(picked_idea)

        create_combined_exercise(pline_conf, ideas, num, tgt_folder, digest)
        
        print(separator())


def run_combined(pline_conf, ideas_filename_csv, limit=-1):
    """
    Create exercises with two ideas.
    """
    if limit < 0:
        print("limit should be a positive number:", limit)
        return 

    tgt_folder = gen_tstamp_folder()

    topics = load_topics_as_dict(ideas_filename_csv)

    digest = ExperimentSetDigest()
    create_combined_datasubset(pline_conf, topics, limit, digest, tgt_folder)
    digest.write(tgt_folder)


def create_single_idea_dataset(limit=-1):
    pline_conf = PLINE_CONFIG_3
    ideas_filename_csv = TOPICS_PATH

    digest = ExperimentSetDigest()

    tgt_folder = gen_tstamp_folder()

    #for ex_id, idea in get_ideas(ex_ids_list):
    idea_set = list(load_ideas(ideas_filename_csv))

    if limit > 0:
        random.shuffle(idea_set)
        ideas = idea_set[:limit]
    else:
        ideas = idea_set

    for num, idea in enumerate(ideas):
        #model_id = num % len(MODEL_SET)
        
        print("num execise:", num)
        print("idea:", idea)
        #print("model_id:", model_id)
        #print("model:", MODEL_SET[model_id])

        ex_id = str(num)

        name = pline_conf["name"]
        exreg_filename = os.path.join(tgt_folder, f"execreg-{name}-{num}.csv")
        result_filename = os.path.join(tgt_folder, f"result-{name}-{num}.json")
        digest.add_register(exreg_filename, result_filename)
        #run(ex_id, "-", "", idea, exreg_filename, result_filename, pline_conf)    
        run(ex_id, "-", "", idea, exreg_filename, result_filename, pline_conf)    
        print(separator())
    digest.write(tgt_folder)



def create_mixed_dataset():
    filename = TOPICS_PATH

    #TODO: make this configurable
    combined_dataset_size = 49
    single_dataset_size = 98

    digest = ExperimentSetDigest()

    tgt_folder = gen_tstamp_folder()

    topics = load_topics_as_dict(filename)

    N = len(topics)

    # This is for clarity. We could use itertools to iterate through variations.
    variations = []
    for i in range(N):
        for j in range(N):
            variations.append((i,j))

    random.shuffle(variations)

    for num, var in enumerate(variations[:combined_dataset_size]):
        topic1 = topics[var[0]]
        topic2 = topics[var[1]]
        idea1 = random.choice(topic1["ideas"])
        idea2 = random.choice(topic2["ideas"])

        ideas = [idea1, idea2]

        create_combined_exercise(PLINE_CONFIG_COMB_2, ideas, num, tgt_folder, digest)

        print(separator())
        pass

    pline_conf = PLINE_CONFIG_3
    for i in range(single_dataset_size):
        num = combined_dataset_size + i
        
        print("num execise:", num)
        print("ideas:")
        for i in ideas:
            print("  ", i)
        ex_id = str(num)

        name = pline_conf["name"]
        exreg_filename = os.path.join(tgt_folder, f"execreg-{name}-{num}.csv")
        result_filename = os.path.join(tgt_folder, f"result-{name}-{num}.json")
        digest.add_register(exreg_filename, result_filename)
        run_ex(ex_id, "-", "", ideas, exreg_filename, result_filename, pline_conf)    
        
        print(separator())
        pass

    digest.write(tgt_folder)


if __name__ == "__main__":
    
    parser = argparse.ArgumentParser(prog='openideasetup')
    subparsers = parser.add_subparsers(help='subcommand help', dest="subcommand")
    parser_m = subparsers.add_parser('mixed', help='mixed help')
    parser_m.add_argument("path")
        #ideas_filename_csv = "out/develop-topics.csv"
    parser_s = subparsers.add_parser('single', help='mixed help')
    parser_s.add_argument("limit", type=int, default=-1)
    #run_all(PLINE_CONFIG_1, ideas_filename_csv)
    
    args = parser.parse_args()

    if args.subcommand == "single":
        """single idea""" 
        #run_combined(PLINE_CONFIG_COMB_2, TOPICS_PATH, 10)
        create_single_idea_dataset(args.limit)

    elif args.subcommand == "mixed": 
        #run_combined(PLINE_CONFIG_COMB_2, TOPICS_PATH, 10)
        create_mixed_dataset()

