
# TODO:
# - [ ] Question types in XML configuration file?
# - [ ] merge create_exercise_run() and create_exercise_run_expand()?

import argparse
import os
import random
import re

from mcqfactory.exercises.types import QUESTION_TYPES
from mcqfactory.experiments.pipelines.exercisegeneratorchain import ExerciseGeneratorChain
from mcqfactory.pipeline.pipeline import NullConsumer, StubChatBot
from mcqfactory.pipeline.plstorage import CSVStorage
from mcqfactory.experiments.content import load_ideas
from mcqfactory.experiments.pipelines.plineconf import DOC_PLINE_CONFIG_1, load_plineconfs
from mcqfactory.experiments.utils import gen_tstamp_folder, get_output_folder
from mcqfactory.experiments.pipelines.exercisegeneratorext import ExerciseGeneratorExtended
from mcqfactory.experiments.extendedconsumers import MalformedQuestionError, PackageConsumer
from mcqfactory.experiments.openideasetup import TOPICS_PATH
from mcqfactory.resources.digest import ExperimentSetDigest
from enum import Enum

from mcqfactory.resources.digest import DigestRegister
from mcqfactory.utils.text.basic import separator, left_truncate
from mcqfactory.utils.utils import gen_timestamp

import mcqfactory.llm.gptr_config

class QTypeMode(Enum):
    OFF = 0
    ALTERNATE = 1
    EXPAND = 2

def generate_exercise(input_data: dict, register :  DigestRegister, pline_conf: dict, test_mode = False):
    """
    
    input_data = {"exercise-id": ex_id, #number (or string?)
            "gen-ex-template": prompt_template,
            "prompt-parameters": params,
            "register-info":f"q_type_i={q_i}"} #optional:doc=path

    pline_conf: {"prompt": ..., "name": ...}

    """    


    name = pline_conf["name"]
    storage = CSVStorage(register.exec_reg_filename)

    if "chain" in pline_conf:
        eg = ExerciseGeneratorChain(name,storage, pline_conf)
    else:
        eg = ExerciseGeneratorExtended(name,storage, pline_conf)
    if test_mode:
        chatbot = StubChatBot()
        eg.set_chatbot(chatbot)
        print("TEST MODE: using StubChatBot")
    consumer = PackageConsumer(filename=register.result_filename)
    try:
        input_data["ensure-options"] = True
        input_data["options-number"] = 4

        eg.run(input_data, consumer)
    except MalformedQuestionError as e:
        print(str(e))


#TODO
class DatasetGenerator:

    def __init__(self):
        pass

    def generate(self):
        pass

    def get_digest(self):
        pass


class DatasetPart:

    def __init__(self, pline_conf, count: int = -1, prompt_params: dict = {}, test_mode= False):
        self.pline_conf = pline_conf
        self.count = count #number of exercises to generate
        self.prompt_params = prompt_params
        self.test_mode = test_mode
    

def create_register(name, number, tgt_folder):
    exreg_filename = os.path.join(tgt_folder, f"execreg-{name}-{number}.csv")
    result_filename = os.path.join(tgt_folder, f"result-{name}-{number}.json")
    #exreg_filename = f"execreg-{name}-{number}.csv"
    #result_filename =  f"result-{name}-{number}.json"
    return DigestRegister(exreg_filename, result_filename)


def process_idea_qtype(idea : str,  part:DatasetPart, num, q_i : int, q_type : str):
    """
    Generate an exercise for the given idea and question type.
    """
    print(f"q_type: '{q_type}'")
    input_data = process_idea_general(idea, part, num, q_type)

    print("model_id:", q_i)

    input_data["register-info"] += f"q_type_i={q_i};"
    if "doc_path" in part.prompt_params:
        input_data["register-info"] += "doc=" + left_truncate(part.prompt_params["doc_path"])+";"
    return input_data
    #generate_exercise(input_data, register, part.pline_conf)

def input_data_template(exercise_id, part : DatasetPart):
    if "chain" in part.pline_conf:
        return ExerciseGeneratorChain.input_data_template(exercise_id, 
                                                            part.prompt_params)
    else:
        return ExerciseGeneratorExtended.input_data_template(exercise_id, 
                                                            part.pline_conf["prompt"], 
                                                            part.prompt_params)



#TODO: merge with process_idea_qtype()
def process_idea_general(idea : str, part : DatasetPart, num, question_type=""):
    """
    Generate an exercise for the given idea, without specifying question type.
    """
    part.prompt_params["idea"] = idea

    part.prompt_params["question_type"] = question_type
    print(f"question type: {part.prompt_params["question_type"]}")

    ex_id = str(num)
    input_data = input_data_template(ex_id, part)


    if "doc_path" in part.prompt_params:
        input_data["register-info"] += "doc=" + left_truncate(part.prompt_params["doc_path"])+";"
    return input_data
    #generate_exercise(input_data, register, part.pline_conf)    


def set_default_parameters(pline_conf_params : dict, dst : dict, skip = []):
    for param_name in pline_conf_params:
        if not param_name in skip:
            default_value = list(pline_conf_params[param_name].values())[0]
            dst[param_name] = default_value



#TODO: merge with generate_exercise_run()?
# What does 'expand' refer to?
def generate_exercise_run_expand(part: DatasetPart, digest:ExperimentSetDigest, idea_set, tgt_folder):
    """
    'expand' means generating all combinations of ideas and question types.
    """


    #if part.count > 0:
    random.shuffle(idea_set)
    #    ideas = idea_set[:part.count]
    #else:
    #    ideas = idea_set


    
    question_types = QUESTION_TYPES #default / legacy

    if "parameters" in part.pline_conf and "question_type" in part.pline_conf["parameters"]:
        qtypes_dict = part.pline_conf["parameters"]["question_type"]
        question_types = list(qtypes_dict.values())



    for idea in idea_set:

        for q_i, q_type in enumerate(question_types):

            num = digest.count_registers()
            if num >= part.count:
                return
            
            print("num execise:", num)
            print("idea:", idea)



            register = create_register(part.pline_conf["name"], num, tgt_folder)
            digest.add_register(register=register.without_paths())
            input_data = process_idea_qtype(idea, part, num, q_i, q_type)
            
            set_default_parameters(part.pline_conf["parameters"], input_data["prompt-parameters"], skip = ["question_type"])
            generate_exercise(input_data, register, part.pline_conf, part.test_mode)    
            print(separator())





def generate_exercise_run(part: DatasetPart, digest:ExperimentSetDigest, idea_list : list[str], tgt_folder : str, types=False):
    """
    Generate exercises for a set of ideas, without specifying question types.
    """

    if part.count > 0:
        random.shuffle(idea_list)
        ideas = idea_list[:part.count]
    else:
        ideas = idea_list


    question_types = QUESTION_TYPES #default / legacy

    if "parameters" in part.pline_conf and "question_type" in part.pline_conf["parameters"]:
        qtypes_dict = part.pline_conf["parameters"]["question_type"]
        question_types = list(qtypes_dict.values())


    for idea in ideas:
        num = digest.count_registers()
        #TODO: Can we safely use process_idea() here?

        print("num execise:", num)
        print("idea:", idea)

        register = create_register(part.pline_conf["name"], num, tgt_folder)
        digest.add_register(register=register)
        if types:
            #before
            qst_type_id = num % len(question_types)
            print("qst_type_id:", qst_type_id)
            input_data = process_idea_qtype(idea, part, num, qst_type_id, question_types[qst_type_id])

        else:
            input_data = process_idea_general(idea, part, num)

        set_default_parameters(part.pline_conf["parameters"], input_data["prompt-parameters"], skip = ["question_type"])

        generate_exercise(input_data, register, part.pline_conf, part.test_mode)    
 
        print(separator())



def create_dataset(part : DatasetPart, mode : QTypeMode, type_offset=0):
    #pline_conf = DOC_PLINE_CONFIG_1
    ideas_filename_csv = TOPICS_PATH
    #print("document:", doc_path)

    tstamp = gen_timestamp()
    digest = ExperimentSetDigest(tstamp)
    tgt_folder = get_output_folder(tstamp)

    if "content" in part.pline_conf:
        idea_set = part.pline_conf["content"]
    else:
        ideas_filename_csv = TOPICS_PATH
        idea_set = list(load_ideas(ideas_filename_csv))

    if mode == QTypeMode.OFF:
        generate_exercise_run(part, digest, idea_set, tgt_folder, False)
    elif mode == QTypeMode.ALTERNATE:
        print("Creating dataset, alternating question types.")
        generate_exercise_run(part, digest, idea_set, tgt_folder, True)
    elif mode == QTypeMode.EXPAND:
        generate_exercise_run_expand(part, digest, idea_set, tgt_folder)
    
    digest.write(tgt_folder)


def create_combined_dataset(parts : list, types=False):

#def create_combined_dataset(parts : list, types=False):
    #pline_conf = DOC_PLINE_CONFIG_1


    tstamp = gen_timestamp()
    digest = ExperimentSetDigest(tstamp)
    tgt_folder = get_output_folder(tstamp)

    if "content" in parts.pline_conf:
        idea_set = parts.pline_conf["content"]
    else:
        ideas_filename_csv = TOPICS_PATH
        idea_set = list(load_ideas(ideas_filename_csv))


    for part in parts:
        generate_exercise_run(part, digest, idea_set, tgt_folder, types)
    digest.write(tgt_folder)


F_STRING_PATTERN = r"{[A-Za-z_][A-Za-z0-9_]*}"
matcher = re.compile(F_STRING_PATTERN)

def get_keys(format_string):
    match = matcher.findall(format_string)
    print("match:", match)


def main():

    parser = argparse.ArgumentParser(prog='docgensetup')
    parser.add_argument("-t","--test", action="store_true")
    subparsers = parser.add_subparsers(help='subcommand help', dest="subcommand")
    parser_s = subparsers.add_parser('file', help='single help')
    parser_s.add_argument("filenamein")
    parser_s.add_argument("-l","--limit", type=int, default=-1)

    parser_c = subparsers.add_parser('preset', help='list help')
    parser_c.add_argument("name")
    parser_c.add_argument("-l","--limit", type=int, default=-1)
    parser_c.add_argument("-t","--types", action="store_true")
    parser_e = subparsers.add_parser('expand', help='Create a dataset for the given number of ideas, expanding each idea for each question type.')
    parser_e.add_argument("-l","--limit", type=int, default=-1)
    parser_e.add_argument("-p","--pipeline",  default="egmod-dif1")
    parser_a = subparsers.add_parser('alternate', help='Create a dataset with the given number of ideas, alternating question types.')
    parser_a.add_argument("-l","--limit", type=int, default=-1)
    parser_a.add_argument("-p","--pipeline",  default="egmod-dif1")
    #parser_a.add_argument("-o","--type-offset", type=int, default=0, help="Question type index offset")

    # Ejercicios Prog I/2023-4/examenes y ejercicios
    presets = {"parking": "data/examples/docgensetup/ejercicios/text/ejercicio-parking.txt",
               "datos": "data/examples/docgensetup/ejercicios/text/ejercicios-datos/all-slides.txt",
               "full": "data/examples/docgensetup/ejercicios/text/full-context.txt"}


    try:
        pline_dict = load_plineconfs()
    except Exception as e:
        print("Failed to load configuration files:", str(e))
        return


    args = parser.parse_args()

    if args.subcommand == "file":
        # files to CSV
        with open(args.filename, "rt") as file_in:
            example_doc = file_in.read()

        params = {"example": example_doc, "doc_path": args.filename}
        part = DatasetPart(pline_conf=DOC_PLINE_CONFIG_1, count=args.limit, prompt_params=params, test_mode = args.test)
        create_dataset(part, args.filename)
    elif args.subcommand == "preset":
        with open(args.filename, "rt") as file_in:
            example_doc = file_in.read()

        params = {"example": example_doc, "doc_path": args.filename}
        part = DatasetPart(pline_conf=DOC_PLINE_CONFIG_1, count=args.limit, prompt_params = params, test_mode = args.test)
        create_dataset(part, types=args.types)

    elif args.subcommand == "expand":
        pline_conf = pline_dict[args.pipeline]
        part = DatasetPart(pline_conf=pline_conf, count=args.limit, prompt_params = {}, test_mode = args.test)

        create_dataset(part, mode=QTypeMode.EXPAND)
    elif args.subcommand == "alternate":
        if not args.pipeline in pline_dict:
            print(f"Pipeline '{args.pipeline}' not found.")
            print("Available pipelines:", list(pline_dict.keys()))
            return
        pline_conf = pline_dict[args.pipeline]
        part = DatasetPart(pline_conf=pline_conf, count=args.limit, prompt_params = {}, test_mode = args.test)

        create_dataset(part, mode=QTypeMode.ALTERNATE)
    pass

if __name__ == "__main__":
    if not os.path.exists("out/"):
        os.mkdir("out")

    main()
