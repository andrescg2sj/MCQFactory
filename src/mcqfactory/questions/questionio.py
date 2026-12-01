from mcqfactory.questions.question import generate_labelled_options, list_to_dict, next_id
import json, os, random, csv

from mcqfactory.questions.question import generate_dict_options

STORE_PATH = "data/questions/store.json"

def new_form_id():
    if os.path.exists(STORE_PATH):
        with open(STORE_PATH, "rt") as file_in:
            data = json.load(file_in)
        return next_id(data)

    return "form0"
        
        


def store_form_as_new(exercise):
    if os.path.exists(STORE_PATH):
        with open(STORE_PATH, "rt") as file_in:
            data = json.load(file_in)
        form_id = next_id(data)
    else:
        data = []
        form_id = "form0"
    form = {"form_id": form_id,"exercise": exercise}
    data.append(form)
    with open(STORE_PATH, "wt") as file_out:
        json.dump(data, file_out)


def random_exercise():
    with open(STORE_PATH) as file_in:
        data = json.load(file_in)
    #forms = list_to_dict(data)
    #form_id = random.choice(list(forms.keys()))
    #form = forms[form_id]
    return random.choice(data)


def check_exercise(form_id,selected):
    if not os.path.exists(STORE_PATH):
        raise ValueError(form_id)

    with open(STORE_PATH, "rt") as file_in:
        data = json.load(file_in)
    forms = list_to_dict(data)
    if not form_id in forms:
        raise ValueError(form_id)
    
    exercise = forms[form_id]
    options = exercise["options"]
    points = options[selected]["value"]
    return points



    


def generate_labelled_options_iso_alt(rows):
    """iso alt = isolated alternatives"""
    options = []
    print("gen opt iso alt. rows:",len(rows))
    for row in rows:
        #option = {"label":row[1], "score":row[2],"text":row[3],"feedback":row[4]}
        option = dict_from_row(["label","score","text","feedback"],row)
        options.append(option)
    return options

def find_with_id(elements, id):
    return next(x for x in elements if x["id"]==id)

def load_questions():
    questions = []
    with open("resources/questions.csv") as file_in:
        csvreader = csv.reader(file_in)
        next(csvreader) #skip header
        for id, question in csvreader:
            register = {"id":id, "question":question, "options": []}
            questions.append(register)

    with open("resources/options.csv") as file_in:
        csvreader = csv.reader(file_in)
        next(csvreader) #skip header

        buffer = []
        last_q_id = ""
        for row in csvreader:
            q_id = row[0]
            if q_id != last_q_id and len(buffer) > 0:
                register = find_with_id(questions,last_q_id)
                options = generate_labelled_options_iso_alt(buffer)
                print("options generated:",len(options))
                register["options"] = options
                buffer = []
            buffer.append(row[1:])
            last_q_id = q_id
        register = find_with_id(questions, last_q_id)
        options = generate_labelled_options_iso_alt(buffer)
        print("options generated:",len(options))
        register["options"] = options

    return questions


def dict_from_row(headings, row):
    data = dict()
    for key, value in zip(headings, row):
        data[key] = value
    return data

#TODO: this "register" name is too vague.
# - we need a consistent nomenclature.
def register_from_row(headings,row):
    n = headings.index("dist1")
    distractors = row[n:]
    data = dict_from_row(headings,row)
    register = {"id": data["id"],"question": data["question"]}
    options = generate_labelled_options(data["answer"], distractors)
    register["options"] = options
    return register

def load_questions_from_csv(path):
    """
    Each question is stored in one row.
    Input format: id,stamp,question,answer,dist1,dist2,dist3.

    Output format: {"id": , "question": ... , "options": [labelled_options]}
    """
    registers = []
    with open(path,"rt") as file_in:
        csvreader = csv.reader(file_in)
        headings = next(csvreader)
        for row in csvreader:
            register = register_from_row(headings,row)
            #register = register_from_dict(data)
            registers.append(register)
    return registers
    






if __name__ == "__main__":

    # test questions
    questions = load_questions()
    print(questions)
