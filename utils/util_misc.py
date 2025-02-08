"""
Miscellaneous/debugging utilities for python scripts in the pipeline.
"""
import os
import pathlib as pl
import platform as pf

escape_dict={'\a':r'\a',
        '\b':r'\b',
        '\c':r'\c',
        '\f':r'\f',
        '\n':r'\n',
        '\r':r'\r',
        '\t':r'\t',
        '\v':r'\v',
        '\'':r'\'',
        '\"':r'\"',
        '\0':r'\0',
        '\1':r'\1',
        '\2':r'\2',
        '\3':r'\3',
        '\4':r'\4',
        '\5':r'\5',
        '\6':r'\6',
        '\7':r'\7',
        '\8':r'\8',
        '\9':r'\9'}

def print_args(args):
    print("Arguments:")
    for arg in vars(args):
        print(arg + ": " + str(getattr(args, arg)))
    print()

def print_check_files(file_list):
    """Print the path to each file in the list and check if the file exists."""
    for filename in file_list:
        print(str(filename) + ": " + str(os.path.exists(filename)))
    print()

def files_exist(file_list, paired_end=False):
    """Check if each file in the list exists."""
    missing_files = []
    for filename in file_list:
        if paired_end:
            if not os.path.exists(filename[0]):
                missing_files.append(filename[0])
            if not os.path.exists(filename[1]):
                missing_files.append(filename[1])
        elif not os.path.exists(filename):
            missing_files.append(filename)
    
    if len(missing_files) > 0:
        print("The following files could not be found:")
        for filename in missing_files:
            print(filename)

        print("Please check the paths to these files and try again.\nNote that paths cannot be Windows-style paths with backslashes (\\).")
        exit(1)
    elif len(file_list) == 0:
        print("No files were found.")
        exit(1)
    else:
        return True

def raw_string(text):
    """Returns a raw string representation of text
    credit: https://code.activestate.com/recipes/65211/"""
    new_string=''
    for char in text:
        try: new_string+=escape_dict[char]
        except KeyError: new_string+=char
    return new_string

def clean_path(path_str):
    if pf.system() == "Windows":
        path_str = raw_string(path_str)

    # NOTE: paths used as command line arguments cannot contain spaces, so check for spaces in the paths
    # and put single quotes around the paths if they contain spaces
    if " " in path_str:
        path_str = "'" + path_str + "'"
    return pl.Path(path_str)

