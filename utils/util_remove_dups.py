"""
Author: Tom Wolfe
  - University of Massachusetts, Lowell

This script takes as input a path to a directory containing aligned BAM files
and subsequently marks and removes duplicate reads identified by 'picard'.
NOTE: The bam files need to be sorted by coordinates (samtools -sort) first.

The first positional argument is the path to the directory containing the BAM files. 
The second positional argument is the path to the picard.jar file.
Can also optionally specify the path to the output directory (with --output_dir).

REQUIRED SOFTWARE:
    - picard (invokable as "java -jar picard.jar")
        NOTE: The path to the picard.jar file must be provided as the second positional argument.
"""

# Custom library (util_misc.py):
import util_misc as misc

# Standard libraries:
import os
import argparse
import subprocess as sp
import multiprocessing as mp
# import concurrent.futures as cf

# Functions:
def run_picard(picard_path, output_dir, bam_file):
    """
    This function runs picard to mark and remove duplicate reads from a BAM file.
    """
    # Get the base name of the file
    base_name = bam_file.stem

    # Set the input and output file paths
    input_file = str(bam_file)
    output_file = os.path.join(output_dir, base_name + "_nodups.bam")

    # Run picard
    sp.run(["java", "-jar", picard_path, "MarkDuplicates", "--REMOVE_DUPLICATES", "true", "-I", input_file, "-O", output_file, "-M", os.path.join(output_dir,base_name + ".dup_metrics")])


# Parse the arguments
parser = argparse.ArgumentParser()
parser.add_argument("bam_list", help="Path to directory containing BAM files.")
parser.add_argument("picard_path", help="Path to picard.jar file.")
parser.add_argument("-c", "--cores", help="Number of threads to use. Default is 1.", default=1, type=int)
parser.add_argument("-o", "--output_dir", help="Path to directory to which the BAM files will be written.\nIf no path is provided, the output will be written to the current working directory.")
args = parser.parse_args()

# Set the input and output directories.
# If an output directory was not provided, write the output to the same
# directory as the original BAM files.
bam_list = args.bam_list
picard_path = args.picard_path
if args.output_dir:
    output_dir = args.output_dir
else:
    output_dir = os.getcwd()

# Check that the number of cores is valid
cores = args.cores
if cores > mp.cpu_count():
    print("The number of cores cannot be greater than the number of available cores (" + str(mp.cpu_count()) + ").")
    exit(1)
elif cores < 1:
    print("The number of cores must be at least 1.")
    exit(1)

# Check that the input bam list, picard.jar executable, and output directory exist
if not os.path.exists(bam_list):
    print("The bam list file " + bam_list + " could not be found.")
    exit(1)

# Check if path supplied ends with .jar. If not, check if the path is a directory,
# and search for picard.jar in that directory.
if not picard_path.endswith(".jar"):
    if os.path.isdir(picard_path):
        # Search for picard.jar in the specified directory
        files_in_dir = os.listdir(picard_path)
        for file in files_in_dir:
            if file == "picard.jar":
                picard_path = os.path.join(picard_path, file)
                break
    else:
        print("The picard.jar file could not be found.")
        exit(1)

if not os.path.exists(picard_path):
    print("The picard.jar file could not be found.")
    exit(1)

if not os.path.exists(output_dir):
    print("The output directory " + output_dir + " could not be found.")
    exit(1)

# Get the list of BAM files and check that each file exists
# If the file ends with .bam or .bam.gz, treat 'bam_list' as a single bam file
bam_files = []

if bam_list.endswith(".bam") or bam_list.endswith(".bam.gz"):
    bam_files.append(misc.clean_path(bam_list))
else:
    with open(bam_list, "r") as f:
        for line in f:
            bam_files.append(misc.clean_path(line.strip()))

# Check that the BAM files exist
misc.files_exist(bam_files)

# Iterate over the BAM files
if cores == 1:
    for bam_file in bam_files:
        run_picard(picard_path, output_dir, bam_file)

        # # Get the base name of the file
        # base_name = bam_file.stem

        # # Set the input and output file paths
        # input_file = str(bam_file)
        # output_file = os.path.join(output_dir, base_name + "_nodups.bam")

        # # Run picard
        # sp.run(["java", "-jar", picard_path, "MarkDuplicates", "--REMOVE_DUPLICATES", "true", "-I", input_file, "-O", output_file, "-M", os.path.join(output_dir,base_name + ".dup_metrics")])

else:

    # This part doesn't work yet, throws an error:
    error_msg = "Multiprocessing is not yet supported for this script. Please run with only one thread."
    raise NotImplementedError(error_msg)
    
    
    # max_workers = cores

    # # Iterate over batches of BAM files, running 'run_picard' on each batch with one thread per file,
    # # then wait for all threads to finish before moving on to the next batch.
    # with cf.ThreadPoolExecutor(max_workers=max_workers) as executor:
    #     for i in range(0, len(bam_files), max_workers):
    #         batch = bam_files[i:i+max_workers]

    #         for file in batch:
    #             print("===============================Processing: " + str(file))
    #         futures = [executor.submit(run_picard, picard_path, output_dir, bam_file) for bam_file in batch]
    #         cf.wait(futures)

    #         # Inspect the results of the futures
    #         for future in futures:
    #             print(">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>\n" + future.result() + "\n<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<")
