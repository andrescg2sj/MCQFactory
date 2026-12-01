
import random

letters = [chr(x) for x in range(ord("a"), ord("z"))]

def random_char():
    #return ((ord("z") - ord("a")) + 1) * random.random() + ord("a")
    return random.choice(letters)


def random_word(min_len=2,max_len=10):
    num_letters = random.randint(2,8)
    word = "".join([random_char() for i in range(num_letters)])
    return word


def random_text(min_words=1, max_words=10):
    num_words = random.randint(min_words,max_words)
    words = []
    for i in range(num_words):
        word = random_word(2,8)
        words.append(word)
    return " ".join(words)

