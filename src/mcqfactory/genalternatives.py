import json
import os
from mcqfactory.exercises.organize import load_exercises_as_dict
from mcqfactory.generation.alternatives import MODIFY_2, SOLVING_PROMPT, add_comments, create_prompt_with_statement,improve_exercise, example_modify_raw_exercise, improve_from_id, load_genlog, test_modify_exercise
from mcqfactory.generation.config import SYSTEM_ROLE
from mcqfactory.generation.llmgen import BUGenerator, ChatBot

from datetime import datetime

from mcqfactory.postproc.processlabels import LabelsManager
from mcqfactory.postproc.resources import ERROR_EXERCISES
from mcqfactory.postproc.resources import POST_EXERCISES_PATH
from mcqfactory.questions.questiongen import format_html_exercise
from mcqfactory.egistry.registry import Registry, build_optimized_raw_content
from mcqfactory.utils import gen_timestamp
from mcqfactory.exercises.old import parse_id, search_exercise


def stub_improve():
    return "Esto es un ejercicio mejorado"

    #def get_comments()

class Optimizer(BUGenerator):

    

    def __init__(self, labels_mgr=None, store=None):
        super().__init__(store=store)
        self.registry = Registry(POST_EXERCISES_PATH)
        self.labels_mgr = labels_mgr
        if not labels_mgr: 
            self.labels_mgr = LabelsManager()
        self.descriptor = "mcq-server.genalternatives.py"

    def store_raw_content(self, content,filename=None, date=None):
        if not filename:
            filename = "out/raw-%s.json" % gen_timestamp(date) 
        with open(filename, "wt") as file_out:
            json.dump(content, file_out)


    #See generation.alternatives
    def gen_solving_instructions(self, comments):
        prompt = add_comments(SOLVING_PROMPT, comments)

        return self.request(prompt)


    #See generation.alternatives
    def improve_exercise(self, exercise,comments,execute=False):
        solver = self.gen_solving_instructions(comments)

        prompt = MODIFY_2.format(**{"instructions": solver, "example": exercise["question"]})

        #print(prompt)
        answer = None
        if execute:
            answer = self.request(prompt)
        return answer


    def improve_exercise_by_path(self,path,out_filename=None):
        """
        Generates a new exercise, by using the comments from mcqfactory.ll reviewers.
        """
        exercise = self.registry.load_exercise(path)

        #TODO: Remove 'id' depedency.
        #- Search by exercise's path? 
        ex_id = parse_id(path)
        #comments = get_comments(id_ex, self.users_info)
        comments = self.labels_mgr.get_comments_by_id(ex_id)

        new_exercise = self.improve_exercise(exercise, comments, execute=True)
        #new_exercise = stub_improve()
        optimizer = self.descriptor + "/" + __name__
        date = datetime.now()
        content = build_optimized_raw_content(new_exercise, optimizer, path, date.isoformat())
        
        self.store_raw_content(content,filename=out_filename,date=date)
        

    def optimize_prompt(self, exercise_id):

        #TODO: abstract this into a class?
        #retrieve generator prompt by id (from mcqfactory.enlog ...)
        genlog = load_genlog(exercise_id)

        #- What should the parameter be? exercise_id? 
        #-
        ex_gen_prompt = genlog["prompt"]
        comments = self.labels_mgr.get_comments_by_id(exercise_id)
        new_prompt = create_prompt_with_statement(ex_gen_prompt, comments)
        #TODO: new_prompt += FORM_INSTRUCTIONS (?)
        new_exercise = "" # TODO
        #new_exercise = test_request(new_prompt)
        optimizer = self.descriptor + "/" + __name__
        path = search_exercise(exercise_id)
        date = datetime.now()

        content = build_optimized_raw_content(new_exercise, optimizer, path, date.isoformat())

        self.store_raw_content(content)

def test_prepare_alternative():
    prepare_alternative("286")

def prepare_alternative(id_ex):

    chatbot = ChatBot(system_role=SYSTEM_ROLE)

    exercises = load_exercises_as_dict()
    exercise = exercises[id_ex]

    prompt = """Considera el siguiente ejercicio de programación. Confírmame si entiendes lo que es:
    
    """ + exercise["question"]
    print(prompt)
    answer = chatbot.ask(prompt)
    print("answer1:",answer)

    prompt2 = """Estas son las opciones que se dan con el ejercicio. ¿Cuántas opciones hay?: 

    """
    for opt in exercise["options"]:
        prompt2 += "- " + opt["text"] + "\n"

    print("="*20)
    print(prompt2)
    answer = chatbot.ask(prompt2)
    print("-"*20)
    print("answer2:",answer)

    with open(f"out/test-ex{id_ex}.json","wt") as file_out:
        chatbot.dump_messages(file_out)


def test_alternative():

    chatbot = ChatBot(system_role=SYSTEM_ROLE)

    with open("out/test-ex286.json","rt") as file_in:
        chatbot.load_messages(file_in)


    prompt3 = """Reescribe las opciones, teniendo en cuenta las siguientes instrucciones:
    
    En el enunciado hay dos espacios para rellenar. En cada opción, debe haber propuestas separadas para cada espacio."""

    print("="*20)
    print(prompt3)
    answer = chatbot.ask(prompt3)
    print("-"*20)
    print("answer2:", answer)


##Category 3
CAT3_IDS = ['485', '619', '76', '286', '5', '187', '247', '137', '71', '55']



def test_improve_and_store():
    ex_id ="5"
    reg = Registry(POST_EXERCISES_PATH) 
    precursor = search_exercise(ex_id,reg)
    #TODO: use paths instead of ID's.
    #answer = improve_from_id(ex_id,execute=True)
    
    #Optimizer.improve_exercise(...)




def test_optimizer1():
    opt = Optimizer()

    #FIXME: deprecated use of API
    opt.improve_exercise("slide10/exercise10.json")



def generate_synthetic_improvements():
    """
    error_exercises es la lista de ejercicios en que se observaron errores por más de una revisión.
    
    """

    optimizer_log = "out/opt-gsi-%s.csv" % gen_timestamp()
    opt = Optimizer(store=optimizer_log)
    reg = Registry(POST_EXERCISES_PATH)
    for ex_id in ERROR_EXERCISES[1:]:
        #ALL: all reviewers that labelled this exercise
        filename_out = f"out/synt/ex{ex_id}-rALL.json"
        path = search_exercise(ex_id,reg)
        print("id:%s path:%s"%(ex_id,path))
        print("       out:%s"%filename_out)
        opt.improve_exercise_by_path(path,out_filename=filename_out)


if __name__ == "__main__":
    #example_modify_raw_exercise("236",execute=True)
    #test_modify_exercise_from_id("236",execute=True)

    #improve_exercise_from_id("236")

    
    #test_registry()
    
    #file = search_exercise("5")
    #print(file)


    #test_optimizer1()

    generate_synthetic_improvements()
    #export_exercises()

    #prepare_alternative()0
    #test_alternative()
    pass
