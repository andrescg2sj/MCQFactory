import csv
from math import floor
from mcqfactory.postproc.parselogs import BASELINE_LOG
from mcqfactory.utils.text.basic import unescape


def parse_main_ideas(raw_content):
    content = unescape(raw_content)

    main_ideas = content
    #slide_count+=1
    parts = main_ideas.split("\n")
    # see ExerciseGenerator
    return [paragraph.strip() for paragraph in parts if paragraph.strip() != ""]

def check_ideas_list_bug1(path=BASELINE_LOG, version="0.3.4"):
    """
    returns a list of all the generating ideas.

    This function is written for a special range of execution registers, 
    where the 'code' mistakenly included the entire 'idea'.
    """
    ideas = []
    from_main = []

    idea_count = 0
    MAIN_TAG = "main-ideas/answer"

    sub_index = 0
    HEAD = "gen-ex_i"
    TAIL = "/answer"
    
    slides = 0
    
    print("MAIN_TAG:", MAIN_TAG)
    with open(path, "rt") as file_in:
        csvreader = csv.reader(file_in)
        for row in csvreader:
            code = row[2]
            if code == MAIN_TAG:
                if idea_count > 0:
                    print("ideas read:",len(ideas))
                    print("  idea_count:", idea_count)
                main_ideas = parse_main_ideas(row[3])
                from_main = from_main + main_ideas
                idea_count = len(main_ideas)
                #print("hit:", MAIN_TAG)
                sub_index = 0
                slides += 1
            if code.startswith(HEAD) and code.endswith(TAIL):
                 
                if sub_index % 3 == 0:
                    text = code[len(HEAD):]
                    j = text.rfind("_")
                    mode = text[j+2:-len(TAIL)]
                    num_mode = int(mode)
                    #print("mode:", mode)
                    text = text[:j]
                    idea_index = floor(sub_index/3)
                    if text.strip() != main_ideas[idea_index].strip():
                        print("  form code:", text)
                        print("  form ansr:", main_ideas[idea_index])
                    ideas.append(text)
                    idea_count -= 1
                sub_index += 1

    print("slides:", slides)
    print("idea_count:", idea_count)
    print("ideas:", len(ideas))
    print("from main:", len(from_main))
    return ideas


def get_ideas_list_bug1(path=BASELINE_LOG, version="0.3.4"):
    """
    returns a list of all the generating ideas.

    This function is written for a special range of execution registers, 
    where the 'code' mistakenly included the entire 'idea'.
    """
    ideas = []
    exercise_count = 0
    sub_index = 0


    MAIN_TAG = "main-ideas/answer"

    HEAD = "gen-ex_i"
    TAIL = "/answer"
    
    print("MAIN_TAG:", MAIN_TAG)
    with open(path, "rt") as file_in:
        csvreader = csv.reader(file_in)
        for row in csvreader:
            code = row[2]
            #if code == MAIN_TAG:
                
                #ideas = ideas + parse_main_ideas(row[3])
                #print("hit:", MAIN_TAG)
                #sub_index = 0
            if code.startswith(HEAD) and code.endswith(TAIL):
                text = code[len(HEAD):]
                j = text.rfind("_")
                text = text[:j]
                ideas.append(text)
    return ideas

