



import os
import sys
from mcqfactory.exercises.types import QUESTION_TYPES
from mcqfactory.generation.llmgen import ChatBot
from mcqfactory.pipeline.pipeline import AutoStoreChatBot, StubChatBot
from mcqfactory.pipeline.plstorage import CSVStorage
from mcqfactory.experiments.pipelines.exercisegeneratormod import ExerciseGeneratorMod
from mcqfactory.experiments.extendedconsumers import PackageConsumer, PrintConsumer
from mcqfactory.resources.digest import ExperimentSetDigest
from mcqfactory.postproc.parselogs import calc_exercise_model_id, get_idea_for_exercise
from mcqfactory.postproc.resources import ERROR_EXERCISES, CORRECT_EXERCISES
from mcqfactory.pipeline.storageutils import PrintStorage
from mcqfactory.utils import gen_timestamp


NEW_GEN_EX_TEMPLATE = """Genera una pregunta de opción múltiple. {model} El objetivo de la pregunta es evaluar el aprendizaje de la siguiente idea: {idea}
                    Al generar la pregunta, cuida los siguientes aspectos: la pregunta del enunciado debe ser coherente y tener sentido, y no ser confusa o ambigua. El enunciado no debe contener información que revele la respuesta. Los distractores deben parecer opciones posibles, pero no ser respuestas válidas.
                
                    Escribe primero la pregunta, sin las opciones. Debajo, escribe [Respuesta:] y la respuesta correcta. Debajo, escribe tres distractores, cada uno precedido por la etiqueta [Distractor:]
                    """

PLINE_NAME = "rolemod1"

NEW_ROLE = "Eres un asistente de alta calidad en un curso introductorio sobre programación y pensamiento computacional. El lenguaje de programación usado es Python"


def test_pipeline():

    
    input_data = {"exercise-id": "-1",
                    "idea": "Los bloques if sirven para comprobar condiciones.",
                    "model_id": 4,
                    "model": "Un ejercicio que pregunta por el resultado de un programa",
                    "gen-ex-template": NEW_GEN_EX_TEMPLATE}
    

    chatbot = StubChatBot()


    #exreg_filename = f"out/{name}-{gen_timestamp()}.csv"
    #storage = CSVStorage((exreg_filename)
    storage = PrintStorage()
    egmod = ExerciseGeneratorMod(PLINE_NAME,storage)
    egmod.set_chatbot(chatbot)
    consumer = PrintConsumer()
    #consumer = PackageConsumer()
    egmod.run(input_data, consumer)



def run(ex_id: str, model_id : str, model : str,idea : str, exreg_filename, result_filename):

    
    input_data = {"exercise-id": ex_id,
                  "idea": idea,
                    "model_id": model_id,
                    "model": model,
                    "gen-ex-template": NEW_GEN_EX_TEMPLATE}
    

    chatbot = AutoStoreChatBot(NEW_ROLE)


    storage = CSVStorage(exreg_filename)

    egmod = ExerciseGeneratorMod(PLINE_NAME,storage)
    egmod.set_chatbot(chatbot)

    consumer = PackageConsumer(result_filename)
    egmod.run(input_data, consumer)


def get_ideas(exercises_list):

    for ex_id in exercises_list:
        idea, prompt = get_idea_for_exercise(int(ex_id)) 
        yield ex_id,idea

def test_get_ideas():
    for ex_id, idea in get_ideas():
        print("num execise:", ex_id)
        print("idea:", idea)
        


def run_all():

    digest = ExperimentSetDigest()

    tstamp = gen_timestamp()
    tgt_folder = os.path.join("out/", tstamp)
    if not os.path.isdir(tgt_folder):
        os.makedirs(tgt_folder)

    exercises = CORRECT_EXERCISES + ERROR_EXERCISES
    for ex_id, idea in get_ideas(exercises):
        model_id = calc_exercise_model_id(int(ex_id))
        print("num execise:", ex_id)
        print("idea:", idea)
        print("model_id:", model_id)
        print("model:", QUESTION_TYPES[model_id])

        exreg_filename = os.path.join(tgt_folder, f"execreg-{PLINE_NAME}-{ex_id}.csv")
        result_filename = os.path.join(tgt_folder, f"result-{PLINE_NAME}-{ex_id}.json")
        digest.add_register(exreg_filename, result_filename)
        run(ex_id, str(model_id), QUESTION_TYPES[model_id], idea, exreg_filename, result_filename)    
        print("-"*20)
    print("Writing digest...")
    digest.write(tgt_folder)
    print("Wrote:", digest.digest_filename)


if __name__ == "__main__":
    #if sys.argv[1] == 
    #run_all()
    if len(sys.argv) > 1:
        option = sys.argv[1]
        if option == "test":
            test_pipeline()
        elif option == "run":
            run_all()
    pass

