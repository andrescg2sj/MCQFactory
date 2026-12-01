"""
Create a pool of "generating-ideas" from mcqfactory. set of slides.
"""
#TODO: merge common code with `moudlbline.py`


import os
from mcqfactory.pipeline.output import CountFilenameFactory
from mcqfactory.pipeline.pipeline import OutputConsumer, StubChatBot
from mcqfactory.pipeline.plstorage import CSVStorage
from mcqfactory.examples.pipelines.exercisegenerator import ExerciseGenerator
from mcqfactory.experiments.extendedconsumers import PackageConsumer
from mcqfactory.utils.utils import gen_timestamp
from mcqfactory.pipeline.storageutils import PrintStorage


class IdeaGenerator(ExerciseGenerator):
    """
    This class is like a truncated version of ExerciseGenerator.
    """
    def __init__(self, name,storage):
        super().__init__(name, storage=storage)
        self.slide_counter = 0


    def dispatch_points(self, points, input_data, output):

        source_id = input_data["source-id"]

        register = "%s.%d" % (source_id, self.slide_counter)

        metadata = {"source-slide": source_id, "slide_counter": self.slide_counter,
                    "pipeline": self.name, "register": register,
                    "src_path": input_data["src_path"]}
        self.slide_counter += 1

        #store ideas.
        output.consume(points, metadata)


    
    def run(self, input_data, output: OutputConsumer):
        """
        run is overriden, to only generate ideas

        """

        #self.generate_questions_from_slide(input_data["source-id"], input_data["slide-text"],output)

        points = self.generate_main_points(input_data["slide-text"])

        self.dispatch_points(points, input_data, output)



SLIDES_PATH = "data/examples/select-sildes"
OUTPUT_BASE = "out/modul-baseline/"

PIPELINE_NAME = "exgen-modul1"



def test_pipeline():

    
    

    chatbot = StubChatBot()


    #exreg_filename = f"out/{name}-{gen_timestamp()}.csv"
    #storage = CSVStorage((exreg_filename)
    storage = PrintStorage()
    egmod = IdeaGenerator("test-pipeline",storage)
    egmod.set_chatbot(chatbot)

    fname_ft = CountFilenameFactory("out/raw-.json")
    consumer = PackageConsumer(filename_factory=fname_ft)
    #consumer = PackageConsumer()
    input_data = {"source-id": "nofile.txt", "slide-text": "Modular programming", 
                  "src_path": "path/to/nofile.txt"}
    egmod.run(input_data, consumer)



def process_slide(slide_path : str, output: OutputConsumer, ge : IdeaGenerator):
    with open(slide_path,"rt") as file_in:
        slide_text = file_in.read()

    _, filename = os.path.split(slide_path)
    source_id = filename

    #generate_questions_for_slide(filename, smcqg, counter, base_path, filename_pattern)
    input_data = {"source-id": source_id, "slide-text": slide_text, 
                  "src_path": slide_path}
    ge.run(input_data, output)        
    #ge.generate_questions_for_slide(source_id, notes,output)


def generate_full_set(slides_path: str, output_path: str,  ge: IdeaGenerator):


    fname_ft = CountFilenameFactory(os.path.join(output_path, "raw.json"))

    output = PackageConsumer(filename_factory=fname_ft)

    for filename in os.listdir(slides_path):
        slide_fullpath = os.path.join(slides_path, filename)
        print("processing:", slide_fullpath)
        process_slide(slide_fullpath, output, ge)

def generate_modp_genidea_pools():


    tstamp = gen_timestamp()
    output_path = os.path.join(OUTPUT_BASE, tstamp)
    os.makedirs(output_path, exist_ok=True)
    storage_filename = os.path.join(output_path, "exec_reg.csv")

    storage = CSVStorage(storage_filename)
    ge = IdeaGenerator(PIPELINE_NAME,storage)
    ge.chatbot.set_model("gpt-4o-mini")

    generate_full_set(SLIDES_PATH, output_path, ge)


def test_process_slide():
    filename = "pm-slide20.txt"

    tstamp = gen_timestamp()
    output_path = os.path.join(OUTPUT_BASE, tstamp)
    os.makedirs(output_path)
    storage_filename = os.path.join(output_path, "exec_reg.csv")

    storage = CSVStorage(storage_filename)
    ge = IdeaGenerator(PIPELINE_NAME,storage)
    ge.chatbot.set_model("gpt-4o-mini")

    slide_fullpath = os.path.join(SLIDES_PATH, filename)
    
    output = PackageConsumer(filename = "out/test-slide17.json")
  
    process_slide(slide_fullpath, output, ge)


if __name__ == "__main__":

    #generate_single_slide("")
    generate_modp_genidea_pools()

    #test_process_slide()
    #test_pipeline()
