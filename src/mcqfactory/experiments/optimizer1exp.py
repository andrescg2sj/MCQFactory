
import argparse
import json
import os
import sys
from mcqfactory.network.client import UserConnection
from mcqfactory.pipeline.plstorage import CSVStorage, Storage
from mcqfactory.experiments.extendedconsumers import PackageConsumer
from mcqfactory.resources.digest import ExperimentSetDigest
from mcqfactory.experiments.upload import upload_all
from mcqfactory.postproc.processlabels import LabelsManager
from mcqfactory.pipeline.pipeline import OutputConsumer, Pipeline
from mcqfactory.experiments.pipelines.optimizer1 import Optimizer1
from mcqfactory.postproc.resources import ERROR_EXERCISES, POST_EXERCISES_PATH
from mcqfactory.registry.registry import Registry
from mcqfactory.exercises.old import parse_id, search_exercise
from mcqfactory.utils import gen_timestamp
from mcqfactory.utils.userprofiles import load_user_profile


PROFILE_PATH = "" #See devel repo
DEFAULT_PORT = "8080"

class StubPipeline(Pipeline):

    def log_input_data(self, data):
        
        for key in data:
            print(key)
            print("  ", data[key])


    def run(self, input_data : dict, output: OutputConsumer, metadata=dict()):
        print("input:")
        self.log_input_data(input_data)
        metadata = metadata.copy()
        #metadata = {"input": input_data,"pipeline":"stub", "register":"r1", "src_path":"src"}
        output.consume("output", metadata)
        pass

class LocalExperiment:

    def __init__(self, input_data : dict, exec_reg_filename, out_filename):
        self.out_filename = out_filename
        self.exec_reg_filename = exec_reg_filename
        #self.storage = storage
        self.input_data = input_data 
        self.experiment_tstamp = None 


    def run(self):
        """
        To be overriden.
        Run the experiment.
        """
        self.experiment_tstamp = gen_timestamp()
        pass

class ExperimentContext:

    def __init__(self, exercises_path):
        self.registry = Registry(exercises_path)
        self.label_mgr = LabelsManager()

    def load_exercise(self, path):
        return self.registry.load_exercise(path)

    def get_comments_by_exercise_path(self, exc_path):
        ex_id = parse_id(exc_path)
        return self.get_comments_by_id(ex_id)

    
    def get_comments_by_id(self, ex_id):
        return self.label_mgr.get_comments_by_id(ex_id)
                     

class ImproveExerciseExp(LocalExperiment):

    def __init__(self, src_path, context : ExperimentContext, exec_reg_filename, out_filename):
        super().__init__({"src_path":src_path}, exec_reg_filename, out_filename)
        #self.registry = Registry(EXERCISES_PATH)
        self.context = context
        self.consumer = PackageConsumer()
        self.src_path = src_path
        storage = CSVStorage(self.exec_reg_filename)
        self.opt = Optimizer1("optimizer1",storage)


    def improve_exercise(self):
        """
        Generates a new exercise, by using the comments from mcqfactory.ll reviewers.
        """
        #exercise = self.registry.load_exercise(self.src_path)
        exercise = self.context.load_exercise(self.src_path)

        #TODO: Remove 'id' depedency.
        #- Search by exercise's path? 

        #comments = labels_mgr.get_comments_by_id(ex_id)
        #comments = self.input_data["comments"]
        comments = self.context.get_comments_by_exercise_path(self.src_path)

        #new_exercise = opt.improve_exercise(exercise, comments, execute=True)
        data = {"exercise":exercise, "comments":comments}
        metadata = {"src_path":self.src_path, "pipeline":self.opt.name, "register": gen_timestamp()}
        metadata["out_filename"] = self.out_filename
        self.opt.run(data, self.consumer,metadata)


    def run(self):
        super().run()
        #self.improve_exercise_by_path(self.src_path)
        self.improve_exercise()



# see genalternatives.py
def generate_synthetic_improvements():
    """
    error_exercises es la lista de ejercicios en que se observaron errores por más de una revisión.
    
    """

    #opt = Optimizer(store=optimizer_log)
    #sto = CSVStorage(optimizer_log)
    #opt = Optimizer1("optimizer1", storage = sto)
    context = ExperimentContext(POST_EXERCISES_PATH)
    #registry = Registry(EXERCISES_PATH)
    labels_mgr = LabelsManager()

    #files = []
    digest = ExperimentSetDigest()
    
    tstamp = gen_timestamp()
    tgt_folder = os.path.join("out/", tstamp)


    print("folder:", os.path.join(os.getcwd(), tgt_folder))
    if not os.path.isdir(tgt_folder):
        os.mkdir(tgt_folder)       
    for ex_id in ERROR_EXERCISES:
        #ALL: all reviewers that labelled this exercise

        filename_out = os.path.join(tgt_folder, f"ex{ex_id}-rALL.json")
        optimizer_log = os.path.join(tgt_folder, f"opt-gsi{ex_id}.csv")
        
        #files.append({"register":optimizer_log, "result": filename_out})
        digest.add_register(optimizer_log, filename_out)

        path = search_exercise(ex_id,context.registry)
        print("id:%s path:%s"%(ex_id,path))
        print("       out:%s"%filename_out)
        exp = ImproveExerciseExp(path, context, optimizer_log, filename_out)
        exp.run()

    #TODO: move this functionality to local experiment?
    print("Experiment finished. (initial tstamp: %s) "% tstamp)

    digest.write(tgt_folder)





    
def test_optimizer_and_upload():
    #opt = Optimizer()

    tstamp = gen_timestamp()
    exec_reg = f"out/pipeline-{tstamp}.csv"
    filename_out = f"out/raw-{tstamp}.json"

    exp = ImproveExerciseExp("slide10/exercise10.json", exec_reg, filename_out)
    exp.run()

    test_user = ""
    test_pass = ""

    conn = UserConnection(test_user,test_pass)

    conn.upload_execution_register(exec_reg)
    conn.upload_result(exp.out_filename)

def assign_tasks(username, digest_filename, connection):
    with open(digest_filename, "rt") as file_in:
        files = json.load(file_in)
    
    for reg in files:
        filename_out = reg["result"]
        _, filename = os.path.split(filename_out)
        vir_folder = "andres/_noname"
        vr_path = os.path.join(vir_folder, filename)
        
        connection.assign_task(vr_path, username, "basic_form")

    
if __name__ == "__main__":

    parser = argparse.ArgumentParser(prog='optexp')
    subparsers = parser.add_subparsers(help='subcommand help', dest="subcommand")
    parser_g = subparsers.add_parser('generate', help='raw help')
    parser_u = subparsers.add_parser('upload', help='raw help')
    parser_u.add_argument('filename', help='text help')
    parser_u.add_argument('-d', '--domain', help='domain help', default="localhost")
    parser_u.add_argument('-p', '--port', help='port help', default=DEFAULT_PORT)
    parser_t = subparsers.add_parser('tasks', help='raw help')
    parser_t.add_argument('username', help='username help')
    parser_t.add_argument('filename', help='text help')
    parser_t.add_argument('-d', '--domain', help='domain help', default="localhost")
    parser_t.add_argument('-p', '--port', help='port help', default=DEFAULT_PORT)
    
    args = parser.parse_args()


                         
    if args.subcommand == "generate":
        generate_synthetic_improvements()
    elif args.subcommand == "upload":
        print("filename:", args.filename)
        port_num = int(args.port)
        profile = load_user_profile(PROFILE_PATH)
        connection = UserConnection(profile["username"],profile["password"], args.domain, port_num)
        digest = ExperimentSetDigest.load(args.filename)
        upload_all(digest, connection)
    elif args.subcommand == "tasks":
        port_num = int(args.port)
        profile = load_user_profile(PROFILE_PATH)
        connection = UserConnection(profile["username"],profile["password"], args.domain, port_num)
        assign_tasks(args.username, args.filename, connection)
        pass

        
