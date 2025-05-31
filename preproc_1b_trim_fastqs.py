"""
Author: Tom Wolfe
  - University of Massachusetts, Lowell

This script takes as input a path to a directory containing FASTQ files and
runs Trim Galore on each file.

It optionally takes as input a path to a directory to which the trimmed FASTQ files
should be written. If no path is provided, the output will be written to
the same directory as the original FASTQ files.

You can also optionally specify the number of cores to use.

REQUIRED SOFTWARE:
    - Trim Galore (invokable as "trim_galore")
"""
# Custom library (see util_misc.py):
import utils.util_misc as misc

# Standard libraries:
import os
import subprocess as sp
import argparse
import multiprocessing as mp

# For debugging:
DEBUG_MODE = False




# Parse the arguments
parser = argparse.ArgumentParser()
parser.add_argument("fastq_list", help="Path to a list of FASTQ files to be trimmed.\nNOTE: The list should contain a list of FASTQ files in one column. If using relative paths, the paths should be relative to the current working directory.")
parser.add_argument("-o", "--output_dir", required=False, help="Path to directory to which the trimmed FASTQ files be written.\nIf no path is provided, the output will be written to the current working directory.")
parser.add_argument("-c", "--cores", type=int, default=1, help="Number of cores to use. Default is 1.")
parser.add_argument("-s", "--simultanous", action="store_true", help="If provided, the Trim Galore jobs will be run simultaneously.")
parser.add_argument("-p", "--paired_end", action="store_true", help="If provided, Trim Galore will run assuming paired reads. Note that in this case the input file needs to be a comma-delimited list of fastq pairs")
parser.add_argument("--add_options", help="Additional options to pass to Trim Galore (other than --cores and -o).\nNOTE: Options for Trim Galore should be provided as a single string in quotes with a space at the end of the string (otherwise python might view this string as a script argument).")
args = parser.parse_args()

if DEBUG_MODE:
    misc.print_args(args)

# If an output directory was not provided, set the output directory to the current working directory.
fastq_list = args.fastq_list
if args.output_dir:
    output_dir = args.output_dir
else:
    output_dir = os.getcwd()

# Check that the number of cores specified is <= the number of available cores
n_cores = args.cores
if n_cores < 1:
    print("The number of cores must be at least 1.")
    exit(1)
if n_cores > mp.cpu_count():
    print("The number of cores cannot be greater than the number of available cores (" + str(mp.cpu_count()) + ").")
    exit(1)

# Check that the FASTQ list and output directory exist
if not os.path.exists(fastq_list):
    print("The FASTQ list file " + fastq_list + " could not be found.")
    exit(1)

if not os.path.exists(output_dir):
    print("The output directory " + output_dir + " could not be found.")
    exit(1)

# Check if additional arguments were provided
add_options = "--paired " if args.paired_end else ""
if args.add_options:
    add_options = add_options + args.add_options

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

misc.files_exist(fastq_files, args.paired_end)

if DEBUG_MODE:
    misc.print_check_files(fastq_files)
    print("trim_galore " + add_options + " --cores " + str(n_cores) + " -o " + output_dir + " <filename>")   
    exit(0)

# Run Trim Galore on each FASTQ file
if args.simultanous:
    print("Running Trim Galore on " + str(len(fastq_files)) + " files...")
    file_str = " ".join([str(filename[0]) + " " + str(filename[1]) if args.paired_end else str(filename) for filename in fastq_files])
    os.system("trim_galore " + add_options + " --cores " + str(n_cores) + " -o " + output_dir + " " + file_str)
    
else:
    
    for filename in fastq_files:
        file_str = str(filename[0]) + " " + str(filename[1]) if args.paired_end else str(filename)
        print("Running Trim Galore on " + file_str + "...")
        os.system("trim_galore " + add_options + " --cores " + str(n_cores) + " -o " + output_dir + " " +  file_str)

print("Done.")
