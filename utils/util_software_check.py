"""
Author: Tom Wolfe
  - Lee Lab, University of Massachusetts, Lowell

This script checks that all required software is installed and available via
the command line. 

software required : command name:
  - Genrich : Genrich
  - Bowtie2 : bowtie2
  - Samtools : samtools
  - FASTQC : fastqc
  - MultiQC : multiqc
  - Trim Galore : trim_galore
  - IDR : idr
  - Julia : julia

If Julia is installed, this script will also check that the required packages
are installed, and will attempt to install them if they are not.
"""

import os
import subprocess as sp
import errno

# solution from user 'sorin' at stack overflow
# original post: https://stackoverflow.com/questions/11210104/check-if-a-program-exists-from-a-python-script/11210902#11210902
def program_exists(name):
    try:
        devnull = open(os.devnull)
        sp.Popen([name], stdout=devnull, stderr=devnull).communicate()
        devnull.close()
    except OSError as e:
        if e.errno == errno.ENOENT:
            return False
    return True

num_missing = 0
missing_names = []
missing_command_names = []

# Check that the current OS is Linux
print("Checking OS...")
if os.name != "posix":
    print("This script is only compatible with Linux.")
    exit(1)

# Check for Julia
print("Checking for Julia...")
if not program_exists("julia"):
    num_missing += 1
    missing_names.append("Julia")
    missing_command_names.append("julia")
else:
    print("Installing Julia packages as needed...")
    os.system("util_julia_packages_install.jl")

# Check that numpy is installed
print("Checking for python package 'numpy'...")
try:
    import numpy as np
except ImportError:
    num_missing += 1
    missing_names.append("numpy")
    missing_command_names.append("numpy")

# Check that the 'pandas' package is installed
print("Checking for python package 'pandas'...")
try:
    import pandas as pd
except ImportError:
    num_missing += 1
    missing_names.append("pandas")
    missing_command_names.append("pandas")

# # Check for Genrich
# print("Checking for Genrich...")
# if not program_exists("genrich"):
#     num_missing += 1
#     missing_names.append("Genrich")
#     missing_command_names.append("genrich")


# Check for Bowtie2
print("Checking for Bowtie2...")
if not program_exists("bowtie2"):
    num_missing += 1
    missing_names.append("Bowtie2")
    missing_command_names.append("bowtie2")

# Check for Samtools
print("Checking for Samtools...")
if not program_exists("samtools"):
    num_missing += 1
    missing_names.append("Samtools")
    missing_command_names.append("samtools")

# Check for FASTQC
print("Checking for FASTQC...")
if not program_exists("fastqc"):
    num_missing += 1
    missing_names.append("FASTQC")
    missing_command_names.append("fastqc")

# Check for MultiQC
print("Checking for MultiQC...")
if not program_exists("multiqc"):
    num_missing += 1
    missing_names.append("MultiQC")
    missing_command_names.append("multiqc")

# Check for Trim Galore
print("Checking for Trim Galore...")
if not program_exists("trim_galore"):
    num_missing += 1
    missing_names.append("Trim Galore")
    missing_command_names.append("trim_galore")

# Check for IDR
print("Checking for IDR...")
if not program_exists("idr"):
    num_missing += 1
    missing_names.append("IDR")
    missing_command_names.append("idr")

if num_missing != 0:
    print("Missing software:")
    for software_name, command_name in zip(missing_names, missing_command_names):
        print("  - " + software_name + " (" + command_name + ")")
    print("\nPlease install the missing software and add all executable directories to PATH.")
    print("Additionally, make sure the software can be invoked from the command line as the name listed above in parentheses.")
    exit(1)
else:
    exit(0)