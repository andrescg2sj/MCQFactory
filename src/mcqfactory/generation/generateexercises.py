

import json
import os
from mcqfactory.exercises.serialize import MCQWwiter
from mcqfactory.exercises.types import QUESTION_TYPES
from mcqfactory.idmanager import IDCounter
from mcqfactory.generation.llmgen import MCQGenerator
from mcqfactory.generation.sampledgen import SampledMCQGenerator
from sys import argv

from mcqfactory.utils import gen_timestamp

TOPICS = ["variables, tipos de datos y operaciones", "estructuras de control", "listas y strings"]

def generate_exercise(mcqgen : MCQGenerator, model, idea):
    new_prompt = f"""
                Genera una pregunta de opción múltiple. {model} El objetivo de la pregunta es evaluar el aprendizaje de la siguiente idea: {idea}
            
                Escribe primero la pregunta, sin las opciones. Debajo, escribe [Respuesta:] y la respuesta correcta. Debajo, escribe tres distractores, cada uno precedido por la etiqueta [Distractor:]
                """
    
    mcqgen.set_prompt(new_prompt)

    mcq = mcqgen.generate_mcq()
    return mcq




def generate_questions_for_slide(filename,smcqg, counter, base_path, output_filename_pattern, json_filename=None):
    print("open:", filename)
    with open(os.path.join(base_path, filename),"rt") as file_in:
        notes = file_in.read()
    points = smcqg.generate_main_points(notes)

    base, _ = os.path.splitext(filename)
    questions_filename = output_filename_pattern.format(base=base)
    #questions_filename = f"data/extypes/extypes-{timestamp}-{base}.csv"
    with open(questions_filename, "wt") as file_out:
        qwriter = MCQWwiter(file_out)
        for idea in points:
            print("idea:", idea)

            for model in QUESTION_TYPES:
                mcq = generate_exercise(smcqg, model, idea)
                qwriter.write(str(counter), mcq)
                #count += 1
                counter.increase()
                print("--- question ---")
                print(mcq.question)
                print("answer>", mcq.answer)
                print("distractors>",mcq.distractors)


    if json_filename:                
        #filename = "out/test.json"
        with open(json_filename,"wt") as file_out:
            json.dump(smcqg.chatbot.messages, file_out)


    pass

def generate_from_slides():
    timestamp = gen_timestamp()
    model_filename = f"data/extypes/genlog-{timestamp}.csv"
    print("creating:", model_filename)
    smcqg = SampledMCQGenerator(store=model_filename)
    general_info = f"""program: {argv[0]}
                        function: generate_full_set()
                    """
    smcqg.backup.store("info", general_info)
    counter = IDCounter()
    filename_pattern = "data/extypes/extypes-{timestamp}".format(timestamp=timestamp) + "-{base}.csv"
    base_path = "data/examples/prog-subject/out/"
    for filename in os.listdir(base_path):
        generate_questions_for_slide(filename, smcqg, counter, base_path, filename_pattern)




def open_code_question():
    timestamp = gen_timestamp()
    model_filename = f"data/extypes/genlog-{timestamp}.csv"
    questions_filename = f"data/extypes/extypes-{timestamp}.csv"
    print("creating:", model_filename)
    smcqg = MCQGenerator(store=model_filename)
    general_info = f"""program: {argv[0]}
                    """
    smcqg.backup.store("info", general_info)
    #smcqg.run(questions_filename)

    #idea = "1. Las listas en programación permiten almacenar múltiples elementos en un solo lugar."
    


    topic = TOPICS[1]
    model = QUESTION_TYPES[2]
    #cf. SampledMCQGenerator.generate_question()
    new_prompt = f"""
                Genera una pregunta de opción múltiple. {model} La pregunta estará relacionada con este tema: {topic}
            
                Escribe primero la pregunta, sin las opciones. Debajo, escribe [Respuesta:] y la respuesta correcta. Debajo, escribe tres distractores, cada uno precedido por la etiqueta [Distractor:]
                """
    
    smcqg.set_prompt(new_prompt)

    mcq = smcqg.generate_mcq()
    print("--- question ---")
    print(mcq.question)
    print("answer>", mcq.answer)
    print("distractors>",mcq.distractors)


def generation_example():
    timestamp = gen_timestamp()
    model_filename = f"genlog-{timestamp}.csv"
    questions_filename = f"slide-quest-{timestamp}.csv"
    print("creating:", model_filename)
    smcqg = SampledMCQGenerator(store=model_filename)
    #smcqg.run(questions_filename)

    idea = "1. Las listas en programación permiten almacenar múltiples elementos en un solo lugar."

    #cf. SampledMCQGenerator.generate_question()
    new_prompt = f"""
                Genera una pregunta de opción múltiple. La pregunta se referirá al resultado de un bloque de código de ejemplo, que debes generar junto con la pregunta. El objetivo de la pregunta es evaluar el aprendizaje de la siguiente idea: {idea}
            
                Escribe primero la pregunta, sin las opciones. Debajo, escribe [Respuesta:] y la respuesta correcta. Debajo, escribe tres distractores, cada uno precedido por la etiqueta [Distractor:]
                """
    
    smcqg.set_prompt(new_prompt)

    answer = smcqg.generate_mcq()
    print("--- answer ---")
    print(answer)


def slide_test():
    """
    Sample export (for Asier).
    """
    timestamp = gen_timestamp()
    model_filename = f"out/genlog-{timestamp}.csv"

    smcqg = SampledMCQGenerator(store=model_filename)

    counter = IDCounter()
    filename_pattern = "out/extypes-{timestamp}".format(timestamp=timestamp) + "-{base}.csv"
    base_path = "data/examples/prog-subject/out/"
    filename =  os.listdir(base_path)[0]

    json_filename = "out/test001.json"
    generate_questions_for_slide(filename, smcqg, counter, base_path, filename_pattern,json_filename)


if __name__ == "__main__":

    #generation_example()
    #open_code_question()
    
    #generate_full_set()
    slide_test()
    pass


