import sys
import json


def format(content):
    if type(content) == list:
        for item in content:
            print(item)
    else:
        print(content)

def show_raw_content(filename):
    #
    # load
    with open(filename, "rt") as file_in:
        data = json.load(file_in)
    
    format(data["content"])

if __name__ == "__main__":


    filename = sys.argv[1]

    show_raw_content(filename)
    pass