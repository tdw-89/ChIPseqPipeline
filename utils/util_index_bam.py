"""
Author: Tom Wolfe
  - University of Massachusetts, Lowell

This takes as input a path to a directory containing sorted bam files to index.
You can also optionally specify the output directory (default is the current working directory). 

REQUIRED SOFTWARE:
    - samtools (invokable as "samtools")
"""

# Custom library (util_misc.py):
import util_misc as misc

# Standard libraries:
import os
import subprocess as sp
import argparse
import multiprocessing as mp



# Parse the arguments
parser = argparse.ArgumentParser()
parser.add_argument("bam_list", help="Path to a list file containing sorted BAM file paths.")
parser.add_argument("-o", "--output_dir", help="Path to directory to which the indexed BAM files be written.\nIf no path is provided, the current working directory will be used.")
parser.add_argument("-c", "--cores", type=int, default=1, help="Number of cores to use. Default is 1.")
args = parser.parse_args()

# Set the input and output directories.
# If an output directory was not provided, write the output to the same
# directory as the original FASTQ files.
bam_list = args.bam_list
if args.output_dir:
    output_dir = args.output_dir
else:
    output_dir = os.getcwd()

# Check that the input and output directories exist
if not os.path.exists(bam_list):
    print("The bam file list " + bam_list + " could not be found.")
    exit(1)

if not os.path.exists(output_dir):
    print("The output directory " + output_dir + " could not be found.")
    exit(1)

# Check that the number of cores specified is <= the number of available cores
n_cores = args.cores
if n_cores > mp.cpu_count():
    print("The number of cores cannot be greater than the number of available cores (" + str(mp.cpu_count()) + ").")
    exit(1)

# Get the list of BAM files and check that each file exists
bam_files = []
with open(bam_list, "r") as f:
    for line in f:
        bam_files.append(misc.clean_path(line.strip()))

misc.files_exist(bam_files)

# Index the bam files
for file in bam_files:

    file_str = str(file)
    print("Indexing " + file_str + "...")
    file_basename = file.stem
    sp.call(["samtools", "index", "-@", str(n_cores), file_str, os.path.join(output_dir, file_basename + ".bai")])