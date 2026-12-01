import json

from mcqfactory.resources.digest import ExperimentSetDigest
import os

def get_num(filename):
    basename, ext = os.path.splitext(filename)
    pre, sep, num = basename.partition("-")
    return num

def make_digest():
    path = "out/20241121-123125"
    execreg = []
    results = []
    for filename in os.listdir(path):
        if filename.startswith("result"):
            results.append(filename)
        elif filename.startswith("execreg"):
            execreg.append(filename)

    digest = ExperimentSetDigest()
    execreg.sort()
    results.sort()
    print("exregs:", len(execreg))
    print("results:", len(results))
    count_diff = 0
    for exr, res in zip(execreg, results):
        exr_num = get_num(exr)
        res_num = get_num(res)
        print(exr, res)
        if exr_num == res_num:
            digest.add_register(os.path.join(path,exr), os.path.join(path, res))
        else:
            print("  different: %s %s" % (exr_num, res_num))
            count_diff+=1

    print("differences:", count_diff)
    digest.write(path)


def check_packed():
    path = "out/20241121-123125"
    warnings = 0
    for filename in os.listdir(path):
        if filename.startswith("result"):
            full_path = os.path.join(path, filename)
            print("testing:", full_path)
            with open(full_path, "rt") as file_in:
                data = json.load(file_in)
            if not "type" in data:
                print(f"Warning! no type in {filename}.")
                warnings += 1
                if data["type"] != "full-exercise":
                    print(f"Warning! Unexpected type in {filename}: {data["type"]}")
                    warnings += 1
    if warnings == 0:
        print("all files checked.")
    


if __name__ == "__main__":
    check_packed()
    
