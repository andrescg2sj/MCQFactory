import csv
import fnmatch
import json
import os

from mcqfactory.exercises.types import QUESTION_TYPES
from mcqfactory.postproc.loadlabels import select_by_commentid
from mcqfactory.postproc.parselogs import BASELINE_LOG, exercise_is_model, load_exercise_models, load_fingerprints, extract_models
from mcqfactory.utils.text.basic import escape
from mcqfactory.utils.text.basic import truncate, unescape


SERVER_DATA = "data/examples/exgen/server/"

TEST_USER_DATA = os.path.join(SERVER_DATA, "user1.json")

def reviewed_exercises_filenames():
    files = os.listdir("data/extypes")
    pattern = "labels-*.csv"
    return filter(lambda filename: fnmatch.fnmatch(filename, pattern), files)

def load_labels(filename):
    with open(filename, "rt") as file_in:
        user_info = json.load(file_in)
    return user_info["done"]




#def show_comments(labels):
#    print

def labels_as_dict(labels_list):
    """
    Retruns a dictionary where the key is the id of the labelled exercise.
    """
    return dict([(labels["id"], labels) for labels in labels_list])



def convert_tags_to_lists(labels_list):
    for labels in labels_list:
        tags = labels["tags"]
        tags_list = [tag.strip() for tag in tags.split(",")]
        labels["tags"] = tags_list



def show_comments_by_tag():

    path = TEST_USER_DATA
    labels_list = load_labels(path)
    convert_tags_to_lists(labels_list)
    labels_dict = labels_as_dict(labels_list)

    labels_by_tags = dict()
    for labels in labels_list:
        #tags = tags.union(labels["tags"])
        for tag in labels["tags"]:
            if tag in labels_by_tags:
                labels_by_tags[tag].append(labels["id"])
            else:
                labels_by_tags[tag] = [labels["id"]]


    for tag in labels_by_tags:
        print("tag:",tag)
        for id_ex in labels_by_tags[tag]:
            labels = labels_dict[id_ex]
            print("   %s, errors:%s, comments:%s" %(id_ex, labels["errors"], labels["comments"]))

def show_with_errors():

    path = TEST_USER_DATA
    labels_list = load_labels(path)
    for labels in labels_list:
        if labels["errors"]:
            print("%s, comments:%s" %(labels["id"], labels["comments"]))


def example_filter_reviewed_exc():

    path = TEST_USER_DATA
    exc_models = load_exercise_models()
    labels_list = load_labels(path)
    labels_dict = labels_as_dict(labels_list)

    done_ids = list(labels_dict.keys())
    print("Done:", done_ids)
    
    model_ids = []
    for model in range(len(QUESTION_TYPES)):
        sublist = [id_ex for id_ex in done_ids if exercise_is_model(id_ex,model,exc_models)]
        model_ids.append(sublist)
        print("mode %d :"%model,  sublist)

    
    assert(len(done_ids) == sum([len(x) for x in model_ids]))
    model = 1
    print("model: %d"% model)
    for id_ex in model_ids[model]:
        labels = labels_dict[id_ex]
        print("%s, errors:%s, comments:%s" %(id_ex, labels["errors"], labels["comments"]))
    #select

    comments = [labels_dict[id_ex]["comments"] for id_ex in model_ids[model]]     
    return comments

    #return answer


def show_basic_stats(user_info):
    #user_info = load_user_info(user_filename)
    print("pendint tasks:", len(user_info["tasks"]))
    print("tasks done:", len(user_info["done"]))
    print("total: ", len(user_info["done"]) + len(user_info["tasks"]))


def load_user_info(user_data=TEST_USER_DATA):


    #labels_list = load_labels(user_data)
    
    with open(user_data, "rt") as file_in:
        user_info = json.load(file_in)

    return user_info


def update_tasks(info, sequence,  filename):
    tasks = info["tasks"].copy()
    print("existing:")
    for t in tasks:
        if t in sequence:
            print(t)
            tasks.remove(t)

    info["tasks"] = sequence + tasks
    with open(filename,"wt") as file_out:
        json.dump(info, file_out)

def find_labels(id_ex, done):
    """

    Parameters:
    id_ex: exercise identifies
    info: user info from mcqfactory.son file.
    """
    for labels in done:
        if labels["id"] == id_ex:
            return labels
    return None



def comparative_stats():




    mlg_info, ae_info, ag_info = load_users_info()

    ae_done = set([labels["id"] for labels in ae_info["done"]])
    mlg_done = set([labels["id"] for labels in mlg_info["done"]])
    ag_done = set([labels["id"] for labels in ag_info["done"]])

    x = ae_done.union(mlg_done)
    print("total (%d)" % len(x), x)
    y = x.difference(ag_done)
    print("pending (%d)" % len(y), y)

    sequence = list(x)

    task_lists = [mlg_info["done"], ae_info["done"], ag_info["done"]]
    
    countDifferent = 0
    allTrue = []
    countFalse = 0
    for t in sequence:
        #row = [(t in task_list) for task_list in task_lists]
        row = [find_labels(t,done) for done in task_lists]
        if None in row:
            row.remove(None)
        errors = [labels["errors"] for labels in row]
        diff = errors[0] != errors[1]
        if len(errors) > 2:
            diff = diff or (errors[2] and not errors[0]) or (errors[0] and not errors[2])


        if diff:
            countDifferent += 1
        else:
            if errors[0]:
                allTrue.append(t) 
            else:
                countFalse += 1

        if diff or len(errors) > 3:
            print(t,", ", errors," - ", diff)
            for elem in row:
                print(" * ", elem["comments"])
    print("different:", countDifferent)
    print("All true:", len(allTrue), allTrue)
    print("All false:", countFalse)
    print("All: ", len(sequence))





def get_generator_prompts():

    #tasks = ['120', '167', '528', '5', '468', '604', '308', '262', '581', '617', '544', '361', '160', '446', '654', '303', '426', '302', '443', '611', '71', '96', '566', '76', '294', '107', '317', '510', '339', '199', '603', '619', '467', '236', '546', '137', '219', '334', '465', '247', '181', '485', '187', '18', '36', '530', '286', '47', '382', '95', '574', '220', '55', '576', '126', '601', '390']
    
    error_tasks = ['76', '361', '187', '544', '5', '236', '160', '247', '530', '604', '601', '181', '467', '167']
    print("%d tasks" % len(error_tasks))

    fingerprints = load_fingerprints()

    
    selected = [generation for generation in extract_models(BASELINE_LOG,fingerprints) if "id" in generation and generation["id"] in error_tasks]        


    for generation in selected:
        print("%s:"% generation["id"])
        prompt = escape(unescape(generation["prompt"]).strip())
        print("  prompt: ", truncate(prompt,80))
        print("  fgp: ", generation["model-fingerprint"])
        #TODO. get prompt
        #TODO: refactor
        # - load_genlog
        # - extract_models
        print("  answer: ", truncate(generation["answer"],80))
        pass
    print("%d generations" % len(selected))


def load_users_info():
    MLG_FILENAME = "" #See devel repo
    AE_FILENAME = "" #See devel repo
    AG_FILENAME = "" #See devel repo

    mlg_info = load_user_info(os.path.join(SERVER_DATA, MLG_FILENAME))
    ae_info = load_user_info(os.path.join(SERVER_DATA, AE_FILENAME))
    ag_info = load_user_info(os.path.join(SERVER_DATA, AG_FILENAME))


    return [mlg_info, ae_info, ag_info]

def get_comments(id_ex, users_info):
    task_lists = [info["done"] for info in users_info]
    all_comments = []
    for t_list in task_lists:
        labels = find_labels(id_ex, t_list)
        if labels:
            comments = labels["comments"]
            all_comments.append(comments)
    return all_comments



def example_show_comments():

    users_info = load_users_info()
    #task_lists = [mlg_info["done"], ae_info["done"], ag_info["done"]]
    comments = get_comments('76',users_info)
    for cmt in comments:
        print(cmt)
    

def create_table():
    # see: comparative_stats()
    users_info = load_users_info()
    mlg_info = users_info[0]
    ae_info = users_info[1]
    ag_info = users_info[2]
    mlg_done = [labels["id"] for labels in mlg_info["done"]]
    ae_done = [labels["id"] for labels in ae_info["done"]]
    ag_done = [labels["id"] for labels in ag_info["done"]]

    tasks = mlg_done.copy()
    for t in ae_done:
        if not t in tasks:
            tasks.append(t)

    for t in ag_done:
        if not t in tasks:
            tasks.append(t)

    task_lists = [mlg_info["done"], ae_info["done"], ag_info["done"]]

    with open("full-table.csv", "wt")as file_out:
        csvwriter = csv.writer(file_out)
        count = 1
        headers = ["seq","task"]
        label_headers = ["error","difficulty","tags","comments"]
        for i in range(3):
            part_headers = ["%s%d"%(head, i+1) for head in label_headers]
            headers += part_headers
        csvwriter.writerow(headers)
        for t in tasks:
            #row = [(t in task_list) for task_list in task_lists]
            row = [find_labels(t,done) for done in task_lists]
            
            output = [count,t]
            for labels in row:
                if labels:
                    labels_row = [str(labels[key]) for key in ["errors","difficulty","tags", "comments"]]
                else:
                    labels_row = [""]*4
                output += labels_row
            csvwriter.writerow(output)
            count+=1
            pass



def show_comments_exid(ex_id, users_info):

    assert(type(ex_id) == str)
    assert(int(ex_id) > 0)
    comments = get_comments(ex_id,users_info)
    print("ex id:", ex_id)
    print("comments:")
    for cmt in comments:
        print(" - ", cmt)


def show_comments_for_category_n(commentid,comment_tags,users_info):
    exid_list = list(set(map(lambda x: x["id"],  select_by_commentid(comment_tags, commentid))))

    print("ids:", exid_list)
    for ex_id in exid_list:
        print("="*16)
        show_comments_exid(ex_id, users_info)



class LabelsManager:

    def __init__(self):
        self.users_info = load_users_info()

    def get_comments_by_id(self, id_ex):
        return  get_comments(id_ex, self.users_info)



if __name__ == "__main__":


    #show_comments_by_tag()
    #example_filter_reviewed_exc() 

    #highlight_common()
    #show_with_errors()
    
    #comparative_stats()
    #get_generator_prompts()   

    #example_show_comments()

    create_table()

    #print("sequence:")
    #print(sequence)


    pass

