from datetime import datetime
import json
import os
from mcqfactory.exercises.types import SingleAnswerMCQ
from mcqfactory.generation.textprocess import build_question
from mcqfactory.network.client import secure_upload_file
from mcqfactory.pipeline.pipeline import OutputConsumer
from mcqfactory.exercises.contentformat import build_exercise_register_ex
from mcqfactory.utils.utils import gen_timestamp, simple_fingerprint


class MCQConsumer(OutputConsumer):

    def build_mcq(self, text : str, metadata = dict()):
        data_ex = build_question(text)
        #TODO: re-design all this "fingerprint" concept
        fingerprint = self.create_fingerprint(text, metadata)
        return  SingleAnswerMCQ(fingerprint, data_ex)
    
    def create_fingerprint(self, text, metadata):
        if "fingerprint" in metadata:
            return metadata["fingerprint"]
        elif "pipeline" in metadata and "register" in metadata:
            # See: registry.contentformat.build_exercise_register_ex()
            return metadata["pipeline"]+ "/" + metadata["register"]
        else:
            return simple_fingerprint(text)


    
    def consume_mcq(mcq: SingleAnswerMCQ, metadata=dict()):
        """
        return : None
        """
        pass



    def consume(self, output : str, metadata =dict()):
        mcq = self.build_mcq(output, metadata)
        self.consume_mcq(mcq, metadata)


class FilenameFactory:

    def __init__(self, sample):
        self.sample = sample

    def generate_filename(self, metadata : dict = {}):
        return self.sample
    
class CountFilenameFactory(FilenameFactory):
        
    def __init__(self, sample):
        super().__init__(sample)
        if os.path.isdir(sample):
            self.base_path = sample
            filename = "exercise-.json"
        else:
            self.base_path, filename = os.path.split(sample)
        self.basename, self.ext = os.path.splitext(filename)
        self.write_count = 0
            
    def generate_filename(self, metadata : dict = {}):
        filename = os.path.join(self.base_path, f"{self.basename}-{self.write_count}{self.ext}")
        self.write_count += 1  
        return filename
    



class MCQWriter(MCQConsumer):

    def __init__(self, base_path=""):
        self.fname_factory = CountFilenameFactory(base_path)
        #self.base_path = base_path

    def consume_mcq(self, mcq : SingleAnswerMCQ, metadata =dict()):
        now = datetime.now()
        if "filename" in metadata:
            filename = metadata["filename"]
        else:
            #filename = self.generate_filename(metadata)
            filename = self.fname_factory.generate_filename(metadata)
        data = build_exercise_register_ex(mcq.dict_with_labelled_options(), metadata["pipeline"], metadata["register"],now)
        if "default-labels" in metadata:
            data["default-labels"] = metadata["default-labels"]
        with open(filename, "wt") as file_out:
            json.dump(data, file_out)

        return filename



class MCQSender(MCQWriter):

    #TODO: write a class that does not need to write a temporal file?

    def __init__(self,  username, password, port=80,host="localhost"):
        self.username = username
        self.password = password
        self.host = host
        self.port = port

        


    def consume_mcq(self, mcq : SingleAnswerMCQ, metadata =dict()):
        filename = super().consume_mcq(mcq, metadata)

        secure_upload_file(filename,self.username,self.password, domain=self.host, port=self.fort,service="secupload")


#TODO: Deprecated? Remove?
class DefaultExerciseMaker(OutputConsumer):

    def __init__(self):
        pass


    def consume(self, output : str, metadata =dict()):
        fingerprint = str(metadata) # TODO: redesign fingerprints.
        question = build_question(output)
        samcq = SingleAnswerMCQ(fingerprint, question)

        #TODO: write to disk?
        #samcq.dict_with_labelled_options()
        d_ex = samcq.dict_with_labelled_options()

        #TODO: ...
        #build_exercise_register_ex(d_ex,

        pass
                
        


        