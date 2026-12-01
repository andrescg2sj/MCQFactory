
import argparse

#from mcqfactory.plineexamples.generationsetup import generate_full_set_by_name, test_process_slide
from mcqfactory.examples.setups.generationsetup import generate_full_set_by_name, test_process_slide


if __name__ == "__main__":

    parser = argparse.ArgumentParser(prog='launch-pl', help='pipeline laucher')
    subparsers = parser.add_subparsers(help='subcommand help', dest="subcommand")
    parser_st = subparsers.add_parser('slide-test-mod', help='raw help')
    parser_st.add_argument("path", nargs="?")
    parser_gf = subparsers.add_parser('generate-full', help='raw help')
    parser_gf.add_argument("profile", nargs="?")


    args = parser.parse_args()

    if args.subcommand == "slide-test-mod":
        test_process_slide(args.path)
    if args.subcommand == "generate-full":
        generate_full_set_by_name(args.profile)
