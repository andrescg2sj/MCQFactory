

from mcqfactory.postproc.old_ideas import show_all_ideas, check_ideas, slides, write_all_ideas
import argparse


if __name__ == "__main__":

    parser = argparse.ArgumentParser(prog='ideas')
    subparsers = parser.add_subparsers(help='subcommand help', dest="subcommand")

    parser_s = subparsers.add_parser('show', help='')
    parser_s.add_argument("path")
    parser_chk = subparsers.add_parser('check', help='Check ideas')
    parser_chk.add_argument("path")
    parser_gf = subparsers.add_parser('write', help='Write all ideas')
    parser_sl = subparsers.add_parser('slides', help='')
    parser_sl.add_argument("path")
    parser_sl.add_argument("output")



    args = parser.parse_args()

    if args.subcommand == "show":
        #print("ideas:", len(ideas))
        show_all_ideas(args.path)
    elif args.subcommand == "check":
        #print("ideas:", len(ideas))
        check_ideas(args.path)
    elif args.subcommand == "write":
        #print("ideas:", len(ideas))
        write_all_ideas(args.path)
    elif args.subcommand == "slides":
        #print("ideas:", len(ideas))
        slides(args.path,args.output)
