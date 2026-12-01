
import tempfile
import unittest

from mcqfactory.registry.registry import Registry
import os
import random

TEST_PATH = "data/test/exercises"

TEMP_ROOT = "data/test/tmp"

def write_files(folder, num_files:int):
    for i in range(num_files):
        path = os.path.join(folder,f"file{i}.txt")
        with open(path,"wt") as file_out:
            print(i,file=file_out)
    


def random_tree(folder, num_leaves: int):
    """Creates a random tree of files and folders in the given folder.
    """
    count  = num_leaves

    num_folders = random.randint(0, int(count/2))

    for i in range(num_folders):
        target_path= os.path.join(folder, f"folder{i}")
        os.mkdir(target_path)
        num_files = random.randint(1, count)
        random_tree(target_path, num_files)
        count -= num_files
        if count == 0:
            return

    write_files(folder,count)
    




class TestRegistry(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory(dir=TEMP_ROOT)
        os.makedirs(os.path.join(self.temp_dir.name, "exercises"))


    def tearDown(self):
        self.temp_dir.cleanup()



    def test_walk(self):
        TEST_NUM_FILES = 10

        random_tree(self.temp_dir.name, TEST_NUM_FILES)

        reg = Registry(self.temp_dir.name)
        files = list(reg.walk())
        self.assertLessEqual(TEST_NUM_FILES, len(files))

    def test_load_exercise(self):
        registry = Registry(TEST_PATH)
        path = "folder1/exercise-20241022-122546.json"
        exercise = registry.load_exercise(path)
        self.assertFalse(exercise == None)
        self.assertIn("question", exercise)
        self.assertIn("type", exercise)
        self.assertIn("options", exercise)
        #print(exercise)
