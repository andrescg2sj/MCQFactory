
import re
import csv


DEFAULT_IDEA_COLUMN=1

def load_ideas(filename, has_header=True, column_index=DEFAULT_IDEA_COLUMN, column_name=None):
    """
    
    Parameters:

        - column_name: Used if has_header = True. Overrides column_index.
    """

    with open(filename, "rt") as file_in:
        csvreader = csv.reader(file_in)

        if has_header:
            headers = next(csvreader)
            if column_name is not None:
                i = headers.index(column_name)
                if i == -1:
                    raise ValueError("File does not have column named:" + column_name)
                column_index = i


        for row in csvreader:
            idea = row[column_index]
            yield idea


def load_topics_as_dict(filename):
    previous_topic = None
    topics = []
    with open(filename, "rt") as file_in:
        csvreader = csv.reader(file_in)
        headers = next(csvreader)
        for row in csvreader:
            topic = row[0]
            idea =  row[1]
            if not previous_topic or previous_topic != topic:
                current_topic = {"topic":topic, "ideas":[idea]}
                topics.append(current_topic)
            else:
                current_topic["ideas"].append(idea)
            previous_topic = topic
    return topics