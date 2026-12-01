


from mcqfactory.examples.autorev.classifier import REVIEW_DATA
from mcqfactory.examples.autorev.ctmarsetup import ReviewResult
from mcqfactory.examples.autorev.exerciseeviewer import ExerciseReviewer
from mcqfactory.postproc.report.tables import Table


def get_review_results(username, field_id):
    table = Table.from_csv(REVIEW_DATA)
    part = table.get_columns(["exercise",field_id, "username"])
    selected = part.filter("username", username)
    assert selected.headers() == ["exercise", field_id, "username"], "Wrong column order"
    results = []
    for row in selected.rows():
        rr = ReviewResult(row[0], row[1])
        results.append(rr)

    return results

def create_reviewer(field_desc, reviewer_name) -> ExerciseReviewer:
    
    prompt_head = f"""Voy a darte un ejercicio de programación. Es una pregunta de opción mútiple, 
como las que se realizarían en un curso de programación. El ejercicio incluye la pregunta, 
junto con la respuesta que se supone que es correcta, y los distractores.
Tu tarea es indicar si el ejercicio dado cumple o no la siguiente propiedad: {field_desc}
    
"""
    
    user_prompt = prompt_head + """

El ejercicio que debes analizar es el siguiente:

{formatted_exercise}
"""

    reviewer = ExerciseReviewer(name=reviewer_name,user_prompt=user_prompt)
    return reviewer
    
def profile(username, field_id, field_desc):
    results = get_review_results(username, field_id)

    # create reviewer
    autorev_name = f"autorev-{field_id}-{username}"
    reviewer = create_reviewer(field_desc,autorev_name)
    
    #run
    #TODO: see CustomSetup in ctmarsetup.py

    #optimize?
    pass

if __name__ == "__main__":

    formname = "round2"

    # load username, field
    username = "test-user" #See devel repo
    field_id = "wrong-proposed"

    # get field description for field_id
    # - load form, etc
    field_desc = ""#TODO
    
    profile(username, field_id, field_desc)

