from mcqfactory.pipeline.pipeline import OutputConsumer
from mcqfactory.exercises.contentformat import build_exercise_register_ex, build_optimized_raw_content
from mcqfactory.exercises.types import SingleAnswerMCQ
from mcqfactory.generation.textprocess import build_question
from mcqfactory.pipeline.output import FilenameFactory, CountFilenameFactory
from mcqfactory.pipeline.pipeline import OutputConsumer
from mcqfactory.utils.utils import gen_timestamp


import json
from datetime import datetime

class MalformedQuestionError(ValueError):

    def __init__(self, message):
        super().__init__(message)



#TODO: Maybe this class should inherit from some ExerciseConsumer.
class PackageConsumer(OutputConsumer):

    def __init__(self, filename : str = None, filename_factory : FilenameFactory = None):
        if filename_factory:
            if filename:
                raise ValueError("Specify either filename or FilenameFactory.")
            self.filename_factory = filename_factory
        elif filename:
            self.filename_factory = FilenameFactory(filename)
        else:
            self.filename_factory = CountFilenameFactory("out/exercise-.json")


    def store_raw_content(self, metadata, content, date=None):
        if "out_filename" in metadata:
            filename = metadata["out_filename"]
        else:
            filename = self.filename_factory.generate_filename(metadata)
        print("PackageConsumer - filename:", filename)
        with open(filename, "wt") as file_out:
            json.dump(content, file_out)

    @staticmethod
    def verify_options(metadata, content):
        if "ensure-options" in metadata and metadata["ensure-options"] == True and "options-number" in metadata:
            num_options = 0
            if "answer" in content:
                num_options += 1
            if "distractors" in content:
                num_options += len(content) -1
            if num_options != metadata["options-number"]:
                return False
        return True


    def consume(self, output : str, metadata =dict()):
        
        #new_exercise = stub_improve()
        optimizer_desc = metadata["pipeline"] + "/" + metadata["register"]

        date = datetime.now()
        #pack and store
        content_type = metadata.get("type", "opt-raw")
        if content_type == "full-exercise":
            #content = build_(output, optimizer_desc, path, date)
            content = build_question(output)
            if not self.verify_options(metadata, content):
                raise MalformedQuestionError("Incorrect number of options")
            samcq = SingleAnswerMCQ(optimizer_desc, content)

            exercise =samcq.dict_with_labelled_options()

            content = build_exercise_register_ex(exercise, metadata["pipeline"], metadata["register"], date)
        else:
            path = metadata["src_path"]
            content = build_optimized_raw_content(output, optimizer_desc, path, date)

        self.store_raw_content(metadata, content,date=date)


class PrintConsumer(OutputConsumer):
    def consume(self, output : str, metadata =dict()):
        """
        return: None 
        """
        print("consumer-output:", output)
        print("consumer-metadata:", metadata)
        pass