"""
Author: Tom Wolfe
  - University of Massachusetts, Lowell

This script takes as input a path to a list containing aligned BAM files
and produces alignment statistics for each file. The first positional argument
is the path to the directory containing the BAM files.

REQUIRED SOFTWARE:
    - samtools (invokable as "samtools")
    - pandas (third-party python library)
"""

# Custom library (util_misc.py):
import utils.util_misc as misc

# Standard libraries:
import os
import argparse
import multiprocessing as mp
import subprocess as sp

# Third-party libraries:
import pandas as pd

# Parse the arguments
parser = argparse.ArgumentParser()
parser.add_argument("bam_list", help="Path to a list containing BAM files.")
parser.add_argument("-o", "--output_dir", help="Path to directory to which the alignment statistics files will be written.\nIf no path is provided, the output will be written to the current working directory.")
parser.add_argument("-c", "--cores", type=int, default=1, help="Number of cores to use. Default is 1.")
args = parser.parse_args()

# Set the input and output directories.
# If an output directory was not provided, write the output to the same
# directory as the original BAM files.
bam_list = args.bam_list
if args.output_dir:
    output_dir = args.output_dir
else:
    output_dir = os.getcwd()

# Check that the bam list file and output directory exist
if not os.path.exists(bam_list):
    print("The bam list file " + bam_list + " could not be found.")
    exit(1)

if not os.path.exists(output_dir):
    print("The output directory " + output_dir + " could not be found.")
    exit(1)

# Check that the number of cores specified is <= the number of available cores and >= 1
cores = args.cores
if cores < 1:
    print("The number of cores must be at least 1.")
    exit(1)
if cores > mp.cpu_count():
    print("The number of cores cannot be greater than the number of available cores (" + str(mp.cpu_count()) + ").")
    exit(1)

# Get the list of BAM files and check that each file exists
bam_files = []
with open(bam_list, "r") as f:
    for line in f:
        bam_files.append(misc.clean_path(line.strip()))

# Check that the BAM files exist
misc.files_exist(bam_files)

# Iterate over the BAM files
bam_file_names = []
total_seqs_list = []
mapped_seqs_list = []
unmapped_seqs_list = []
percent_mapped_list = []

for bam_file in bam_files:
    file_str = str(bam_file)
    print("Getting alignment statistics for " + file_str + "...")
    bam_file_names.append(str(file_str))
    cmd = f"samtools stats {file_str} --threads {cores} | grep ^SN | cut -f 2,3"
    samtools_output = sp.run(cmd, shell=True, stdout=sp.PIPE, stderr=sp.PIPE, text=True)
    output_lines = samtools_output.stdout.splitlines()

    total_seqs = 0
    mapped_seqs = 0
    unmapped_seqs = 0

    for line in output_lines:
        line = line.strip()
        if line.startswith("raw total sequences:"):
            total_seqs = int(line.split(":")[1].strip())
        elif line.startswith("reads mapped:"):
            mapped_seqs = int(line.split(":")[1].strip())
        elif line.startswith("reads unmapped:"):
            unmapped_seqs = int(line.split(":")[1].strip())

    total_seqs_list.append(total_seqs)
    mapped_seqs_list.append(mapped_seqs)
    unmapped_seqs_list.append(unmapped_seqs)

    # Calculate the percent mapped 
    percent_mapped = round(mapped_seqs / total_seqs * 100, 2)
    percent_mapped_list.append(percent_mapped)

# Create a dataframe from the lists with the following columns:
#   - File name
#   - Total sequences
#   - Mapped sequences
#   - Unmapped sequences
#   - Percent mapped

df = pd.DataFrame({
    "File name": bam_file_names,
    "Total sequences": total_seqs_list,
    "Mapped sequences": mapped_seqs_list,
    "Unmapped sequences": unmapped_seqs_list,
    "Percent mapped": percent_mapped_list
})

# Write the dataframe to a CSV file. Add the date to the end of the filename.
date = pd.Timestamp("today").strftime("%Y-%m-%d")
output_filename = os.path.join(output_dir, "alignment_stats_" + date + ".csv")
print("Writing alignment statistics to " + output_filename + "...")
df.to_csv(output_filename, index=False)

print("Done.")