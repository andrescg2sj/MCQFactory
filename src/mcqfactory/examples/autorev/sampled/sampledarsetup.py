# -*- coding: utf-8 -*-
"""

See `docs/AutoReviewer.md` for more information about this module.

See also: sautoreviewsetup.py
"""

import csv
from mcqfactory.pipeline.plstorage import CSVStorage
from mcqfactory.examples.autorev.sampled.sampledar import SampledAnswerEvaluator
from mcqfactory.examples.autorev.setuputils import store_results
from mcqfactory.examples.autorev.sampled.testar import TestAnswerEvaluator
from mcqfactory.examples.autorev.setuputils import evaluation_gate
from mcqfactory.utils.text.basic import load_list
from mcqfactory.postproc.statanalysis import load_simple_checkbox_results
from mcqfactory.questions.question import single_answer_from_labeled_options
from mcqfactory.registry.registry import Registry
from mcqfactory.utils.utils import gen_timestamp
import argparse

TEST = False


OUTPUT_HEADER = "ans-eval2"
EXERCISES_PATH = "data/examples/autorev/classifier/reports/data/exercises/"

REVIEW_CHECKBOX_RESULTS = "data/examples/round1/checkboxes_2.csv"

class Setup:

    def __init__(self, ref_list_filename, training_set_size, header=OUTPUT_HEADER):
        self.ex_registry = Registry(EXERCISES_PATH)

        self.output_header = header


        self.timestamp = gen_timestamp()

        cstg = CSVStorage(f"out/autorev/{self.output_header}-backup-{self.timestamp}.csv")

        if TEST:        
            self.reviewer = TestAnswerEvaluator(f"{self.output_header}-4om", cstg)
        else:
            self.reviewer = SampledAnswerEvaluator(f"{self.output_header}-4om", cstg)
        self.reviewer.chatbot.set_model("gpt-4o-mini")

        self.references = load_list(ref_list_filename)
        self.human_reviews = load_simple_checkbox_results(REVIEW_CHECKBOX_RESULTS, "wrong-proposed")

        #training_set_size = 5
        self.training_set = self.references[:training_set_size]
        self.evaluation_set = self.references[training_set_size:]


        examples = []
        for ex_ref in self.training_set:
            #load example
            example = self.load_example(ex_ref)
            examples.append(example) 

        self.examples_str = format_examples(examples)


    def check_proposed_answer(self, ex_ref):
        """
        check_proposed_answer: check the proposed answer of an exercise
        input: ex_ref: reference (path) to the exercise
        output: evaluation of the correctness of the exercise (SI/NO)
        """
        #load exercise
        exercise = self.ex_registry.load_exercise(ex_ref)
        sa_exercise = single_answer_from_labeled_options(exercise["options"])
        
        #errors_detected = results_count(self.results[ex_ref])
        #review_result = "SI" if errors_detected > 0 else "NO"
        return self.reviewer.review(exercise, {"examples":self.examples_str})
        #return check_answer_ex(self.reviewer, exercise["question"], 
        #                       sa_exercise["answer"], {"examples":self.examples_str})
    

    def check_list(self, refs_lst):
        """
        check_list: check a list of exercises
        input: list of references (paths) to exercises
        output: list of dictionaries with the following keys
            - ref: reference (path) to the exercise
            - result: result of the evaluation (SI/NO)
        """
        results = []
        for ex_ref in refs_lst:
            print("ref:", ex_ref)
            result = self.check_proposed_answer(ex_ref)
            print("result:", result)
            results.append({"ref": ex_ref, "result": result})

        return results
         
    @staticmethod
    def results_as_dict(results):
        """
        results_as_dict: convert the results to a dictionary
        input: results: list of dictionaries with the following keys
            - ref: reference (path) to the exercise
            - result: result of the evaluation (SI/NO)
        output: dictionary that associates the references (paths) to the exercises with the values of the evaluation (SI/NO)
        """
        results_dict = {}
        for result in results:
            ref_path = result["ref"]
            results_dict[ref_path] = result["result"]
        return results_dict


    def store_results(self, filename, results):
        with open(filename, "wt") as file_out:
            csvwriter = csv.writer(file_out)
            headers = list(results[0].keys())
            csvwriter.writerow(headers)
            for register in results:
                row = [register[param] for param in headers]
                csvwriter.writerow(row)
            pass

    @staticmethod
    def add_labels(results, labels):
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
            ref_path = results[i]["ref"]
            results[i]["label"] = labels[ref_path]
        return results


    def run(self):


        #results = self.check_list(self.reviewer, self.ex_registry, self.evaluation_set)
        results = self.check_list(self.evaluation_set)

        output_path = f"out/autorev/{self.output_header}-results-{self.timestamp}.csv"

        gated_human_reviews = dict([(key, evaluation_gate(value)) for key, value in self.human_reviews.items() if key in self.evaluation_set])

        results = self.add_labels(results, gated_human_reviews)
        print("Storing results:", output_path)
        self.store_results(output_path, results)

        results_dict = self.results_as_dict(results)
        #TODO: check answers
        print("Checking answers...")
        coincidences = 0
        for ref_path in self.evaluation_set:
            result = results_dict[ref_path]
            human_eval = evaluation_gate(self.human_reviews[ref_path])
            #print(f"{result} {human_eval}, ref:", ref_path)
            if result == human_eval:
                coincidences += 1
        
        print("coincidences:", coincidences)
        print("total:", len(self.evaluation_set))






    def load_example(self, exc_ref):
        """
        load_example: load example from the registry
        input: exc_ref: reference (path) to the exercise
        output: dictionary with the following keys
            - question: question
            - answer: answer
            - result: result of the evaluation (SI/NO)
        """
        exercise = self.ex_registry.load_exercise(exc_ref)
        sa_exercise = single_answer_from_labeled_options(exercise["options"])
        
        errors_detected = self.human_reviews[exc_ref]
        review_result = evaluation_gate(errors_detected) 

        return {"question": exercise["question"], "answer": sa_exercise["answer"], "result": review_result}



def format_examples(examples):
    """
    format_examples: format examples for the prompt
    input: examples: list of dictionaries with the following keys:  
        - question: question
        - answer: answer
        - result: result of the evaluation (SI/NO)

    """
    example_format = """
    PREGUNTA: 
    {question}
    RESUPUESTA: {answer}
    EVALUACIÓN: {result}
    """

    examples_str = ""
    for example in examples:
        question = example["question"]
        answer = example["answer"]
        result = example["result"]
        examples_str += example_format.format(question=question, answer=answer, result=result)
    return examples_str





if __name__ == "__main__":

    parser = argparse.ArgumentParser(description="Run the autoreview setup.")
    parser.add_argument("-s","--training_set_size", type=int, default=0, help="Size of the training set (default: 5)")
    parser.add_argument("-t","--test", action="store_true", help="Enable test mode")

    args = parser.parse_args()

    TEST = args.test
    training_set_size = args.training_set_size

    #path = EXERCISES_PATH
    exercises_path = "data/examples/autorev/classifier/reports/data/exercises/"
    registry = Registry(exercises_path)

    ref_list = "data/examples/round1/rev2-files.txt"

    header =  OUTPUT_HEADER       
    if TEST:
        header += "-test"

    setup = Setup(ref_list, training_set_size, header)

    setup.run()
