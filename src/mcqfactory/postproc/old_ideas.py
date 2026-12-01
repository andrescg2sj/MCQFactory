#from mcqfactory.textutils.textutils import unescape
#from mcqfactory.postproc.resources import CORRECT_EXERCISES, ERROR_EXERCISES




import json
import os
from mcqfactory.postproc.parselogs import get_ideas_list
from mcqfactory.postproc.parselogsext import check_ideas_list_bug1, get_ideas_list_bug1
from mcqfactory.postproc.resources import CORRECT_EXERCISES, ERROR_EXERCISES
from mcqfactory.utils.utils import gen_timestamp


import csv


def write_table(out_filename=None):
    if out_filename is None:
        out_filename = f"out/selected-ideas_tbl-{gen_timestamp()}.csv"
    full_list = CORRECT_EXERCISES + ERROR_EXERCISES
    ideas = get_ideas_list()
    with open(out_filename,"wt") as file_out:
        csvwriter = csv.writer(file_out)
        csvwriter.writerow(["ID", "Idea"])
        for ex_id in full_list:
            num_id = int(ex_id)
            idea = ideas[num_id]
            csvwriter.writerow([num_id, idea])

        pass


def write_all_ideas(out_filename:str=None):
    if out_filename is None:
        out_filename = f"out/all-gen_ideas-{gen_timestamp()}.csv"
    ideas = get_ideas_list()
    with open(out_filename,"wt") as file_out:
        csvwriter = csv.writer(file_out)
        csvwriter.writerow(["ID", "Idea"])
        for num_id, idea_text in enumerate(ideas):
            csvwriter.writerow([num_id, idea_text])


def show_all_ideas(execrec_path):
    #ideas = get_ideas_list_v3(execrec_path, "0.3")
    ideas = get_ideas_list_bug1(execrec_path, "0.3")
    for text in ideas:
        print(text)
    print("Count:", len(ideas))


def check_ideas(execrec_path):
    #ideas = get_ideas_list_v3(execrec_path, "0.3")
    ideas = check_ideas_list_bug1(execrec_path, "0.3")


def slides(folder, output):
    regs = []
    execution_reg = None
    for filename in os.listdir(folder):
        path = os.path.join(folder, filename)

        if filename.endswith(".json"):
            with open(path,"rt") as file_in:
                data = json.load(file_in)
            ref = data["origin"]["reference"]
            tags = data["default-labels"]["tags"]
            slide = ref[13:-4]
            i = int(filename[10:-5])
            regs.append((i,filename,slide,tags))
        elif filename.endswith(".csv"):
            execution_reg = path
    regs.sort(key=lambda x:x[0])

    ideas = check_ideas_list_bug1(execution_reg)
    print("regs:", len(regs))
    print("ideas:", len(ideas))
    print("----")
    with open(output,"wt") as file_out:
        csvwriter = csv.writer(file_out)
        for r,id in zip(regs[::3],ideas):
            x = list(r)
            x.append(id)
            #print(f"%d,%s,%s,%s"%tuple(x))
            csvwriter.writerow(x)