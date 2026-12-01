
import csv
import fnmatch
import os
import random

from mcqfactory.exercises.organize import EXERCISES_PATH, load_exercises_as_dict, slides_filenames, sorted_keys,find_malformed
from mcqfactory.generation.llmgen import ChatBot
from mcqfactory.questions.questionio import load_questions_from_csv
from mcqfactory.generation.config import SYSTEM_ROLE

DEFAULT_TAG_SET = "variables, tipos, strings, operaciones, listas, entrada_salida, condicionales, bucles"
EXTENDED_TAG_SET = DEFAULT_TAG_SET + ", funciones"

DEFAULT_TAGS_PATH = "resources/defaulttags.csv"


def sample_llm_label():
    files = slides_filenames()
    
    filename = files[0]

    exercises = load_questions_from_csv(os.path.join(EXERCISES_PATH, filename))

    exercise = exercises[0]

    llm_label_exercise(exercise["question"])



def llm_label_exercise(text: str, tags=DEFAULT_TAG_SET, chatbot=None):

    #question = exercise["question"]

    if not chatbot:
        chatbot = ChatBot(system_role=SYSTEM_ROLE)

    
    prompt = f"""Considera la siguiente lista de etiquetas: {tags}

            Se te pide que, para la siguente pregunta sobre programación, indiques dos o tres de las etiquetas anteriores que permitan clasificar la pregunta:
            
            Escribe sólo las etiquetas, separadas por comas.
            
            PREGUNTA:
            """ + text
    answer = chatbot.ask(prompt)
    #print("---answer----")
    #print(answer)
    return answer








def previously_tagged():
    with open(DEFAULT_TAGS_PATH, "rt") as file_in:
        csvreader = csv.reader(file_in)
        list_ids = [row[0] for row in csvreader]
    return list_ids

def label_all_exercises():
    exercises_dict = load_exercises_as_dict()

    #keys = sorted_keys(exercises_dict)
    keys = list(exercises_dict.keys())
    print("%d keys"%len(keys))

    malformed = find_malformed()
    for mf in malformed:
        keys.remove(mf)

    print("%d well-formed keys"%len(keys))

    previous = previously_tagged()
    for ex_id in previous:
        keys.remove(ex_id)

    random.shuffle(keys)

    print("%d remaining keys"%len(keys))


    with open(DEFAULT_TAGS_PATH, "at") as file_out:
        csvwriter = csv.writer(file_out)
        for ex_id in keys:
            exercise = exercises_dict[ex_id]
            print("id:", ex_id)
            print("question:", exercise["question"])
            answer = llm_label_exercise(exercise["question"])
            print(answer)
            csvwriter.writerow([ex_id, answer])


def exercises_stats():
    exercises_dict = load_exercises_as_dict()

    #keys = sorted_keys(exercises_dict)
    keys = list(exercises_dict.keys())
    print("%d exercises"%len(keys))

    malformed = find_malformed()
    print("%d malformed exercises"%len(malformed))
    for mf in malformed:
        keys.remove(mf)

    print("%d well-formed exercises"%len(keys))

def slides_stats():
    files = slides_filenames()

    for filename in files:
        path = os.path.join("data/extypes/", filename)
        exercises = load_questions_from_csv(path)
        print("%s,%d" %(filename, len(exercises)))
        #with open("slides-stats.csv", "wt") as file_out:
            #csvwriter = new
        #with open(filename,"rt") as file_in:
        #    csvreader = csv.reader()



if __name__ == "__main__":

    #label_all_exercises()
    #print(previously_tagged())

    #exercises_stats()
    slides_stats()
