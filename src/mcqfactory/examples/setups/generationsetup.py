"""
Generate baseline for "modular programming" topic.

See `plinexamples/testbaseline.py`.
"""


import random
from mcqfactory.generation.generateexercises import generate_from_slides
from mcqfactory.pipeline.output import MCQWriter
from mcqfactory.pipeline.pipeline import OutputConsumer
from mcqfactory.pipeline.plstorage import CSVStorage
from mcqfactory.examples.pipelines.exercisegenerator import ExerciseGenerator


import os
from mcqfactory.utils.utils import gen_timestamp

# TODO: ?
# class GenerationContext (or GenerationSetup)
# - output
# - slides_path (or list of slides)
# - generator. (e.g. ExerciseGenerator)



BASELINE_PROFILE = {"slides-path":"data/examples/prog-subject/intro/out/",
                    "output-base":"out/general-baseline/",
                    "model":"gpt-3.5-turbo",
                    "pipeline-name": "baseline1"
                    }


MOD_PROG_PROFILE = {"slides-path":"data/examples/select-sildes",
                    "output-base":"out/modul-baseline/",
                    "model":"gpt-4o-mini",
                    "pipeline-name": "exgen-modul1"
                    }


MIXED_PROFILE = {"slides-path":"data/examples/select-sildes",
                    "output-base":"out/testgen-mixed/",
                    "model":"gpt-4o-mini",
                    "pipeline-name": "exgen-mixed1"
                    }

MIXED_PROFILE_2 = {"slides-path":"data/examples/generationsetup/select-mixed",
                    "output-base":"out/exgen-mixed/",
                    "model":"gpt-4o-mini",
                    "pipeline-name": "exgen-mixed1"
                    }


GENERATION_PROFILES = {"baseline": BASELINE_PROFILE,
                        "modular": MOD_PROG_PROFILE,
                        "mixed": MIXED_PROFILE,
                        "mixed2": MIXED_PROFILE_2}

class GenerationSetup:

    def __init__(self, profile):

        tstamp = gen_timestamp()
        self.output_path = os.path.join(profile["output-base"], tstamp)
        os.makedirs(self.output_path)
        storage_filename = os.path.join(self.output_path, "exec_reg.csv")
        self.output = MCQWriter(self.output_path)

        storage = CSVStorage(storage_filename)
        self.exc_gen = ExerciseGenerator(profile["pipeline-name"],storage)
        self.exc_gen.chatbot.set_model(profile["model"])

        #slide_fullpath = os.path.join(profile["slides-path"], filename)


    def process_slide(self, slide_path : str, input_data={}):
        with open(slide_path,"rt") as file_in:
            slide_text = file_in.read()

        _, filename = os.path.split(slide_path)
        source_id = filename

        input_data["source-id"] = source_id
        input_data["slide-text"] = slide_text
        
        #generate_questions_for_slide(filename, smcqg, counter, base_path, filename_pattern)
        self.exc_gen.run(input_data, self.output)        
        #ge.generate_questions_for_slide(source_id, notes,output)


    def generate_from_folder(self, slides_path: str):

        #output = MCQWriter(output_path)

        for filename in os.listdir(slides_path):
            print("slide filename:", filename)
            slide_fullpath = os.path.join(slides_path, filename)
            self.process_slide(slide_fullpath, {"add-default-tags": True})


    def generate_from_list(self, slides_paths : list):

        for path in slides_paths:
            self.process_slide(path)


def generate_full_set_by_name(profile_name:str):
    print("Generating full profile:", profile_name)
    generate_full_set(GENERATION_PROFILES[profile_name]) 

def generate_full_set(profile: dict):

    gsetup = GenerationSetup(profile)
    print("output folder:", gsetup.output_path)

    gsetup.generate_from_folder(profile["slides-path"])


def test_process_slide(slide_path=None,default_tags=True):


    #filename="pm-slide24.txt"
    profile = MOD_PROG_PROFILE

    if not slide_path:
        path = profile["slides-path"]
        filename = random.choice(list(os.listdir(path)))
        slide_path = os.path.join(profile["slides-path"],filename)

    print("slide path:", slide_path)
    gsetup = GenerationSetup(profile)
    gsetup.process_slide(slide_path,input_data={"add-default-tags":True})
    print("output:", gsetup.output_path)


def test_selected_mix1():
    paths = [BASELINE_PROFILE["slides-path"], MOD_PROG_PROFILE["slides-path"]]
    slides = []
    for p in paths:
        filename = random.choice(list(os.listdir(p)))
        print(f"picked: {filename} from {p}")
        slides.append(os.path.join(p,filename))


    gsetup = GenerationSetup(MIXED_PROFILE)
    gsetup.generate_from_list(slides)



if __name__ == "__main__":
    #generate_modp_full_set()
    #test_process_slide(MOD_PROG_PROFILE)
    test_selected_mix1()

