"""
Author: Tom Wolfe
  - University of Massachusetts, Lowell

This script takes as input a path to a table file with, with the paths to each peak file in
each replicate pair. The first replicate in each pair should be in the first column,
and the second replicate in each pair should be in the second column. There should be no
header. 
The script then runs IDR on each pair of replicates and outputs the results to the specified 
output directory (or the current working directory if no output directory is specified).
"""

# Custom library (see util_misc.py):
import utils.util_misc as misc

import os
import subprocess as sp
import pandas as pd
import argparse

# Parse the arguments
parser = argparse.ArgumentParser()
parser.add_argument("pair_list", help="Path to a table with (column 1) the path to a peak file for replicate 1 and (column 2) the path to the peak file for replicate 2.")
parser.add_argument("-o", "--output_dir", help="Path to directory to which the IDR results should be written.\nIf no path is provided, the results will be written to the current working directory.")
args = parser.parse_args()

# Set the input and output directories.
# If an output directory was not provided, write the output to the same
# directory as the original peak files.
pair_list = args.pair_list
if args.output_dir:
    output_dir = args.output_dir
else:
    output_dir = os.getcwd()

# Check that the input and output directories exist
if not os.path.exists(pair_list):
    print("The pair list file " + pair_list + " could not be found.")
    exit(1)

if not os.path.exists(output_dir):
    print("The output directory " + output_dir + " could not be found.")
    exit(1)

# Get the pair list table, and make sure the files in the table exist:
pair_table = pd.read_csv(pair_list, header=None)
misc.files_exist(pair_table.iloc[:,0])
misc.files_exist(pair_table.iloc[:,1])

# Now, iterate over the peak pairs and calculate the IDR for each pair

for i in range(pair_table.shape[0]):

    peak_1 = misc.clean_path(pair_table.iloc[i,0])
    peak_2 = misc.clean_path(pair_table.iloc[i,1])
    sp.call(["idr", "--plot", "--samples", str(peak_1), str(peak_2), "--input-file-type", "narrowPeak", "--output-file", os.path.join(output_dir, peak_1.stem + "_x_" + peak_2.stem + "_idr.narrowPeak")])
