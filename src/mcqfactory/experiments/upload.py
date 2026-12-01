
import argparse
import json
import os
import pathlib

from mcqfactory.exercises.types import SingleAnswerMCQ
from mcqfactory.network.client import UserConnection
from mcqfactory.resources.digest import ExperimentSetDigest
import requests
from datetime import datetime
from mcqfactory.exercises.contentformat import build_exercise_register_ex

DEFAULT_PORT = 8080

def add_task(connection, path, assign,form):
    url = connection.get_url() + f"addtask?username={assign}&path={path}"
    if form:
        url += f"&form={form}"
    r = requests.get(url)
    print(r.text)

def add_all(connection, digest_filename, assign, form,virtual_location):
    digest = ExperimentSetDigest.load(digest_filename)

    for path in digest.get_results():
        basepath, filename = os.path.split(path)
        loc = pathlib.PosixPath(virtual_location)
        full_path = loc.joinpath(filename)
        print("path:", full_path)
        add_task(connection, full_path, assign, form)
    pass

def test_tags(connection : UserConnection = None, assign : str = None, form : str = None):
    exercise = {"question": "¿Cuántos son 1 + 1?", "answer": "2", "distractors": ["1","3", "4"]}
    samcq = SingleAnswerMCQ("fingerprint", exercise)
    ed = samcq.dict_with_labelled_options()
    pack = build_exercise_register_ex(ed, "test-pipeline", "0000000", datetime.now())
    #TODO: añadir tags
    pack["default-labels"] = {"tags": "operaciones, variables"}
    filename = "out/test-tags.exercise.json"
    with open(filename, "wt") as file_out:
        json.dump(pack, file_out)
    
    if connection:
        connection.upload_result(filename, assign, form) 


def reset_pass(username, connection : UserConnection):
    url = connection.get_url() + "reset"
    print("URL:", url)
    result = requests.post(url, data = {"username": username, "adminname": connection.username, "adminpass": connection.password})
    print(result)
    print(result.text)

def upload_all(digest: ExperimentSetDigest, connection : UserConnection):


    for reg in digest.registers:
        exec_reg = reg["register"]
        filename_out = reg["result"]
        connection.upload_execution_register(exec_reg)
        connection.upload_result(filename_out)

    pass

if __name__ == "__main__":
    
    parser = argparse.ArgumentParser(prog='upload')
    subparsers = parser.add_subparsers(help='subcommand help', dest="subcommand")
    parser_g = subparsers.add_parser('digest', help='digest help')
    parser_r = subparsers.add_parser('result', help='result help')
    parser_e = subparsers.add_parser('execution', help='execution help')
    parser_t = subparsers.add_parser('addtask', help='addtask help')
    parser_rs = subparsers.add_parser('reset', help='reset help')
    parser_rs.add_argument('username')
    parser_rs.add_argument('adminname')
    parser_rs.add_argument('adminpass')
    parser_a = subparsers.add_parser('addall', help='addall help')
    parser_a.add_argument('-l', '--location', help='virtual location help', default="")
    parser_tt = subparsers.add_parser('testtags', help='testtags help')

    for subparser in [parser_g, parser_r, parser_a, parser_e, parser_t]:
        subparser.add_argument('filename', help='text help')
    parser.add_argument('-d', '--domain', help='domain help', default="localhost")
    parser.add_argument('-p', '--port', help='port help', type=int, default=DEFAULT_PORT)
    parser.add_argument('-a', '--assign', help='assign help')
    parser.add_argument('-f', '--form', help='form help')
    parser.add_argument('-u', '--username', help='username help', default="testuser")
    parser.add_argument('-w', '--password', help='password help', default="testtest")

    args = parser.parse_args()

    
    port_num = args.port
    if args.assign:
        print("assign:", args.assign)
    if args.form:
        print("form:", args.form)
    connection = UserConnection(args.username, args.password, args.domain, port_num)
    if args.subcommand == "digest":
        digest = ExperimentSetDigest.load(args.filename)
        digest.upload(connection)
    elif args.subcommand == "reset":
        connection = UserConnection(args.adminname, args.adminpass, args.domain, port_num)

        reset_pass(args.username, connection) 
    elif args.subcommand == "result":
        connection.upload_result(args.filename, args.assign, args.form) 
    elif args.subcommand == "execution":
        connection.upload_execution_register(args.filename, args.assign, args.form) 
    elif args.subcommand == "addtask":
        #connection
        add_task(connection,  args.filename, args.assign, args.form)
    elif args.subcommand == "addall":
        #connection
        add_all(connection, args.filename, args.assign, args.form, args.location)
    elif args.subcommand == "testtags":
        test_tags(connection, args.assign, args.form)
        #test_tags()
        pass