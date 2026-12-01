
"""
See `docs/AutoReviewer.md` for more information about this module.

This module uses `AutoReviewer` class to evaluate a list of exercises. 
"""



from mcqfactory.exercises.organize import EXERCISES_PATH
from mcqfactory.pipeline.pipeline import BufferConsumer
from mcqfactory.pipeline.plstorage import CSVStorage
from mcqfactory.examples.autorev.exerciseeviewer import ExerciseReviewer
from mcqfactory.examples.autorev.setuputils import store_results, threshold
from mcqfactory.questions.question import single_answer_from_labeled_options
from mcqfactory.registry.registry import Registry
from mcqfactory.utils.text.basic import load_list
from mcqfactory.utils.utils import gen_timestamp

def check_answer(reviewer : ExerciseReviewer, question : str, answer : str):
    input_data = {"question": question, "answer": answer}
    output = BufferConsumer()
    reviewer.run(input_data, output)

    result = output.buffer
    return threshold(result)


    

def check_proposed_answer(reviewer : ExerciseReviewer, registry : Registry, ex_ref):
    """
    
    input: ex_ref: reference (path) to the exercise

    output:
        evaluation of the correctness of the exercise (SI/NO)

    """
    #load exercise

    #result = check_proposed_answer()

    #output: ref,value (CSV)

    exercise = registry.load_exercise(ex_ref)
    sa_exercise = single_answer_from_labeled_options(exercise["options"])

    return check_answer(reviewer, exercise["question"], sa_exercise["answer"])



def check_list(reviewer : ExerciseReviewer, registry : Registry, refs_lst : list):
    """
    check_list: check a list of exercises
    input: list of references (paths) to exercises
    output: list of dictionaries with the following keys:
        - ref: reference (path) to the exercise
        - result: result of the evaluation (SI/NO)
    """
    results = []
    for ex_ref in refs_lst:
        print("ref:", ex_ref)
        result = check_proposed_answer(reviewer, registry, ex_ref)
        print("result:", result)
        results.append({"ref": ex_ref, "result": result})

    return results    


def test():
    example_ref = "andres/exgen-mixed/20250207-105114/exercise--515.json"
    
    #exercise = registry.load_exercise(example_ref)
    #sa_exercise = single_answer_from_labelled_options(exercise["options"])
    #print(sa_exercise)
    result = check_proposed_answer(reviewer, registry, example_ref)
    print("Answer:", result)
    

if __name__ == "__main__":

    #path = EXERCISES_PATH
    exercises_path = "data/examples/autorev/classifier/reports/data/exercises/"
    registry = Registry(exercises_path)


    cstg = CSVStorage(f"out/ans-eval1-backup-{gen_timestamp()}.csv")
    reviewer = ExerciseReviewer("ans-eval1-4om", cstg)
    reviewer.chatbot.set_model("gpt-4o-mini")

    #test()
    ref_list_file = "data/examples/round1/rev2-files.txt"
    references = load_list(ref_list_file)
    results = check_list(reviewer, registry, references)
    store_results(results, f"out/ans-eval1-results-{gen_timestamp()}.csv")
