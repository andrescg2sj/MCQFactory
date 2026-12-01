


import fnmatch
import json
import os
from mcqfactory.questions.questionio import load_questions_from_csv
from mcqfactory.utils.text.basic import truncate
from mcqfactory.exercises.layout import clean_question
from mcqfactory.utils.text.basic import unescape

#mcq-server
EXERCISES_PATH = "data/extypes"

def slides_filenames():
    return [filename for filename in os.listdir(EXERCISES_PATH) if fnmatch.fnmatch(filename,"data/extypes*.csv")]


def find_file(files, slidename):
    if slidename.endswith("txt"):
        slidename = slidename[:-3]
    for filename in files:
        if slidename in filename:
            return filename
    return None

def load_structure(files):
    content = None
    #Ejercicios Prog I/Ejercicios de ejemplo/Prog I
    with open("data/examples/prog-subject/contents.json","rt") as file_in:
        content = json.load(file_in)
    

    file_categories = dict()
    for key in content:
        file_categories[key] = []
        for filename in content[key]:
            exercises_filename = find_file(files, filename)
            if exercises_filename:
                file_categories[key].append(exercises_filename)

    return file_categories

def reverse_search(categories, filename):
    for key in categories:
        if filename in categories[key]:
            return key
    return None

def load_exercises_as_dict():
    """
    Format:
    {"question": question_text, 
    "options": [{"label":"A", "text", text_for_option_A, "score": number}, 
                ...]}
    """
    exercises_dict = dict()
    files = slides_filenames()

    file_categories = load_structure(files)

    for filename in files:
        exercises = load_questions_from_csv(os.path.join(EXERCISES_PATH, filename))
        category = reverse_search(file_categories, filename)
        
        for ex in exercises:
            exid = ex["id"]
            if exid in exercises:
                print("Warning! Duplicated id:", id)
            exercises_dict[exid] = ex
            #exercises_dict[exid] = category

    return exercises_dict


def sorted_keys(exercises):
    list_ids = list(exercises.keys())
    list_ids.sort(key = lambda s: int(s))
    return list_ids

def list_categories():
    exercises_dict = load_exercises_as_dict()

    list_ids = sorted_keys(exercises_dict)
    print("--- categories ---")
    for ex_id in list_ids:
        print("%s, %s" %(ex_id,exercises_dict[ex_id]))


    print("%d exercises loaded" % len(exercises_dict))


def find_malformed():
    exercises_dict = load_exercises_as_dict()

    keys = sorted_keys(exercises_dict)
    #count = 0
    malformed = []
    for ex_id in keys:
        question = truncate(clean_question(unescape(exercises_dict[ex_id]["question"])),40)
        options = exercises_dict[ex_id]["options"]
        opts = len(options)
        if opts != 4:
            malformed.append(ex_id)
            #print("%s, %d: %s" %(ex_id,opts, question))
    return malformed
