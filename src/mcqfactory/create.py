"""
This is an utility to create test files containing different types of resources,
for example exercises.
"""


from datetime import datetime
import argparse
import json

from mcqfactory.exercises.contentformat import build_optimized_raw_content


if __name__ == "__main__":

    parser = argparse.ArgumentParser(prog='create')
    subparsers = parser.add_subparsers(help='subcommand help', dest="subcommand")
    parser_a = subparsers.add_parser('raw', help='raw help')
    parser_a.add_argument('-f', '--filename', help='precursor help')
    parser_a.add_argument('content', help='text help')
    parser_a.add_argument('optimizer', default="_dummy", nargs="?", help='optimizer help')
    parser_a.add_argument('precursor', default="_none",  nargs="?", help='precursor help')

    args = parser.parse_args()
    
    if args.subcommand == "raw":
        now = datetime.now()
        data = build_optimized_raw_content(args.content, args.optimizer, args.precursor, now)
        with open(args.filename, "wt") as file_out:
            json.dump(data, file_out)

        
