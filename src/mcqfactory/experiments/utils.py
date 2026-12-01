from mcqfactory.utils.utils import gen_timestamp


import os

def get_output_folder(folder_name : str):
    tgt_folder = os.path.join("out/", folder_name)
    if not os.path.isdir(tgt_folder):
        os.makedirs(tgt_folder)
    return tgt_folder

def gen_tstamp_folder():
    tstamp = gen_timestamp()
    return get_output_folder(tstamp)
