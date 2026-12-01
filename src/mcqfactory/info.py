#!/usr/bin/python3


import argparse

from mcqfactory.exercises.organize import load_exercises_as_dict
from mcqfactory.postproc.loadlabels import load_all_comment_tags
from mcqfactory.postproc.processlabels import comparative_stats, get_comments, load_users_info, show_basic_stats
from mcqfactory.postproc.processlabels import show_comments_for_category_n

def show_comments_for_id(ex_id):
    users_info = load_users_info()
    comments = get_comments(ex_id, users_info)
    for cmt in comments:
        print(cmt)

def show_exercise_for_id(ex_id):
    #users_info = load_users_info()
    #comments = get_comments(ex_id, users_info)
    #for cmt in comments:
    #    print(cmt)
    exercises = load_exercises_as_dict()
    exercise = exercises[ex_id]
    print(exercise["question"])
    for opt in exercise["options"]:
        print("  %s (%.1f): %s" %(opt["label"], opt["score"], opt["text"]))

def show_category(commentid):
    comment_tags = load_all_comment_tags()
    users_info = load_users_info()

    show_comments_for_category_n(commentid,comment_tags,users_info)


def show_stats():
    users_info = load_users_info()
    for u_info in users_info:
        show_basic_stats(u_info)

if __name__ == "__main__":

    parser = argparse.ArgumentParser(prog='mcq-server-info',
                    description='Show statistics and info')
    
    parser.add_argument('--comments',type=str, required=False)
    parser.add_argument('--exercise',type=str, required=False)
    parser.add_argument('--category',type=str, required=False)
    parser.add_argument('--stats', action="store_true")
    parser.add_argument('--compare', action="store_true")

    args = parser.parse_args()

    if args.comments:
        ex_id = args.comments
        print("ex id:", ex_id)
        show_comments_for_id(ex_id)
    elif args.exercise:
        ex_id = args.exercise
        print("ex id:", ex_id)
        show_exercise_for_id(ex_id)
    elif args.category:
        commentid = int(args.category)
        print("category n#:", commentid)
        show_category(commentid)
    elif args.stats:
        show_stats()
    elif args.compare:
        comparative_stats()
        pass