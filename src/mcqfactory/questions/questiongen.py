
from mcqfactory.questions.questionio import new_form_id, random_exercise, store_form_as_new
from mcqfactory.stubanswer import random_text

from mcqfactory.questions.question import form_ids, generate_dict_options, next_id

html_template = """
    <p>{question}</p>
    <form method="post" action="{action}" >
    <p>id = {formID}</p>
    <input type="hidden" name="form_id" value="{formID}">
      <ul>
	<li><input type="radio" name="{questionID}" value="A">{A}</input></li>
	<li><input type="radio" name="{questionID}" value="B">{B}</input></li>
	<li><input type="radio" name="{questionID}" value="C">{C}</input></li>
	<li><input type="radio" name="{questionID}" value="D">{D}</input></li>
      </ul>
      <input type="submit" value="Submit">
    </form>
"""

    

def create_exercise():
    # TODO: include name or 'id' in exercise?
    exercise = {"question": random_text(5,10), 
                "answer": random_text(1,5),
                "distractors" : [random_text(1,5) for i in range(3)]}
    return exercise



def form_to_html(form):
    exercise = form["exercise"]
    options = exercise["options"]
    form_id = form["form_id"]
    return format_html_exercise(exercise["question"], "q1", form_id, options)


def exercise_to_html(exercise):
    form_id = new_form_id()
    options = generate_dict_options(exercise["answer"], exercise["distractors"])
    #store_form_as_new(exercise)
    return format_html_exercise(exercise["question"], "q1", form_id, options)


def create_html_exercise():

    exercise = create_exercise()
    return exercise_to_html(exercise)



def format_html_exercise(question, questionID, form_id, options,action="check"):
    """
    option_1 = {"text": "option 1", "score": 1}
    options: {"A": option_1, "B": option_2, ...}
    """
    values = dict()
    #options = exercise["opti"]
    for key in ["A","B","C","D"]:
        values[key] = options[key]["text"]
    values["question"] = question
    values["questionID"] = questionID
    values["formID"] = form_id
    values["action"] = action
    #print("x")
    #print(values["question"])
    return html_template.format(**values)




if __name__ == "__main__":
    form = random_exercise()
    print(form_to_html(form))

