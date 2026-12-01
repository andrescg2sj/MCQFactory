import re
from mcqfactory.registry.registry import Registry
import os

def parse_id(full_path):
    _, filename = os.path.split(full_path)
    base, _ = os.path.splitext(filename)
    number = base[len("exercise"):]
    return number


ID_SEARCH = re.compile(r"[a-zA-Z\-_0-9]+[^0-9]([0-9]+)\.[a-zA-Z]+")


def re_parse_id(filename):
    #basename, ext = os.path.splitext(filename)
    #ex_id = basename[len("exercise"):]
    x = ID_SEARCH.match(filename)
    return x.groups(1)[0]


def search_exercise(exercise_id, reg : Registry):

    #reg = Registry(base_path)
    count = 0
    for file in reg.walk():
        ex_id = parse_id(file)
        #print("file='%s', ex_id='%s' exercise_id='%s' count=%d"%( file,ex_id,exercise_id, count))
        if ex_id == exercise_id:
            return file
        count += 1
    #print("debug: ex_id=%s count=%d"%(exercise_id,  count))
    return None

