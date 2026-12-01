import argparse
import csv

from mcqfactory.utils.text.basic import unescape
from mcqfactory.utils.text.basic import separator


def show_iterations(filename):
    """
    Expected filename format:
    
    """
    with open(filename, "rt") as file_in:
        csvreader = csv.reader(file_in)
        for row in csvreader:
            print("rate:", row[1])
            print("instructions:")
            print(row[0])
            print(separator())

def show_backup(filename):

    with open(filename, "rt") as file_in:
        csvreader = csv.reader(file_in)
        for row in csvreader:
            timestamp, name,param, content = tuple(row)
            print("timestamp:", timestamp)
            print("name:", name)
            print("param:", param)
            print("content:")
            print(unescape(content))
            print(separator())



if __name__ == "__main__":

    parser = argparse.ArgumentParser(description="Tools associated with automatic reviewers.")
    subparsers = parser.add_subparsers(dest="subcommand")
    si_prs = subparsers.add_parser("showiter")
    si_prs.add_argument("filename", help="The filename where the summary of the execution was stored.")
    sb_prs = subparsers.add_parser("showbk")
    sb_prs.add_argument("filename", help="The filename where the summary of the execution was stored.")
    subparsers.add_parser("optimize")

    args = parser.parse_args()

    if args.subcommand == "showiter":
        show_iterations(args.filename)
    elif args.subcommand == "showbk":
        show_backup(args.filename)
