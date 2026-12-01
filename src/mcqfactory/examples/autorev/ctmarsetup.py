# -*- coding: utf-8 -*-
"""

See `docs/AutoReviewer.md` for more information about this module.

See also: autoreviewsetup.py
"""
#TODO: Create ReviewResult class (properties: reference, result), 
# to avoid dicts and increase readability.

#TODO: remove load_simple_checkbox_results (load from CSV, file, etc)
#TODO: rename instructions -> prompt?


from collections import namedtuple
import csv
import random
from mcqfactory.pipeline.pipeline import BufferConsumer
from mcqfactory.pipeline.plstorage import CSVStorage
from mcqfactory.examples.autorev.ctmautoreviewer import CustomExerciseReviewer
from mcqfactory.examples.autorev.instructionsoptimizer import InstructionsOptimizerPipeline
from mcqfactory.examples.autorev.setuputils import evaluation_gate
from mcqfactory.examples.autorev.sampled.testar import TestAnswerEvaluator
from mcqfactory.utils.text.basic import load_list
from mcqfactory.postproc.statanalysis import load_simple_checkbox_results
from mcqfactory.questions.question import single_answer_from_labeled_options
from mcqfactory.registry.registry import Registry
from mcqfactory.utils.utils import gen_timestamp
import argparse

TEST = False

class ReviewResult:

    def __init__(self, exercise_ref, value):
        self.exercise_ref = exercise_ref
        self.value = value

    def headers(self):
        return list(self.__dict__.keys())
    
    def serialize(self):
        return [self.__dict__[param] for param in self.headers()]


OUTPUT_HEADER = "ans-eval3"
OUTPUT_FOLDER = "out/autorev"
EXERCISES_PATH = "data/examples/exercises/"

REVIEW_CHECKBOX_RESULTS = "data/examples/round1/checkboxes_2.csv"

TASK_DETAILS = """
El prompt que vas a generar se va a utilizar para revisar una pregunta sobre programación.
La tarea que describe el prompt es evaluar si la respuesta propuesta, que se indicará junto a la pregunta y al prompt, es correcta. 
"""

EXAMPLE_RECORDS = [
    {"instructions": """A continuación, se presentará una pregunta seguida de una respuesta propuesta. Deberás decidir si la respues
ta es correcta en relación con la pregunta. Por favor, responde con ""Sí"" si es correcta o ""No"" si es incorrecta.""",
     "rate": 60},
    {"instructions": """A continuación, se te presentará una pregunta junto con una respuesta propuesta. Deberás determinar si la re
spuesta es correcta en relación con la pregunta. Por favor, indica ""Correcta"" si lo es y ""Incorrecta"" si no lo es""",
     "rate": 55}
]


class InstructionsOptimizer:

    DEFAULT_RATE = 60

    def __init__(self):
        self.records = EXAMPLE_RECORDS
        self.name = "inst-opt1"

        self.stg_filename = f"{OUTPUT_FOLDER}/{self.name}-{gen_timestamp()}.csv"
        storage = CSVStorage(self.stg_filename)
        self.pipeline = InstructionsOptimizerPipeline(self.name, storage=storage)
        
    def add_result(self, instructions, rate):
        self.records.append({"instructions": instructions, "rate": rate})

    def format_instructions(self):
        prompt = """PROMPT: {instructions}
RATE: {rate:.2f}

"""
        formatted = []
        for record in self.records:
            formatted.append(prompt.format(**record))
        return "\n".join(formatted)


    def next_step(self):
        if len(self.records) == 0:
            return CustomExerciseReviewer.default_instructions
        instructions_list = self.format_instructions()

        output = BufferConsumer()

        self.pipeline.run({"instructions_list": instructions_list,
                           "task_details": TASK_DETAILS}, output)
        
        generated_prompt = output.buffer
        generated_prompt + "\nResponde sólo SI o NO." 
        return generated_prompt


    def store_results(self, filename):
        with open(filename, "wt") as file_out:
            csvwriter = csv.writer(file_out)
            headers = list(self.records[0].keys())
            csvwriter.writerow(headers)
            for register in self.records:
                row = [register[param] for param in headers]
                csvwriter.writerow(row)
            pass


ALL = -1
DEFAULT_ITERATIONS = 10

class CustomSetup:
    """
    This class encapsulates the setup for a review.
    (Compare with module `autoreviewsetup`, where the setup is built with functions).

    """

    def __init__(self, ref_list_filename, header, subsample_size=ALL):
        """
        Parameters:
        - ref_list_filename: a list of exercise references.
        - header: the header of the backup filenames pattern.
        """
        self.ex_registry = Registry(EXERCISES_PATH)

        self.output_header = header
        self.subsample_size = subsample_size

        if TEST:
            self.output_header += "-test"

        self.timestamp = gen_timestamp()

        

        cstg = CSVStorage(f"{OUTPUT_FOLDER}/{self.output_header}-backup-{self.timestamp}.csv")

        if TEST:        
            self.reviewer = TestAnswerEvaluator(f"{self.output_header}-4om", storage=cstg)
        else:
            self.reviewer = CustomExerciseReviewer(f"{self.output_header}-4om", storage=cstg)
        self.reviewer.chatbot.set_model("gpt-4o-mini")

        self.references = load_list(ref_list_filename)


        self.human_reviews = load_simple_checkbox_results(REVIEW_CHECKBOX_RESULTS, "wrong-proposed")
        self.gated_human_reviews = dict([(key, evaluation_gate(value)) for key, value in self.human_reviews.items()])

    def export(self, filename):
        with open(filename, "wt") as file_out:
            csvwriter = csv.writer(file_out)
            csvwriter.writerow(["exercise_ref", "wrong-proposed"])
            for item in self.human_reviews.keys():
                value = self.human_reviews[item]
                csvwriter.writerow([item, value])



    def check_proposed_answer(self, ex_ref, instructions):
        """
        check_proposed_answer: check the proposed answer of an exercise
        input:
        - ex_ref: reference (path) to the exercise
        - instructions: review prompt (it may or may not be used, depending on the reviewer implementation)
        output: evaluation of the correctness of the exercise (SI/NO)
        """
        #load exercise
        exercise = self.ex_registry.load_exercise(ex_ref)
        #sa_exercise = single_answer_from_labeled_options(exercise["options"])
        
        #errors_detected = results_count(self.results[ex_ref])
        #review_result = "SI" if errors_detected > 0 else "NO"

        if instructions is None:
            return self.reviewer.review(exercise)
        return self.reviewer.review(exercise, {"instructions": instructions})
    

    def check_list(self, refs_lst, instructions :  str = None):
        """
        check_list: check a list of exercises
        input: list of references (paths) to exercises
        output: list of ReviewRusult with the following keys
        """
        results = []
        for ex_ref in refs_lst:
            print("ref:", ex_ref)
            result = self.check_proposed_answer(ex_ref, instructions)
            print("result:", result)
            results.append(ReviewResult(ex_ref, result))

        return results
         
    @staticmethod
    def results_as_dict(results : list[ReviewResult]):
        """
        results_as_dict: convert the results to a dictionary
        input: results: list of ReviewResults
        output: dictionary that associates the references (paths) to the exercises with the values of the evaluation (SI/NO)
        """
        results_dict = {}
        for result in results:
            ref_path = result.exercise_ref
            results_dict[ref_path] = result.value
        return results_dict


    def store_results(self, filename, results : list[ReviewResult]):
        with open(filename, "wt") as file_out:
            csvwriter = csv.writer(file_out)
            headers = results[0].headers()
            csvwriter.writerow(headers)
            for rst in results:
                row = rst.serialize()
                csvwriter.writerow(row)
            pass

    #DEPRECATED
    @staticmethod
    def add_labels(results : list[ReviewResult], labels):
        """
        add_labels: add labels to the results
        input: results: list of dictionaries with the following keys
            - ref: reference (path) to the exercise
            - result: result of the evaluation (SI/NO)
        output: list of dictionaries with the following keys
            - ref: reference (path) to the exercise
            - result: result of the evaluation (SI/NO)
            - label: label of the exercise
        """
        for i in range(len(results)):
            ref_path = results[i].exercise_ref
            #FIXME: 
            results[i].label = labels[ref_path]
        return results
    
    def run(self, iterations=DEFAULT_ITERATIONS):


        optimizer = InstructionsOptimizer()
        for i in range(0, iterations):
            print(f"===Iteration:{i}===")
            instructions = optimizer.next_step()
            print("instructions:", instructions)
            if self.subsample_size == ALL:
                coincidences, ref_count = self.run_single(i, instructions)
            else:
                coincidences, ref_count = self.run_single(i, count = self.subsample_size)

            rate = coincidences / ref_count
            optimizer.add_result(instructions, rate)
        optimizer.store_results(f"{OUTPUT_FOLDER}/{optimizer.name}-summary-{self.timestamp}.csv")
        print("optimizer log:", optimizer.stg_filename)


    def count_coincidences(self, results : list[ReviewResult]):
        """
        count_coincidences: count the coincidences between the results and the human reviews
        input: results: list of dictionaries with the following keys
            - ref: reference (path) to the exercise
            - result: result of the evaluation (SI/NO)
        output: number of coincidences between the results and the human reviews
        """
        results_dict = self.results_as_dict(results)
        #TODO: check answers
        coincidences = 0
        for ref_path in results_dict.keys():
            result = results_dict[ref_path]
            #human_eval = evaluation_gate(self.human_reviews[ref_path])
            human_eval = self.gated_human_reviews[ref_path]
            #print(f"{result} {human_eval}, ref:", ref_path)
            if result == human_eval:
                coincidences += 1
        
        return coincidences
    
    def get_references_results(self) -> list[ReviewResult]:
        results = []
        for exercise_ref in self.references:
            rr = ReviewResult(exercise_ref, self.gated_human_reviews[exercise_ref])
            results.append(rr)
        return results


    
    def select_balanced_reference_subset(self, count):
        target_results = self.get_references_results()

        positives = [result.exercise_ref for result in target_results if result.value == "SI"]
        negatives = [result.exercise_ref for result in target_results if result.value == "NO"]

        num_pos= count//2
        num_neg = count - num_pos

        random.shuffle(positives)
        random.shuffle(negatives)

        balanced_list = positives[:num_pos] + negatives[:num_neg]
        random.shuffle(balanced_list)

        return balanced_list


    def run_single(self, iteration: int, instructions : str = None, count=None):
        """
        Review all the exercises of the setup, once. 
        """


        #results = self.check_list(self.reviewer, self.ex_registry, self.evaluation_set)
        if count is None:
            references = self.references
        else:
            references = self.select_balanced_reference_subset(count)
        results = self.check_list(references, instructions)


        output_path = f"{OUTPUT_FOLDER}/{self.output_header}-results-{self.timestamp}_{iteration}.csv"


        #results = self.add_labels(results, gated_human_reviews)

        print("Storing results:", output_path)
        self.store_results(output_path, results)

        coincidences = self.count_coincidences(results)    

        print("  coincidences:", coincidences)
        print("  total:", len(references))
        percent = (coincidences / len(references)) * 100
        print(f"  ratio: %.2f" % percent)
        return coincidences, len(references)






if __name__ == "__main__":

    parser = argparse.ArgumentParser(description="Run the autoreview setup.")
    parser.add_argument("-t","--test", action="store_true", help="Enable test mode")
    subparsers = parser.add_subparsers(dest="subcommand")
    sg_prs = subparsers.add_parser("single")
    sg_prs.add_argument("-c","--count", type=int, default=ALL)
    op_prs = subparsers.add_parser("optimize")
    op_prs.add_argument("-c","--count", type=int)
    op_prs.add_argument("-i","--iterations", type=int)
    ec_prs = subparsers.add_parser("exportcbx")

    args = parser.parse_args()

    TEST = args.test

    #path = EXERCISES_PATH
    exercises_path = "data/examples/autorev/classifier/reports/data/exercises/"
    registry = Registry(exercises_path)

    ref_list = "data/examples/round1/rev2-files.txt"

    if args.subcommand == "single":
        setup = CustomSetup(ref_list, OUTPUT_HEADER)
        if args.count:
            setup.run_single(0, count=args.count)
        else:
            setup.run_single(0)
        if type(setup.reviewer.storage) == CSVStorage:
            print("backup:", setup.reviewer.storage.filename)

    elif args.subcommand == "optimize":
        
        setup = CustomSetup(ref_list, OUTPUT_HEADER, args.count)
        
        setup.run(args.iterations)

    elif args.subcommand == "exportcbx":

        setup = CustomSetup(ref_list, OUTPUT_HEADER)
        setup.export("data/autorev/test/wp-cbx-sample1.csv")
