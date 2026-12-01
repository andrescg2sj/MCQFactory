"""
See `generateexercises.py`

"""


from mcqfactory.exercises.organize import load_exercises_as_dict
from mcqfactory.generation.llmgen import ChatBot
from mcqfactory.postproc.parselogs import find_genlog_by_id
from mcqfactory.postproc.processlabels import get_comments, load_users_info
from mcqfactory.questions.questionio import load_questions_from_csv
from mcqfactory.generation.config import SYSTEM_ROLE
from mcqfactory.utils.text.basic import unescape

FORM_INSTRUCTIONS = "Escribe primero la pregunta, sin las opciones. Debajo, escribe [Respuesta:] y la respuesta correcta. Debajo, escribe tres distractores, cada uno precedido por la etiqueta [Distractor:]"



#A) comentarios, sin el prompt
ADD_PROMPT = """A continuación se adjuntan los comentarios sobre un ejercicio de programación que fue generado por un chatbot. 
Genera unas instrucciones para añadirlas al 'prompt' de ese chatbot, de tal forma que se eviten los errores señalados por dichos comentarios.

Comentarios:
"""

#B) incluir el prompt
MODIFY_PROMPT = """A continuación se adjunta el 'prompt' que se ha introducido en un chatbot para generar un ejercicio sobre programación. 
Se indican también los comentarios de quienes han revisado el ejercicio buscando errores. 
Genera un nuevo 'prompt' para el chatbot, de tal forma que se eviten los errores señalados por dichos comentarios al generar un nuevo ejercicio.

Prompt:
{prompt}

Comentarios:
    """



NEW_PROMPT = """Genera una pregunta de opción múltiple. La pregunta se referirá a un bloque de código de ejemplo que realiza una operación matemática simple. Debes generar el código junto con la pregunta y pedir al usuario que complete la línea que falta para mostrar el resultado de la operación. El objetivo de la pregunta es evaluar el aprendizaje de la siguiente idea: 1. La E/S básica en programación se refiere a la interacción del programa con el usuario a través de la entrada y salida de datos.

Es importante que la pregunta esté claramente definida y que los distractores no sean tan válidos como la respuesta correcta para que el ejercicio sea más efectivo.

"""

MODIFY_EXERCISE = """A continuación se indican una lista de comentarios sobre un ejercicio de programación, bajo la etiqueta "Comentarios:". 
Después se da el enunciado del ejercicio de programación, bajo la etiqueta "Enunciado:". Escribe un nuevo enunciado mejor, de forma que se solucionen los problemas indicados en los comentarios:

Comentarios:
{comments}

Enunciado:
{exercise}
"""

def test_request(prompt):
    print("---ask---")
    print(prompt)
    chatbot = ChatBot(system_role=SYSTEM_ROLE)
    answer = chatbot.ask(prompt)
    print("---answer----")
    print(answer)
    return answer

def add_comments(prompt, comments):
    for cmt in comments:
        prompt += "- "+ cmt + "\n"
    return prompt
    

def create_prompt(id_ex, users_info):
    comments = get_comments(id_ex, users_info)
    prompt = ADD_PROMPT
    return add_comments(ADD_PROMPT, comments)

def create_prompt_with_statement(prompt, comments):
    """
    Creates a prompt that modifies a previous exercise-generating-prompt, given some comments.
    """
    #comments = get_comments(id_ex, users_info)
    prompt = prompt.replace(FORM_INSTRUCTIONS, "").strip()
    new_prompt = MODIFY_PROMPT.format(**{"prompt":prompt})
    return add_comments(new_prompt, comments)



def load_genlog(id_ex):
    users_info = load_users_info()

    return find_genlog_by_id(id_ex)


def example_prompt_with_statement():

    id_ex = "76"
    genlog = load_genlog(id_ex)
    users_info = load_users_info()
    comments = get_comments(id_ex, users_info)
    return create_prompt_with_statement(unescape(genlog["prompt"]).strip(), comments)



def example_modify_raw_exercise(id_ex,execute=False):
    users_info = load_users_info()
    comments = get_comments(id_ex, users_info)
    genlog = load_genlog(id_ex)
    raw_exercise = unescape(genlog["answer"])
    #print(raw_exercise)
    text_comments = "\n".join(["- " + cmt for cmt in comments])
    prompt = MODIFY_EXERCISE.format(**{"comments":text_comments, "exercise":raw_exercise})
    
    #print(prompt)
    if execute:
        test_request(prompt)
    else:
        print(prompt)


    #exercise = = ""  
    
    #exercises = load_questions_from_csv()
    #exercises_dict = load_exercises_as_dict()
    #exercise = exercises_dict["76"]
    #print(exerci)

def test_modify_generator(): 

    #prompt = create_prompt("76",users_info)
    #prompt = example_prompt_with_statement()
    prompt = NEW_PROMPT + FORM_INSTRUCTIONS
    test_request(prompt)


def test_modify_exercise_from_id(id_ex,execute=False):
    users_info = load_users_info()
    comments = get_comments(id_ex, users_info)
    #genlog = load_genlog(id_ex)
    exercises = load_exercises_as_dict()
    exercise = exercises[id_ex]
    test_modify_exercise(exercise, comments, execute)

def test_modify_exercise(exercise, comments,execute=False):
    
    #raw_exercise = unescape(genlog["answer"])
    #print(raw_exercise)
    text_comments = "\n".join(["- " + cmt for cmt in comments])
    prompt = MODIFY_EXERCISE.format(**{"comments":text_comments, "exercise":exercise["question"]})
    
    #print(prompt)
    if execute:
        test_request(prompt)
    else:
        print(prompt)


SOLVING_PROMPT = """A continuación se indican una serie de comentarios sobre un ejercicio de programación. 
Escribe un prompt con las indicaciones que habría que incluir al generar el próximo ejercicio, para evitar los defectos indicados en los comentarios.


Comentarios:
"""

def gen_solving_instructions(comments):
    prompt = add_comments(SOLVING_PROMPT, comments)

    return test_request(prompt)

#236
#2024-09-24
TEST_INSTRUCTIONS = """Por favor, genera un ejercicio que requiera conocimientos básicos de programación en Python. Asegúrate de que la pregunta esté claramente relacionada con el lenguaje de programación Python y que no contenga distracciones que puedan confundir a los estudiantes."""

MODIFY_2 = """Genera un ejercicio basado en el ejemplo dado a continuación, según las siguientes instrucciones:

Instrucciones:
{instructions}

Ejemplo:
{example}
"""

def improve_from_id(id_ex, execute=False):
    users_info = load_users_info()
    comments = get_comments(id_ex, users_info)

    print("="*20)
    exercises = load_exercises_as_dict()
    exercise = exercises[id_ex]

    improve_exercise(exercise, comments,execute)

def improve_exercise(exercise,comments,execute=False):
    solver = gen_solving_instructions(comments)

    prompt = MODIFY_2.format(**{"instructions": solver, "example": exercise["question"]})

    #print(prompt)
    answer = None
    if execute:
        answer = test_request(prompt)
    return answer

