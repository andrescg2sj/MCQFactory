



import os
from mcqfactory.exercises.types import QUESTION_TYPES
from mcqfactory.pipeline.pipeline import StubChatBot
from mcqfactory.pipeline.plstorage import CSVStorage
from mcqfactory.experiments.pipelines.exercisegeneratormod import ExerciseGeneratorMod
from mcqfactory.experiments.extendedconsumers import PackageConsumer, PrintConsumer
from mcqfactory.resources.digest import ExperimentSetDigest
from mcqfactory.experiments.utils import gen_tstamp_folder
from mcqfactory.postproc.parselogs import calc_exercise_model_id, get_idea_for_exercise
from mcqfactory.postproc.resources import ERROR_EXERCISES, CORRECT_EXERCISES
from mcqfactory.pipeline.storageutils import PrintStorage
from random import shuffle

PLINE_CONFIG_1 = {"prompt":"""Genera una pregunta de opción múltiple. {model} El objetivo de la pregunta es evaluar el aprendizaje de la siguiente idea: {idea}
                    Al generar la pregunta, cuida los siguientes aspectos: la pregunta del enunciado debe ser coherente y tener sentido, y no ser confusa o ambigua. El enunciado no debe contener información que revele la respuesta. Los distractores deben parecer opciones posibles, pero no ser respuestas válidas.
                
                    Escribe primero la pregunta, sin las opciones. Debajo, escribe [Respuesta:] y la respuesta correcta. Debajo, escribe tres distractores, cada uno precedido por la etiqueta [Distractor:]
                    """,
                    "name": "egmod1"}

PLINE_CONFIG_2 = {"prompt":"""Genera una pregunta de opción múltiple. {model} La pregunta debe estar relacionada con la siguiente idea: {idea}
                    Al generar la pregunta, cuida los siguientes aspectos: la pregunta del enunciado debe ser coherente y tener sentido, y no ser confusa o ambigua. El enunciado no debe contener información que revele la respuesta. Los distractores deben parecer opciones posibles, pero no ser respuestas válidas.
                
                    Escribe primero la pregunta, sin las opciones. Debajo, escribe [Respuesta:] y la respuesta correcta. Debajo, escribe tres distractores, cada uno precedido por la etiqueta [Distractor:]
                    """,
                    "name": "egmod2"}


PLINE_CONFIG_3 = {"prompt":PLINE_CONFIG_2["prompt"],
                    "name": "egmod3-4m",
                    "generative-model": "gpt-4o-mini"}

# Models:
# See: https://platform.openai.com/docs/models#gpt-4o-mini
#
#

#NEW_GEN_EX_TEMPLATE = 

#PLINE_NAME = "egmod1"

def test_pipeline():

    
    input_data = {"idea": "Los bloques if sirven para comprobar condiciones.",
                    "model_id": 4,
                    "model": "Un ejercicio que pregunta por el resultado de un programa",
                    "gen-ex-template": PLINE_CONFIG_1["prompt"]}
    

    chatbot = StubChatBot()


    #exreg_filename = f"out/{name}-{gen_timestamp()}.csv"
    #storage = CSVStorage((exreg_filename)
    storage = PrintStorage()
    egmod = ExerciseGeneratorMod(PLINE_CONFIG_1["name"],storage)
    egmod.set_chatbot(chatbot)
    consumer = PrintConsumer()
    #consumer = PackageConsumer()
    egmod.run(input_data, consumer)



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

    egmod = ExerciseGeneratorMod(name,storage)
    if "generative-model" in pline_conf:
        egmod.change_generative_model(pline_conf["generative-model"])

    print("model:", egmod.chatbot.model)
    consumer = PackageConsumer(filename=result_filename)
    egmod.run(input_data, consumer)


def get_ideas(ex_ids_list : list):
    """
    ex_ids: list of strings of identifiers (number)
    """
    for ex_id in ex_ids_list:
        idea, prompt = get_idea_for_exercise(int(ex_id)) 
        yield ex_id,idea

def test_get_ideas():
    for ex_id, idea in get_ideas(ERROR_EXERCISES):
        print("num execise:", ex_id)
        print("idea:", idea)
        

def run_all(pline_conf, ex_ids_list):

    digest = ExperimentSetDigest()

    tgt_folder = gen_tstamp_folder()

    for ex_id, idea in get_ideas(ex_ids_list):
        model_id = calc_exercise_model_id(int(ex_id))
        print("num execise:", ex_id)
        print("idea:", idea)
        print("model_id:", model_id)
        print("model:", QUESTION_TYPES[model_id])

        name = pline_conf["name"]
        exreg_filename = os.path.join(tgt_folder, f"execreg-{name}-{ex_id}.csv")
        result_filename = os.path.join(tgt_folder, f"result-{name}-{ex_id}.json")
        digest.add_register(exreg_filename, result_filename)
        run(ex_id, str(model_id), QUESTION_TYPES[model_id], idea, exreg_filename, result_filename, pline_conf)    
        print("-"*20)
    digest.write(tgt_folder)


if __name__ == "__main__":
    #run_all(PLINE_CONFIG_2, ERROR_EXERCISES)

    c_exercises = CORRECT_EXERCISES.copy()
    shuffle(c_exercises)
    exercises_list = ERROR_EXERCISES + c_exercises[:len(ERROR_EXERCISES)]
    run_all(PLINE_CONFIG_3, exercises_list)
    pass

