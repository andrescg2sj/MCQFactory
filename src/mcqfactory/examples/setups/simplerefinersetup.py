

import csv
from mcqfactory.exercises.contentformat import load_exercise_file, save_exercise_file
from mcqfactory.pipeline.plstorage import CSVStorage
from mcqfactory.examples.pipelines.simplerefiner import SimpleRefiner
import sys

from mcqfactory.examples.pipelines.topicdeveloper import ListParser
from mcqfactory.questions.question import generate_labelled_options, single_answer_from_labeled_options
from mcqfactory.utils import gen_timestamp

def replace_distractors(exercise, new_distractors : list):
    new_exercise = exercise.copy()

    options = single_answer_from_labeled_options(exercise["options"])
    
    print("replacing distractors:")
    print("new distractors:", new_distractors)
    if len(new_distractors) < len(options["distractors"]):
        options["distractors"][:len(new_distractors)] = new_distractors
    else:
        options["distractors"] = new_distractors

    new_exercise["options"] = generate_labelled_options(options["answer"], options["distractors"])
   
    return new_exercise



def remove_tag(item):
    TAG = "[Distractor:]"
    pos = item.find(TAG)
    item = item[pos+len(TAG):]
    return item.strip()



def refine_setup(filename_in,  filename_out):
    
    exercise = load_exercise_file(filename_in)

    show_exercise(exercise)

    cstg = CSVStorage(f"out/srefiner1-{gen_timestamp()}.csv")

    pline = SimpleRefiner("srefiner1", cstg)
    
    consumer =ListParser()

    pline.run({"question": exercise["question"]}, consumer)
        
    print("-"*20)
    for item in consumer.items:
        print("item:",item)

    distractors = [remove_tag(item) for item in consumer.items[:3]]

    new_exercise = replace_distractors(exercise, distractors)
    save_exercise_file(filename_out, new_exercise)
    show_exercise(new_exercise)


def show_exercise(exercise):

    print("Pregunta:")
    print(exercise["question"])

    options = single_answer_from_labeled_options(exercise["options"])
    print("Answer:", options["answer"]) 
    print("Distractors:")
    for d in options["distractors"]:
        print("  ", d) 


def test_load(filename_in):

    exercise = load_exercise_file(filename_in)

    show_exercise(exercise)

def test_remove_tag():
    item = "  [Distractor:]  hello world"
    print("without tag:", remove_tag(item))

if __name__ == "__main__":
    filename_in = sys.argv[1]
    filename_out = sys.argv[2]
    refine_setup(filename_in, filename_out)
    #test_load(filename_in)

    #test_remove_tag()


    #Example:
    # mcqfactory/out/20250317-175820/ (una idea - sin código)
    # mcqfactory/out/20250317-184443/ (dos ideas)