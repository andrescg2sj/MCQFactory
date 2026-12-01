

import os
from mcqfactory.exercises.old import re_parse_id
from mcqfactory.generation.genutils import DEFAULT_TAGS_PATH
from mcqfactory.postproc.loadlabels import load_all_comment_tags, load_categories
from mcqfactory.postproc.processlabels import find_labels, get_comments, load_users_info
from mcqfactory.postproc.processlabels import show_comments_for_category_n
import csv
from unidecode import unidecode


def sanitize_test():
    print(unidecode("Holá ñam üem"))

def check_tags():
    default_tags = dict()
    count = 0
    with open(DEFAULT_TAGS_PATH, "rt") as file_in:
        #self.default_tags = json.load(file_in)
        csvreader = csv.reader(file_in)
        for row in csvreader:
            ex_id = row[0]
            tags = row[1]
            count += 1
            if ex_id in default_tags:
                default_tags[ex_id].append(tags)
            else:
                default_tags[ex_id] = [tags]

    print("keys: %d" % len(default_tags.keys()))
    print("rows: %d" % count)

    for ex_id in default_tags.keys():
        if len(default_tags[ex_id]) != 1:
          print("%s: %d elements"%(ex_id, len(default_tags[ex_id])))
                                

def clean_tags():
    default_tags = dict()
    count = 0
    with open(DEFAULT_TAGS_PATH, "rt") as file_in:
        #self.default_tags = json.load(file_in)
        csvreader = csv.reader(file_in)
        for row in csvreader:
            ex_id = row[0]
            
            lines = row[1].splitlines()
            tags = lines[0]
            default_tags[ex_id] = tags
            
    print("keys: %d" % len(default_tags.keys()))
    list_ids = list(default_tags.keys())
    list_ids.sort()

    with open("out/cleantags.csv", "wt") as file_out:
        csvwriter = csv.writer(file_out)
        for ex_id in list_ids:
            csvwriter.writerow([ex_id, default_tags[ex_id]])

    print("done")


def show_comment_tags():

    comment_tags = load_all_comment_tags()
    #assert(comment_tags!=None)

    categories = load_categories()
    users_info = load_users_info()
  

    for commentid, category in enumerate(categories):
        print("category %d: %s" %(commentid, category))
        show_comments_for_category_n(commentid, comment_tags,users_info)
    


def errors_as_dict(ex_id, users_info):
    keys = ["MLG", "AE", "AG"]

    errors_found = dict()
    for key, ui in zip(keys, users_info):

        labels = find_labels(ex_id, ui["done"])
        if labels:
            errors_found[key] = labels["errors"]
    return errors_found



def comments_as_dict(ex_id, users_info):
    keys = ["MLG", "AE", "AG"]

    comments = dict()
    for key, ui in zip(keys, users_info):

        labels = find_labels(ex_id, ui["done"])
        if labels:
            comments[key] = labels["comments"]
    return comments


def unnamed_comments(ex_id, users_info):
    comments = get_comments(ex_id, users_info)
    page = ""
    for cmt in comments:
        page +="<p>" + cmt +"</p>"

    return page

def named_comments(ex_id, users_info):
    comms = comments_as_dict(ex_id, users_info)
    html = ""
    for key in comms:
        html += "<strong>" + key + ":</strong><br>"
        html += comms[key] + "<br>"
    return html


def show_found_errors(ex_id, users_info):
    #comms = comments_as_dict(ex_id, users_info)

    errors = errors_as_dict(ex_id, users_info)
    html = ""
    for key in errors:
        html += "<strong>" + key + ":</strong>"
        if errors[key]:
            html += "-> errores ENCONTRADOS<br>"
        else:
            html += "-> errores NO encontrados<br>"
    
    return html



def format_labelled_exercises(html_path, out_filename, show_correct=False):
    users_info = load_users_info()

    page = "<html><body>"
    page += "<table>"
    page += "<th>Ejercicio</th><th>Comentarios</th>"
    
    for filename in os.listdir(html_path):
        ex_id = re_parse_id(filename)
        print("id:", ex_id)
        path = os.path.join(html_path, filename)

        with open(path, "rt") as file_in:
            html_ex = file_in.read()
        

        page += "<tr>"
        page += f'<td>' + html_ex + "</td>"
        page += "<td>"
        if show_correct:
            page += show_found_errors(ex_id, users_info)
            page += "<br>"
        page += named_comments(ex_id, users_info)
        
        page += "</td></tr>\n"


    page += "</body></html>"
        
    with open(out_filename, "wt") as file_out:
        file_out.write(page)



def format_correct_exercises():

    format_labelled_exercises("../exgen/labeller/out/correct_exercises/","out/correct_exercises.htm")


def format_disagreed_exercises():

    format_labelled_exercises("../exgen/labeller/out/disagreed_exercises/","out/disagreed_exercises.htm", show_correct=True)


def format_error_exercises():

    format_labelled_exercises("../exgen/labeller/out/error_exercises/","out/error_exercises.htm")

def test_show_comm_category():
    comment_tags = load_all_comment_tags()
    users_info = load_users_info()

    show_comments_for_category_n(3,comment_tags,users_info)


    
    
    
if __name__ == "__main__":

    #demo_server1()
    #sanitize_test()
    #clean_tags()

    #show_comment_tags()
    #format_error_exercises()
    #format_correct_exercises()
    #format_disagreed_exercises()
    pass
