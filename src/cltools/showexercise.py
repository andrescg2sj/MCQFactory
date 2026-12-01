import argparse
import csv
import json
import os
import re
import sys

from mcqfactory.fileutils import change_extension
from mcqfactory.pipeline.storageutils import CSVStorageReader
from mcqfactory.utils.text.basic import SEPARATOR_LEN
from mcqfactory.postproc.reformat import exercise_to_Ramesh_et_al_2024, exercise_to_text, extract_code_block, format_exercises_to_csv
from mcqfactory.registry.disk_impl import load_exercise

EXERCISE_NAME_PATTERN = r"-([0-9]+).json"

def load_list(filename):
    with open(filename, "rt") as file_in:
        files = [line.strip() for line in file_in if (line.strip() != "" and not line.startswith("#"))]
    return files
    


def copy_filename(src_path, dst_folder, new_ext=None, suffix= ""):
    """
    src_path: full
    return: full path, with filename from src_path
    """
    _, filename = os.path.split(src_path)
    
    if new_ext is None and suffix == "":
        return os.path.join(dst_folder, filename)

    base, ext = os.path.splitext(filename)
    base += suffix

    #filename = change_extension(filename, new_ext)
    if new_ext is not None:
        if not new_ext.startswith("."):
            new_ext = "." +new_ext
        ext = new_ext

    filename = base + ext
    return os.path.join(dst_folder, filename)



def export_code_block(src_path, tgt_path):
    exercise = load_exercise(src_path)
    code_block = extract_code_block(exercise["question"])
    if code_block:
        if os.path.isdir(tgt_path):
            tgt_path = copy_filename(src_path, tgt_path,".py")
        with open(tgt_path, "wt") as file_out:
            file_out.write(code_block)

        

def export_blocks_from_list(dst_path : str, filenames_in : list, mimmicIndex = False):
    index = 0
    for filename in filenames_in:
        print("loading:", filename)
        if mimmicIndex:
            mt = re.search(EXERCISE_NAME_PATTERN, filename)
            if mt:
                index = int(mt.group(1))
        filename_out = "codeblock%02d.py" % index
        index +=1

        target = os.path.join(dst_path,filename_out)

        print("writing:", target)
        export_code_block(filename, target)

def export_code_blocks_from_digest(digest_filename:  list):
    location, filename = os.path.split(digest_filename)


    tgt_folder = os.path.join(location, "code")
    os.makedirs(tgt_folder,exist_ok=True)


    with open(digest_filename,"rt") as file_in:
        data = json.load(file_in)

    
    filenames = [item["result"] for item in data]
    export_blocks_from_list(tgt_folder, filenames)


def test_pattern(tokens):
    for token in tokens:
        x = re.search(EXERCISE_NAME_PATTERN,token)
        if x:
            print(token," -> ",x.group(1))
        else:
            print(token, " (not found)")


def guess_log_path(exercise_path):
    location, filename = os.path.split(exercise_path)
    base, _ = os.path.splitext(filename)
    if base.startswith("result-"):
        base = base[len("result-"):]

    log_filename = "execreg-"+base + ".csv"
    log_path = os.path.join(location, log_filename)
    return log_path

def show_prompt(exercise_path):
    log_path = guess_log_path(exercise_path)
    if log_path and os.path.exists(log_path):
        #open as CSV
        with open(log_path,"rt") as file_in:
            reader = csv.reader(file_in)
            for row in reader:
                tstamp, name, key, value = row
                if key == "ex-gen/request":
                    print("Prompt for", exercise_path)
                    print(value)
                    return


def reformat_exercises(input_folder, output_folder, format="text"):
    os.makedirs(output_folder, exist_ok=True)

    for filename in os.listdir(input_folder):
        if filename.endswith(".json"):
            input_path = os.path.join(input_folder, filename)
            exercise = load_exercise(input_path)

            if format == "text":
                text = exercise_to_text(exercise)
                output_path = copy_filename(input_path, output_folder, ".txt")
                with open(output_path, "wt") as file_out:
                    file_out.write(text)
            elif format == "ramesh2024":
                ramesh_exercise = exercise_to_Ramesh_et_al_2024(exercise)
                output_path = copy_filename(input_path, output_folder, suffix = "_rms")
                with open(output_path, "wt") as file_out:
                    json.dump(ramesh_exercise, file_out, indent=2)
            else:
                print("Unknown format:", format)


if __name__ == "__main__":

    parser = argparse.ArgumentParser(prog='showexercise')
    subparsers = parser.add_subparsers(help='subcommand help', dest="subcommand")
    parser_s = subparsers.add_parser('single', help='Show a single exercise in plain text')
    parser_s.add_argument("filenamein")
    parser_pt = subparsers.add_parser('prompt', help='Finds and shows the prompt used to generate an exercise')
    parser_pt.add_argument("filenamein")
    parser_c = subparsers.add_parser('tocsv', help='Convert exercise files to CSV format')
    parser_c.add_argument("filenameout")
    parser_c.add_argument("-l", "--list", nargs="+", help="Filenames contained in a separate file")

    parser_c.add_argument("filenames", nargs="*")
    parser_l = subparsers.add_parser('list', help='List exercises in plain text')
    parser_l.add_argument("filenames", nargs="+")
    parser_cb = subparsers.add_parser('codeblock', help='Export code blocks from exercises')
    parser_cb.add_argument("dstpath", nargs="?")
    parser_cb.add_argument("filenamein", nargs="?")
    parser_cb.add_argument("-d", "--digest")
    parser_cb.add_argument("-l", "--list", nargs="+")
    parser_cb.add_argument("-m", "--mimmic", action="store_true", help="mimmic index from source filename")
    parser_tt = subparsers.add_parser('test', help='list help')
    parser_tt.add_argument("filenames", nargs="*")
    parser_er = subparsers.add_parser('execreg', help='Show execution register')
    parser_er.add_argument("filenamein")
    parser_er.add_argument("-k","--key")
    parser_er.add_argument("-n","--number",default=-1,type=int)

    parser_er = subparsers.add_parser('reformat', help='Change the format of exercise files in a folder')
    parser_er.add_argument("input_folder")
    parser_er.add_argument("output_folder")
    parser_er.add_argument("-f", "--format", choices=["text","ramesh2024"], default="text")

    args = parser.parse_args()

    if args.subcommand == "single":
        exercise = load_exercise(args.filenamein)
        text = exercise_to_text(exercise)
        print(text) 
    elif args.subcommand == "prompt":
        show_prompt(args.filenamein)

    elif args.subcommand == "tocsv":
        # files to CSV

        if args.list:
            filenames = load_list(args.list)
            format_exercises_to_csv(filenames, args.filenameout)
        else:
            format_exercises_to_csv(args.filenames, args.filenameout)

    elif args.subcommand == "list":
        for filename in args.filenames:
            print(f"{filename}:")
            exercise = load_exercise(filename)
            print(exercise_to_text(exercise))
            print("-"*SEPARATOR_LEN)

    elif args.subcommand == "codeblock":
        if args.digest:
            export_code_blocks_from_digest(args.digest)
            pass
        else:
            print("dstpath:", args.dstpath)
            #print("filenames:", args.filenamesin)
            if args.list:
                #dstpath is a folder
                export_blocks_from_list(args.dstpath, args.filenamesin, args.mimmic)
            else:
                #dstpath is a full path or a folder
                export_code_block(args.filenamein, args.dstpath)
                

        pass
    elif args.subcommand == "execreg":
        #sreader = CSVStorageReader.load(args.filenamein)
        sreader = CSVStorageReader(args.filenamein)
        if args.key is not None:
            print("value:", sreader.get(args.key))
        else:
            sreader.show(args.number)
    elif args.subcommand == "test":
        test_pattern(args.filenames)
    elif args.subcommand == "reformat":
        reformat_exercises(args.input_folder, args.output_folder, args.format)
    else:
        parser.print_help()