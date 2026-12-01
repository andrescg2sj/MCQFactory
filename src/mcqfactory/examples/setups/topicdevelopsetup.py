

import csv
from mcqfactory.examples.pipelines.topicdeveloper import TopicDeveloper
from mcqfactory.examples.pipelines.topicdeveloper import ListParser
from mcqfactory.utils.text.basic import load_list

import sys


def develop_setup(filename_in, filename_out):
    topics = load_list(filename_in)


    pline = TopicDeveloper("topic-dev1")
    
    consumer =ListParser()
    with open(filename_out, "wt") as file_out:
        csvwriter = csv.writer(file_out)
        for topic in topics:
            print("topic:", topic)
            pline.run({"topic": topic}, consumer)
            
            for item in consumer.items:
                print("item:",item)
                csvwriter.writerow([topic, item])

    #Write: consumer.items

def develop_second_level():
    #TODO
    pass

if __name__ == "__main__":
    filename_in = sys.argv[1]
    filename_out = sys.argv[2]
    develop_setup(filename_in, filename_out)
    #items = ListParser.parse_items("hello\nWorld")
    #print(list(items))
