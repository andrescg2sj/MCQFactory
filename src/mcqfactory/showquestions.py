import csv

from mcqfactory.fileutils import change_extension
from mcqfactory.exercises.types import SingleAnswerMCQ
from mcqfactory.questions.question import generate_dict_options
from mcqfactory.questions.questiongen import format_html_exercise
from mcqfactory.questions.questionio import dict_from_row

class MCQReader:

    def __init__(self):
        pass

    def MCQ_from_row(self, row):
        data = dict_from_row(self.headers, row) 
        data["distractors"] = [data["dist1"],data["dist2"],data["dist3"]]
        return SingleAnswerMCQ(data["stamp"], data)


    def read(self,filename):
        with open(path,"rt") as file_in:
            csvreader = csv.reader(file_in)

            self.headers = next(csvreader)
            print("headers:",self.headers)
            
            mcqs = []
            for row in csvreader:
                mcq = self.MCQ_from_row(row)
                mcqs.append(mcq)
        return mcqs


def MCQ_to_HTML(mcq,form_id="_", question_id="q1"):
    options = generate_dict_options(mcq.answer,mcq.distractors)
    return format_html_exercise(mcq.question, question_id, form_id, options)

def solution_html(mcq):
    html = f"""
    <p>{mcq.question}</p>
    <p><strong>Respuesta:</strong> {mcq.answer}</p>
    <p>Distractores</p>
    <ul>
    """
    dists = "<li>" + "</li>\n<li>".join(mcq.distractors) + "</li>"
    return html + dists +"</ul>"



if __name__ == "__main__":

    #path = "slide-quest-20240904-121538.csv"
    path = "slide-quest-20240904-145131.csv"
    
    reader = MCQReader()
    mcqs = reader.read(path)
    count = 0
    #output_filename = "questions.htm"
    output_filename = "out/sol-"+change_extension(path, "htm")
    with open(output_filename,"wt") as file_out:
        file_out.write("<html><body>")
        for mcq in mcqs:
            question_id = "%d"%count
            count +=1
            #file_out.write(MCQ_to_HTML(mcq,question_id=question_id))
            file_out.write(f"<h1>Question {count}</h1>")
            file_out.write(solution_html(mcq))
        
        file_out.write("</body></html>")
