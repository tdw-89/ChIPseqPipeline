"""
Author: Tom Wolfe
  - University of Massachusetts, Lowell

This script takes as input a path to a list file containing full or relative paths to
the FASTQ files to be analyzed and runs FASTQC on each file. 
It then runs MultiQC on the FASTQC output to generate
a single report summarizing all FASTQC reports.

NOTE: The following link provides a good discussion around how to interpret the
duplication plots in the FASTQC output:
https://proteo.me.uk/2013/09/a-new-way-to-look-at-duplication-in-fastqc-v0-11/

REQUIRED SOFTWARE:
    - FASTQC (invokable as "fastqc")
    - MultiQC (invokable as "multiqc")
"""

# For debugging:
DEBUG_MODE = False

# Custom library (see util_misc.py):
import utils.util_misc as misc

# Standard libraries:
import os
import subprocess as sp
import argparse
import multiprocessing as mp

# Parse the command line arguments
parser = argparse.ArgumentParser()
parser.add_argument("fastq_list", help="Path to a list of FASTQ files to be analyzed.\nNOTE: The list should contain a list of FASTQ files in one column. If using relative paths, the paths should be relative to the current working directory.")
parser.add_argument("-o", "--output_dir", help="Path to directory to which the FASTQC output should be written.\nIf no path is provided, the FASTQC output will be written to the same current working directory.")
parser.add_argument("-c", "--cores", type=int, default=1, help="Number of cores to use. Default is 1.")
parser.add_argument("-s", "--simultaneous", action="store_true", help="If provided, the FASTQC jobs will be run simultaneously.")
args = parser.parse_args()

if DEBUG_MODE:
    misc.print_args(args)

# Set the fastq list file and output directory.
# If an output directory was not provided, write the FASTQC output to the 
# current working directory.
fastq_list = args.fastq_list
if args.output_dir:
    output_dir = args.output_dir
else:
    output_dir = os.getcwd()

# Check that the input and output directories exist
if not os.path.exists(fastq_list):
    print("The fastq list " + fastq_list + " could not be found.")
    exit(1)

if not os.path.exists(output_dir):
    print("The output directory " + output_dir + " could not be found.")
    exit(1)

# Check that the number of cores is less than or equal to the number of available CPUs
n_cores = args.cores
if n_cores > mp.cpu_count():
    print("The number of cores cannot be greater than the number of available CPUs.")
    exit(1)

# Read the FASTQ files paths from the list file
fastq_files = []
with open(fastq_list, "r") as f:
    for line in f:
        fastq_files.append(misc.clean_path(line.strip()))

if DEBUG_MODE:
    misc.print_check_files(fastq_files)
    exit(0)

# Check that at least one FASTQ file was found
if len(fastq_files) == 0:
    print("No FASTQ file paths were read from the FASTQ list file " + fastq_list + ". Please check that the file contains a list of FASTQ files in one column")
    exit(1)

if args.simultaneous:

    # Run FASTQC on each FASTQ file
    print("Running FASTQC on " + str(len(fastq_files)) + " files...")
    file_str = " ".join([str(filename) for filename in fastq_files])
    os.system("fastqc -o " + output_dir + " --threads " + str(n_cores) + " " + file_str)
else:

    # Run FASTQC on each FASTQ file
    for filename in fastq_files:
        print("Running FASTQC on " + filename + "...")
        sp.run(["fastqc", "-o", output_dir, "--threads", str(n_cores), filename])

# Run MultiQC on the FASTQC output
print("Running MultiQC...")
sp.run(["multiqc", output_dir, "-o", output_dir])

print("Done.")