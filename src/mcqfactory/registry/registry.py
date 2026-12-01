
import os

from mcqfactory.registry.disk_impl import load_exercise

CHUNK_SIZE = 8192

#DATA_PATH = "data"

#TODO: duplicated in labelserver.py
def store_file(uploaded_file, destination_folder):
    size = 0
    filename = uploaded_file.filename
    dst_path = os.path.join(destination_folder, filename)

    with open(dst_path,"wb") as file_out: 
        while True:
            data = uploaded_file.file.read(CHUNK_SIZE) 
            if not data:
                break
            file_out.write(data)
            size += len(data)
    return size


#TODO: deprecated. See contentformat.py
def _build_exercise_register(exercise, reference, date):
    """
    
    date: iso format date
    """
    resource_type = "full-exercise"
    origin = {"reference": reference, "date":date}
    

    return {"type": resource_type, "origin": origin, "question": exercise["question"],
            "options": exercise["options"]}


#TODO: deprecated. See contentformat.py
def _build_optimized_exercise(exercise, optimizer,precursor, date):
    """
    optimizer: reference of the optimizer model that generated this content 
    precursor: reference (path) to the input content (typically, an exercise) used to generate this exercise. 
    date: iso format date
    """
    resource_type = "opt-exercise"
    origin = {"reference": optimizer, "precursor": precursor, "date":date}
    

    return {"type": resource_type, "origin": origin, "question": exercise["question"],
            "options": exercise["options"]}

    pass

#TODO: deprecated. See contentformat.py
def _build_optimized_question(question, optimizer, precursor, date):
    """
    optimizer: reference of the optimizer model that generated this content 
    precursor: reference (path) to the content (typically, an exercise) used to generate this exercise.
    date: iso format date
    """
    resource_type = "opt-question"
    origin = {"reference": optimizer, "precursor": precursor, "date":date}
    

    return {"type": resource_type, "origin": origin, "question": question}

#TODO: deprecated. See contentformat.py
def _build_optimized_raw_content(content, optimizer, precursor, date):
    """
    optimizer: reference of the optimizer model that generated this content 
    precursor: reference (path) to the content (typically, an exercise) used to generate this exercise.
    date: iso format date
    """
    resource_type = "opt-raw"
    origin = {"reference": optimizer, "precursor": precursor, "date":date}
    

    return {"type": resource_type, "origin": origin, "content": content}


class Registry:

    def __init__(self, base_path):
        self.base_path = base_path


    def show(self, path):
        return self.load_exercise(path)
    
    def load_exercise(self, rel_path):
        abs_path = os.path.join(self.base_path, rel_path)
        print("abs_path=",abs_path)
        if os.path.exists(abs_path):
            return load_exercise(abs_path)
        return None
    
    def isdir(self, path):
        abs_path = os.path.join(self.base_path, path)
        return os.path.isdir(abs_path)
    

    def joinpath(self, path, filename):
        return os.path.join(path,filename)

    def listdir(self, path):
        #TODO: filters?
        abs_path = os.path.join(self.base_path, path)
        return os.listdir(abs_path)
        
    
    def store_exercise(self, content, path):
        dst_folder = os.path.join(self.base_path, path)

        store_file(content, dst_folder)
        #with open(full_path, "wt") as file_out:
        #    file_out.write(content)

    def walk(self):
        #TODO: implement a "walk" mechanism to iterate over the registry.
            #idea 1: use os.walk
            #idea 2: use a list as a stack, and fill it with os.listdir() for each subfolder, ...
        
        for root,_, files in os.walk(self.base_path):
            for file in files:
                dst_path = os.path.join(root,file)
                dst_path = dst_path[len(self.base_path):]
                if dst_path.startswith("/"):
                    dst_path = dst_path[1:]
                yield dst_path
            
            pass
