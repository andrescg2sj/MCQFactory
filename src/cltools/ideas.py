
import csv
import argparse
import math
import os
from mcqfactory.exercises.old import parse_id
from mcqfactory.pipeline.storageutils import CSVStorageReader


def extract_idea(single_generation_csv : str):

    csr = CSVStorageReader(single_generation_csv)
    return csr.get("idea")


                
def store_ideas(folder:str, out_filename):
    with open(out_filename, "wt") as file_out:
        csvwriter = csv.writer(file_out)
        headers = ["number", "idea"]
        csvwriter.writerow(headers)
        for filename in os.listdir(folder):
            if filename.startswith("execreg") and filename.endswith(".csv"):
                num = parse_id(filename)
                idea_text = extract_idea(os.path.join(folder, filename))
                csvwriter.writerow([num, idea_text])
        


            

if __name__ == "__main__":


    parser = argparse.ArgumentParser(prog='ideas')
    subparsers = parser.add_subparsers(help='subcommand help', dest="subcommand")
    parser_s = subparsers.add_parser('single', help='extract ideas from a single file')
    parser_s.add_argument("path")
    parser_ff = subparsers.add_parser('fromfolder', help='extract ideas from a dataset in a folder')
    parser_ff.add_argument("folder")
    parser_ff.add_argument("output")

    #parser_gf.add_argument("profile", nargs="?")


    args = parser.parse_args()

    if args.subcommand == "fromfolder":
        store_ideas(args.folder, args.output)
    elif args.subcommand == "single":
        idea = extract_idea(args.path)
        print(idea)
    else:
        parser.print_help()
