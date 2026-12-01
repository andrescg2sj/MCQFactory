
import argparse
from mcqfactory.exercises.contentformat import file_contains_exercise
from mcqfactory.resources.digest import ExperimentSetDigest

import os

from mcqfactory.postproc.resources import CORRECT_EXERCISES, ERROR_EXERCISES

from mcqfactory.exercises.old import re_parse_id
import pathlib

from mcqfactory.resources.digest import DigestRegister

def filenames_dicts(src_folder):
    exec_regs = {}
    results = {}
    for filename in os.listdir(src_folder):
        ex_id = re_parse_id(filename)
        path = os.path.join(src_folder, filename)
        if filename.endswith(".csv"):
            exec_regs[ex_id] = path
        elif filename.endswith(".json"):
            results[ex_id] = path

    return exec_regs, results

def fix_digest(out_filename, src_folder):

    exec_regs, results = filenames_dicts(src_folder)

    digest = ExperimentSetDigest()

    exercises = CORRECT_EXERCISES + ERROR_EXERCISES
    for ex_id in exercises:
        digest.add_register(exec_regs[ex_id], results[ex_id])
    digest.write(filename=out_filename)
    print("Writing:", digest.digest_filename)


def check_filenames(src_folder):
    all_ids = {}
    for filename in os.listdir(src_folder):
        ex_id = re_parse_id(filename)
        all_ids[ex_id] = all_ids.get(ex_id, 0) + 1
    
    found_ids = set(all_ids.keys())
    expected_ids = set(CORRECT_EXERCISES + ERROR_EXERCISES)

    inter = found_ids.intersection(expected_ids)
    unexpected = found_ids.difference(inter)
    not_found = expected_ids.difference(inter)
    print("Unexpected:", unexpected)
    print("Not found:", not_found)
    assert(found_ids == expected_ids)
    
def test_parse_id():
    filenames = ["xecreg-rolemod1-334.csv", "result-rolemod1-236.json"] 
    expected_ids = ["334", "236"]
    for correct_id, fname in zip(expected_ids, filenames):
        ex_id = re_parse_id(fname)
        if ex_id != correct_id:
            print("expected: %s found %s" % (correct_id, ex_id))


def create_task_list(digest_filename, out_filename, virtual_location):
    digest = ExperimentSetDigest.load(digest_filename)

    for filename in digest.get_results():
        virtual_path = os.path.join(virtual_location, filename)


def create_digest(folder, package):
    digest = ExperimentSetDigest(package_name=package)
    
    for filename in os.listdir(folder):
        path = os.path.join(folder, filename) 
        if filename.endswith(".json") and file_contains_exercise(path):
            reg = DigestRegister(None, path)
            digest.add_register(register=reg)
    digest.write(folder)


            

def test_join():
    virtual_loc = "data/exercises/andres/rolemod1"
    loc = pathlib.PosixPath(virtual_loc)
    full = loc.joinpath("result160.json")
    print("full path:", full)
    


if __name__ == "__main__":
    parser = argparse.ArgumentParser(prog='fixdigest')
    subparsers = parser.add_subparsers(help='subcommand help', dest="subcommand")
    parser_c = subparsers.add_parser('create', help='raw help')
    parser_c.add_argument("path")
    parser_c.add_argument("-p","--package")
    parser_t = subparsers.add_parser('test', help='raw help')
    parser_r = subparsers.add_parser('rempath', help='Remove relative paths')
    parser_r.add_argument("path")
    parser_s = subparsers.add_parser('show', help='Show contents of a digest')
    parser_s.add_argument("path")

    args = parser.parse_args()

    if args.subcommand == "create":
        create_digest(args.path, args.package)
    elif args.subcommand == "test":
        test_join()
    elif args.subcommand == "rempath":
        digest = ExperimentSetDigest.load(args.path)

        rem = digest.without_paths()
        rem.write(filename=args.path)

    elif args.subcommand == "show":
        digest = ExperimentSetDigest.load(args.path)
        for register in digest.registers:
            print("result:", register["result"])
            print("exec.reg:", register["register"])

    else:
        parser.print_help()



    #check_filenames("out/20241203-131359")
    #fix_digest("out/digest-20241203-131359.json", "out/20241203-131359")
    
    #test_parse_id()
    pass