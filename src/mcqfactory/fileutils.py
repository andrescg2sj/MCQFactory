import os


def change_extension(filename, new_ext):
    base,_ = os.path.splitext(filename)
    if new_ext.startswith('.'):
        return base + new_ext
    return base + "." + new_ext

