import csv
import os

POSTPROC_PATH = "data/examples/MCQ Server/"

def select_by_commentid(db, commentid):
    for register in db:
        if commentid in register["commentids"]:
            yield register
    
    

    
def load_comment_tags(path):
    with open(path, "rt") as file_in:
        csvreader = csv.reader(file_in)
        next(csvreader)
        next(csvreader)
        regs = []
        for row in csvreader:
            offset_comments = 2 
            
            comments = row[offset_comments:]
            comment_indices = []
            for i,present in enumerate(comments):
                if present == "1":
                    comment_indices.append(i)
            task = row[0]
            register = {"id": task, "commentids": comment_indices}
            regs.append(register)
        return regs


def load_categories():
    filename = "categories.csv"
    path = os.path.join(POSTPROC_PATH, filename)
    with open(path,"rt") as file_in:
        for line in file_in:
            yield line.strip()

def load_all_comment_tags():
    files = ["comment-labels-MLG.csv","comment-labels-AE.csv","comment-labels-AG.csv"]
    
    regs = []
    for filename in files:
        fullpath = os.path.join(POSTPROC_PATH,filename)
        regs = regs + load_comment_tags(fullpath)
    return regs

def test_load_labels():


    regs = load_all_comment_tags()


    with_comments = list(filter(lambda r:len(r["commentids"]) > 0,regs))

    for r in with_comments:
        if len(r["commentids"]) > 0:
            print("%s: " %r["id"], r["commentids"])

    max_id = max(max(with_comments, key=lambda r: max(r["commentids"]))["commentids"])

    print("max id:",max_id)
    print()
    for i in range(max_id+1):
        selected = select_by_commentid(regs, i)
        print(i)
        print("  ", [sel["id"] for sel in selected])

