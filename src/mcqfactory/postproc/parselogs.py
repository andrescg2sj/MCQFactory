"""
Parse `genlog*.csv` files produced by `typesofexercises.py`.
"""
import csv
import json
import math
import os
from mcqfactory.exercises.organize import slides_filenames
from mcqfactory.utils.text.basic import truncate
#from mcqfactory.arnings import deprecated

from mcqfactory.exercises.types import QUESTION_TYPES
from mcqfactory.utils.utils import gen_timestamp
from mcqfactory.utils.text.basic import unescape


BASELINE_LOG = "data/extypes/genlog-20240906-155544.csv"

def show_genlog(path=  BASELINE_LOG):
    selected = extract_models(path)
    for s in selected:
        for k in s.keys(): 
            print("%s: %s" % (k, truncate(s[k],20)))



def get_model(prompt):
    for i, m in enumerate(QUESTION_TYPES):
        if m in prompt:
            return i
    return None


def load_genlog(path):
    with open(path, "rt") as file_in:
        csvreader = csv.reader(file_in)
        request = dict()
        for row in csvreader:
            code = row[1]
            content = row[2]
            if code in ["prompt", "model-fingerprint", "answer"]:
                request[code] = content
                if code == "answer":
                    yield request
                    request = dict()



def extract_models(path,fingerprints=dict()):
    """

    Parameters:
    fingerprints: fingerprint - id (exercise id).
    """
    for request in load_genlog(path):
        fgp = request["model-fingerprint"]
        if fgp in fingerprints:
            request["id"] = fingerprints[fgp]
        
        request["exc_model"] = str(get_model(request["prompt"]))
        yield request



def load_fingerprints():
    fingerprints = dict()
    for filename in slides_filenames():

        #filename = "data/extypes/extypes-20240906-155544-slide%s.csv" %s
        path = os.path.join("data/extypes/", filename)        
        with open(path, "rt") as file_in:
            csvreader = csv.reader(file_in)
            for row in csvreader:
                #ids.append(row[:2])
                id_ex = row[0]
                fgp = row[1]
                fingerprints[fgp] = id_ex
    return fingerprints


def find_genlog_by_id(id_ex, models_path=BASELINE_LOG):
    
    fingerprints = load_fingerprints()
    for req in extract_models(models_path,fingerprints):
        if req["id"] == id_ex:
            return req
    return None
  


#TODO: move to `exercises.categories`?
def classify_exercise_models():
    #slides = ["14","16","19","26","42"]

    fingerprints = load_fingerprints()

    selected = list(extract_models(BASELINE_LOG,fingerprints))        
    print("selected:", len(selected))

    selected.sort(key = lambda x: x["id"])
    #prefix = "\\n                Genera una pregunta de opción múltiple."
    tstamp = gen_timestamp()
    output_filename ="data/extypes/exercise-models-%s.csv" % tstamp[:8] 
    with open(output_filename, "wt") as file_out:
        csvwriter = csv.writer(file_out)

        headers = ["id", "model-fingerprint", "exc_model"] 
        csvwriter.writerow(headers)
        for s in selected:
            row = [s[key] for key in headers]
            csvwriter.writerow(row)
            print("id:%s fingerprint:%s model:%s" % tuple(row))
    #    print("id:%s (model:%s) prompt:%s answer:%s"%(s["id"],model, truncate(s["prompt"][18:],20),truncate(s["answer"],20)))



def check_unique_fingerprints():

    fingerprints = []
    path = BASELINE_LOG
    with open(path, "rt") as file_in:
        csvreader = csv.reader(file_in)
        request = dict()
        for row in csvreader:
            code = row[1]
            content = row[2]
            if code == "model-fingerprint":
                num = fingerprints.count(content)
                if num > 0:
                    print("%s found %d times." % (content, num))
                fingerprints.append(content)
    print("%d fingerprints" % len(fingerprints))
            

def load_exercise_models():

    exercise_models = dict()
    with open("data/extypes/exercise-models-20240913.csv", "rt") as file_in:
        csvreader = csv.reader(file_in)
        headers = next(csvreader)
        for row in csvreader:
            exercise_info = dict([(header, data) for header, data in zip(headers, row)])
            ex_id = exercise_info["id"]
            exercise_models[ex_id] = exercise_info
    
    return exercise_models
        
            
def show_exercise_models(exercise_models):
    list_ids = list(exercise_models.keys())
    list_ids.sort(key = lambda x: int(x))

    for id_ex in list_ids:
        print("id:{id} fingerprint:{fingerprint} model:{exc_model}".format(**exercise_models[id_ex]))


def exercise_is_model(id_ex, selected_model, models):
    return models[id_ex]["exc_model"] == str(selected_model)
        
def export_log_csv():
    path =  BASELINE_LOG
    #messages = []
    count = 0
    messages = []
    #messages = [{"role":"system","content":SYSTEM_ROLE}]
    system_desc = ""
    with open(path, "rt") as file_in:
        csvreader = csv.reader(file_in)
        for row in csvreader:
            code = row[1]
            content = unescape(row[2])
            if code == "setup":
                data = json.loads(content)
                #messages.append({"role":"system","content":data["system"]})
                system_desc = data["system"]
            elif code == "solicita-explica":
                if messages != []:
                    filename = "out/exportlog-%03d.json" % count
                    count += 1
                    #with open(filename,"wt") as file_out:
                    #    json.dump(messages,file_out)
                    print("not written: "+filename)

                messages = []
                messages.append({"role":"system","content":system_desc})
                messages.append({"role":"user","content":content})
            elif code == "explica":
                messages.append({"role":"assistant","content":content})
            elif code == "slicita-principal":
                messages.append({"role":"user","content":content})
            elif code == "principales":
                messages.append({"role":"assistant","content":content})
            elif code == "prompt":
                messages.append({"role":"user","content":content})
            elif code == "answer":
                messages.append({"role":"assistant","content":content})
    #Obs: last slide (43) missing.
    # last slide
    filename = "out/exportlog-%03d.json" % count
    with open(filename,"wt") as file_out:
        json.dump(messages,file_out)
    print("written: "+filename)


                

def get_ideas_in_slide_from_log(slide_num : int, path=BASELINE_LOG):
    slide_count = 0
    with open(path, "rt") as file_in:
        csvreader = csv.reader(file_in)
        for row in csvreader:
            code = row[1]
            content = unescape(row[2])
            if code == "principales":
                if slide_count == slide_num:
                    return content
                slide_count+=1
    return None



def count_entries(check_code, path=BASELINE_LOG):
    count = 0
    with open(path, "rt") as file_in:
        csvreader = csv.reader(file_in)
        for row in csvreader:
            code = row[1]
            #content = unescape(row[2])
            if code == check_code:
                count+=1
    print(count)
            
  
    pass


def compare_versions(a:str, b:str) -> int:
    a_head, a_sep, a_tail = a.partition(".")
    b_head, b_sep, b_tail = b.partition(".")
    if a_head == b_head:
        if a_tail == "" and b_tail == "":
            return 0
        return compare_versions(a_tail, b_tail)
    if a_head > b_head:
        return -1
    elif a_head < b_head:
        return 1
    return 0


def get_ideas_list(path=BASELINE_LOG):
    """
    returns a list of all the generating ideas.
    """
    ideas = []
    exercise_count = 0
    sub_index = 0

    MAIN_TAG = "principales"
    
    print("MAIN_TAG:", MAIN_TAG)
    with open(path, "rt") as file_in:
        csvreader = csv.reader(file_in)
        for row in csvreader:
            code = row[1]
            content = unescape(row[2])
            if code == MAIN_TAG:
                main_ideas = content
                #slide_count+=1
                parts = main_ideas.split("\n")
                sub_index = 0
            elif code == "prompt":
                idea_index = math.floor(sub_index/3)
                ideas.append(parts[idea_index])
                exercise_count += 1
                sub_index += 1
    return ideas


def get_ideas_list_v3(path=BASELINE_LOG, version="0.3.4"):
    """
    returns a list of all the generating ideas.
    """
    ideas = []
    exercise_count = 0
    sub_index = 0


    MAIN_TAG = "main-ideas/answer"

    
    print("MAIN_TAG:", MAIN_TAG)
    with open(path, "rt") as file_in:
        csvreader = csv.reader(file_in)
        for row in csvreader:
            code = row[2]
            content = unescape(row[3])
            if code == MAIN_TAG:
                main_ideas = content
                #slide_count+=1
                parts = main_ideas.split("\n")
                ideas = ideas + parts
                print("hit:", MAIN_TAG)
                #sub_index = 0
    return ideas





def get_idea_for_exercise(exercise_num : int, path=BASELINE_LOG):
    slide_count = -1
    exercise_count = 0
    sub_index = 0
    with open(path, "rt") as file_in:
        csvreader = csv.reader(file_in)
        for row in csvreader:
            code = row[1]
            content = unescape(row[2])
            if code == "principales":
                main_ideas = content
                slide_count+=1
                sub_index = 0
            elif code == "prompt":
                if exercise_num == exercise_count:
                    parts = main_ideas.split("\n")
                    idea_index = math.floor(sub_index/3)
                    return parts[idea_index], content

                exercise_count += 1
                sub_index += 1

    return None, None


def calc_exercise_model_id(num_id : int):
    return num_id % 3

def get_prompts(path=BASELINE_LOG):
    exercise_count = 0
    with open(path, "rt") as file_in:
        csvreader = csv.reader(file_in)
        for row in csvreader:
            code = row[1]
            content = unescape(row[2])
            if code == "prompt":
                yield content

                exercise_count += 1


        

if __name__ == "__main__":

    #check_unique_fingerprints()
    #classify_exercise_models()

    #exc_models = load_exercise_models()
    #show_exercise_models(exc_models)

    #export_log_csv()
    #check_ideas_in_log()
    #count_entries("prompt")
    ##print(get_ideas_in_slide_from_log(15))
    idea, prompt = get_idea_for_exercise(123)
    print("idea:", idea)
    print("prompt:", prompt)
    print("index:", prompt.find(idea))
    pass