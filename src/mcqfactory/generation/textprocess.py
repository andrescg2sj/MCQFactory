


def build_question(text):
    ANS_TAG = "[Respuesta:]"
    DIST_TAG = "[Distractor:]"

    question, _, text = text.partition(ANS_TAG)
    answer, _, text = text.partition(DIST_TAG)
    
    distractors = []
    sep = DIST_TAG
    while sep != "":
        dist, sep, text = text.partition(DIST_TAG)
        distractors.append(dist.strip())
    data = dict()
    data["question"] = question.strip()
    data["answer"] = answer.strip()
    data["distractors"] = distractors
    return data

