
import csv

from mcqfactory.exercises.types import SingleAnswerMCQ
from mcqfactory.utils.text.basic import escape

class SerializableSAMCQ(SingleAnswerMCQ):

    def __init__(self, samcq : SingleAnswerMCQ):
        self.model_stamp = samcq.model_stamp
        self.question = samcq.question
        self.answer = samcq.answer
        self.distractors = samcq.distractors

 
 
    def data_row(self):
        keys=["model_stamp","question","answer"]
        row = [self.__dict__[key] for key in keys] + self.distractors
        row = list(map(lambda s: escape(s.strip()), row))
        return row


class MCQWwiter:

    def __init__(self, file_out):
        #self.file_out = file_out
        self.csvwriter = csv.writer(file_out)
        self.csvwriter.writerow(["id","stamp","question","answer","dist1","dist2","dist3"])

    def write(self, id, mcq : SingleAnswerMCQ):
        ser_mcq = SerializableSAMCQ(mcq)
        info = [id] + ser_mcq.data_row()
        self.csvwriter.writerow(info)

 