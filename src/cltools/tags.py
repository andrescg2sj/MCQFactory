

import argparse
import csv
import json
import os

from mcqfactory.exercises.contentformat import file_contains_exercise
from mcqfactory.exercises.old import re_parse_id
from mcqfactory.generation.genutils import EXTENDED_TAG_SET, llm_label_exercise

TAGS_PATH = "resources/tags.csv"

def add_tags(filename_in, filename_out):

    with open(filename_in, "rt") as file_in:
        data = json.load(file_in)
    #tags = "[TAGS]" # TODO
    tags = llm_label_exercise(data["question"], EXTENDED_TAG_SET)
    data["default-labels"] = {"tags": tags}

    with open(filename_out, "wt") as file_out:
        json.dump(data, file_out)

    return tags


def get_tags(path):
    """
    path: of an exercise stored as JSON
    
    return: str containing the tags, or None if the field does not exist. 
    """
    with open(path, "rt") as file_in:
        data = json.load(file_in)

    if "default-labels" in data and "tags" in data["default-labels"]:
        return data["default-labels"]["tags"]
    return None



def show_tags(path):

    tags = get_tags(path)

    if tags:
        print("tags:", tags)
    else:
        print("No default tags")


def tag_list(str_tags):
    return [tag.strip() for tag in str_tags.split(",")]

def count_tags(folder_path: str):

    tagged_exercises = {}

    filenames = []
    for filename in os.listdir(folder_path):
        if filename.endswith(".json"):
            filenames.append(filename)
            str_tags = get_tags(os.path.join(folder_path, filename))
            tags = tag_list(str_tags)
            for tag in tags:
                path_list = tagged_exercises.get(tag,[])
                path_list.append(filename)
                tagged_exercises[tag] = path_list

    print("all:", len(filenames))
    for tag in tagged_exercises:
        print(tag, " -> ", len(tagged_exercises[tag]))
    
    


    

def test1():
    exercise_path = "data/exercises/rolemod1/result-rolemod1-120.json"
    with open(exercise_path, "rt") as file_in:
        data = json.load(file_in)
    print(data["question"])


def batch_add_tags(src_path, dst_path):

        existing_files = list(os.listdir(dst_path))
        
        for filename in os.listdir(src_path):
            full_path = os.path.join(src_path, filename)
            if not filename.endswith(".json") or not file_contains_exercise(full_path):
                continue

            if not filename in existing_files:
                print("labeling:", filename) 
                #ex_id = re_parse_id(filename)
                #print(filename, ex_id)
                src = os.path.join(src_path, filename)
                dst = os.path.join(dst_path, filename)
                tags = add_tags(src, dst)


def test2():
    """
    Tag a set of exercises given by their containing folder, and store the tags in a CSV at the same time.
    """
    
    src_path = "data/exercises/rolemod1"
    dst_path = "out/tags"

    
    with open(TAGS_PATH, "at") as file_out:
        csvwriter = csv.writer(file_out)

        #original_files = list(os.listdir(src_path))
        existing_files = list(os.listdir(dst_path))

        for filename in os.listdir(src_path):

            if not filename in existing_files:
                print("labeling:", filename) 
                #ex_id = re_parse_id(filename)
                #print(filename, ex_id)
                src = os.path.join(src_path, filename)
                dst = os.path.join(dst_path, filename)
                tags = add_tags(src, dst)
                csvwriter.writerow([filename, tags])
    pass

if __name__ == "__main__":
    parser = argparse.ArgumentParser(prog='tags')
    subparsers = parser.add_subparsers(help='subcommand help', dest="subcommand")
    parser_c = subparsers.add_parser('insert', help='raw help')
    parser_c.add_argument("filenamein")
    parser_c.add_argument("filenameout")
    parser_d = subparsers.add_parser('batch', help='batch help')
    parser_d.add_argument("srcpath")
    parser_d.add_argument("dstpath")
    parser_s = subparsers.add_parser('show', help='show help')
    parser_s.add_argument("path")
    parser_c = subparsers.add_parser('count', help='show help')
    parser_c.add_argument("folder")


    args = parser.parse_args()

    if args.subcommand == "insert":
        add_tags(args.filenamein, args.filenameout)
    if args.subcommand == "batch":
        batch_add_tags(args.srcpath, args.dstpath)
    if args.subcommand == "show":
        show_tags(args.path)
    if args.subcommand == "count":
        count_tags(args.folder)


