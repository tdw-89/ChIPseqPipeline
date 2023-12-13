"""
Author: Tom Wolfe
  - University of Massachusetts, Lowell

This script takes as input a path to a directory containing bam files to
sorted. Default is to sort by coordinate, but you can also sort by query name
using the --by_query flag.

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
parser.add_argument("bam_list", help="Path to directory containing BAM files.")
parser.add_argument("-o", "--output_dir", help="Path to directory to which the sorted bam files should be written.\nIf no path is provided, the sorted bam files will be written to the current directory.")
parser.add_argument("-c", "--cores", type=int, default=1, help="Number of cores to use. Default is 1.")
parser.add_argument("-n", "--by_query", action="store_true", help="If provided, the BAM files will be sorted by query name (default false).")
args = parser.parse_args()

# Set the input and output directories.
# If an output directory was not provided, write the output to the same
# directory as the original bam files.
bam_list = args.bam_list
if args.output_dir:
    output_dir = args.output_dir
else:
    output_dir = os.getcwd()

n_cores = args.cores
if n_cores > mp.cpu_count():
    print("The number of cores cannot be greater than the number of available cores (" + str(mp.cpu_count()) + ").")
    exit(1)

# Check that the bam file list and output directory exist
if not os.path.exists(bam_list):
    print("The bam file list " + bam_list + " could not be found.")
    exit(1)

if not os.path.exists(output_dir):
    print("The output directory " + output_dir + " could not be found.")
    exit(1)

# Get the list of BAM files and check that each file exists
bam_files = []
with open(bam_list, "r") as f:
    for line in f:
        bam_files.append(misc.clean_path(line.strip()))

misc.files_exist(bam_files)

# sort each bam file (samtools sort -n)
for bam_file in bam_files:
    # Get the base name of the file
    stem = bam_file.stem
    
    if args.by_query:
        # Sort the BAM file by query name:

        # Get the path to the output file
        output_file = os.path.join(output_dir, stem + "_query_sorted.bam")
        sp.call(["samtools", "sort", "-n", "--threads", str(n_cores), "-o", output_file, bam_file])
    else:
        # Sort the BAM file by coordinate:

        # Get the path to the output file
        output_file = os.path.join(output_dir, stem + "_sorted.bam")
        sp.call(["samtools", "sort", "--threads", str(n_cores), "-o", output_file, bam_file])