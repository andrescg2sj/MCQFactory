
import json

def load_user_profile(filename):
    with open(filename, "r") as file_in:
        return json.load(file_in)
    
    