"""
Author: Tom Wolfe
  - University of Massachusetts, Lowell

This script takes as input a path to a list containing FASTQ files and
aligns them to the reference specified. The first positional argument is the path
to the FASTQ file list. The second positional argument is
the path to the bowtie index files to be used for alignment. Note that the environmental variable BOWTIE2_INDEXES 
will be set automatically using this directory path.

It optionally takes as input a path to a directory to which the aligned BAM files
should be written. If no path is provided, the output will be written to
the same directory as the original FASTQ files.

You can also optionally specify the number of cores to use.

REQUIRED SOFTWARE:
    - bowtie2 (invokable as "bowtie2")
    - samtools (invokable as "samtools")
"""
DEBUG_MODE = False

# TODO: Need to add methods for dealing with paired-end reads

# Custom library (see util_misc.py):
import utils.util_misc as misc


# Standard libraries:
import os
import argparse
import multiprocessing as mp

# Helper functions:
def find_index_file(index_dir):
    for fn in os.listdir(index_dir):
        if fn.endswith(".rev.2.bt2"):
            return fn[:-10]

    return None

# Parse the arguments
parser = argparse.ArgumentParser()
parser.add_argument("fastq_list", help="Path to a list of FASTQ files to be aligned.\nNOTE: The list should contain a list of FASTQ files in one column if single-end, two columns with a comma-delimter if paired-end.")
parser.add_argument("bowtie_index", help="Path to the directory containing the bowtie index files. (base name will be inferred from the first file ending in .bt2)")
parser.add_argument("-o", "--output_dir", help="Path to directory to which the aligned BAM files be written.\nIf no path is provided, the output will be the current working directory.")
parser.add_argument("-c", "--cores", type=int, default=1, help="Number of cores to use. Default is 1.")
parser.add_argument("-p", "--paired_end", action="store_true", help="If provided, the FASTQ files will be assumed to be paired-end.")
args = parser.parse_args()

# Set the input and output directories.
# If an output directory was not provided, write the output to the same
# directory as the original FASTQ files.
fastq_list = args.fastq_list
if args.output_dir:
    output_dir = args.output_dir
else:
    output_dir = os.getcwd()

# Check that the number of cores specified is <= the number of available cores and >= 1
cores = args.cores
if cores < 1:
    print("The number of cores must be at least 1.")
    exit(1)
if cores > mp.cpu_count():
    print("The number of cores cannot be greater than the number of available cores (" + str(mp.cpu_count()) + ").")
    exit(1)

# Check that the fastq list file and output directory exist
if not os.path.exists(fastq_list):
    print("The fastq list file " + fastq_list + " could not be found.")
    exit(1)

if not os.path.exists(output_dir):
    print("The output directory " + output_dir + " could not be found.")
    exit(1)

# Check that the bowtie index file directory exists
if not os.path.exists(args.bowtie_index):
    print("The bowtie index file directory " + args.bowtie_index + " could not be found.")
    exit(1)

# Set the BOWTIE_INDEXES environment variable
os.environ["BOWTIE2_INDEXES"] = args.bowtie_index

# Get the basename of the bowtie index files
    # Read the name of the first file ending in .bt2
index_basename = find_index_file(args.bowtie_index)
if index_basename is None:
    print("No bowtie index files were found in " + args.bowtie_index + ".")
    exit(1)

# Read the FASTQ files from the list
fastq_files = []
with open(fastq_list, "r") as f:
    for line in f:
        if args.paired_end:
            # If paired-end, split each line
            reads = line.split(',')
            assert len(reads) == 2, "ERROR: Paired-end FASTQ files were specified, but " + str(len(reads)) + " were found on a line."
            fastq_files.append((misc.clean_path(reads[0].strip()), misc.clean_path(reads[1].strip())))
        else:
            # If single-end, read one line at a time
            fastq_files.append(misc.clean_path(line.strip()))

if DEBUG_MODE:
    misc.print_check_files(fastq_files)

misc.files_exist(fastq_files, args.paired_end)

# Align the FASTQ files
for filename in fastq_files:

    if args.paired_end:
        # If paired-end, get the file name without the path
        file_str1 = str(filename[0])
        file_str2 = str(filename[1])
        output_str = os.path.join(output_dir, str(filename[0].stem) + ".bam")


        print("Aligning " + file_str1 + " and " + file_str2 + "...")
        if DEBUG_MODE:
            print("bowtie2 -p " + str(cores) + " -x " + index_basename + " -1" + file_str1 + " -2" + file_str2 + " | " + "samtools view -bS - > " + output_str)
            continue
        
        os.system("bowtie2 -p " + str(cores) + " -x " + index_basename + " -1" + file_str1 + " -2" + file_str2 + " | " + "samtools view -bS - > " + output_str)
        print("Aligned " + file_str1 + " and " + file_str2 + " !")
        
    else:
        file_str = str(filename)
        output_str = os.path.join(output_dir, str(filename.stem) + ".bam")

        print("Aligning " + file_str + "...")
        if DEBUG_MODE:
            print("bowtie2 -p " + str(cores) + " -x " + index_basename + " " + file_str + " | " + "samtools view -bS - > " + output_str)
            continue

        os.system("bowtie2 -p " + str(cores) + " -x " + index_basename + " " + file_str + " | " + "samtools view -bS - > " + output_str)
        print("Aligned " + file_str + " !")
