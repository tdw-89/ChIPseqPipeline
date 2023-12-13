
DEBUG_MODE = False

# Custom library (see util_misc.py):
import utils.util_misc as misc

# Standard libraries:
import os
import argparse
import pandas as pd

# Parse the arguments
parser = argparse.ArgumentParser()
parser.add_argument("input_map", help="Path to a table containing the experimental samples (col. 1) and their corresponding input samples (col. 2). NOTE: The table should not contain a header row.")
parser.add_argument("effective_genome_size", type=int, help="Effective genome size for MACS2")
parser.add_argument("-o", "--output_dir", required=False, help="Path to directory to which the trimmed FASTQ files be written.\nIf no path is provided, the output will be written to the current working directory.")
parser.add_argument("-x", "--extension", type=int, default=-1, help="Extension size for MACS3. If not set, MACS3 will create a shift size model (default behavior).")
parser.add_argument("-s", "--simultanous", action="store_true", help="If provided, the Trim Galore jobs will be run simultaneously.")
parser.add_argument("-p", "--p_val_cutoff", type=float, default=-1, help="P-value cutoff for MACS2. If not provided, default is to use a q-value cutoff of 0.01.")
parser.add_argument("-q", "--q_val_cutoff", type=float, default=0.01, help="Q-value cutoff for MACS2. Default is to use q-value cutoff of 0.01.")
parser.add_argument("-k", "--keep_dups", action="store_true", help="If provided, MACS3 will keep all duplicate reads during peak calling.")
parser.add_argument("--add_options", help="Additional options to pass to Trim Galore (other than --cores and -o).\nNOTE: Options for Trim Galore should be provided as a single string in quotes with a space at the end of the string (otherwise python might view this string as a script argument).")
args = parser.parse_args()

input_map = args.input_map
effective_genome_size = args.effective_genome_size
extension = args.extension
keep_dups = args.keep_dups
q_val_cutoff = args.q_val_cutoff
p_val_cutoff = args.p_val_cutoff

if args.output_dir:
    output_dir = args.output_dir
else:
    output_dir = os.getcwd()

# Check that the input map and output directory exist
if not os.path.exists(input_map):
    print("The input map file " + input_map + " could not be found.")
    exit(1)

if not os.path.exists(output_dir):
    print("The output directory " + output_dir + " could not be found.")
    exit(1)

# Check if all 'Sample' and 'Input' files exist
input_map = pd.read_csv(input_map, header=None)
sample_list = input_map.iloc[:,0]
input_list = input_map.iloc[:,1]
for i in range(len(sample_list)):
    sample_list[i] = misc.clean_path(sample_list[i].strip())
    input_list[i] = misc.clean_path(input_list[i].strip())

misc.files_exist(sample_list)
misc.files_exist(input_list)

sample_col_name = input_map.columns[0]
input_col_name = input_map.columns[1]

# Iterate through each row of the input map
for index, row in input_map.iterrows():

    sample_str = str(row[sample_col_name])
    input_str = str(row[input_col_name])

    print("Processing: " + sample_str)
    # call 'macs3 callpeak' for each row
    sample_basename = os.path.basename(sample_str)

    keep_dup_str = ""
    if keep_dups:
        keep_dup_str = " --keep-dup all"


    if p_val_cutoff > 0:
        if extension == -1:
            command = "macs3 callpeak -t " + sample_str + " -c " + input_str + " -g " + str(effective_genome_size) + keep_dup_str + " -p " + str(p_val_cutoff) + " -n " + os.path.join(output_dir, sample_basename + ".narrowPeak")
        else:
            command = "macs3 callpeak -t " + sample_str + " -c " + input_str + " -g " + str(effective_genome_size) + keep_dup_str + " --nomodel --extsize " + str(extension) + " -p " + str(p_val_cutoff) + " -n " + os.path.join(output_dir, sample_basename + ".narrowPeak")
    else:
        if extension == -1:
            command = "macs3 callpeak -t " + sample_str + " -c " + input_str + " -g " + str(effective_genome_size) + keep_dup_str + " -q " + str(q_val_cutoff) + " -n " + os.path.join(output_dir, sample_basename + ".narrowPeak")
        else:
            command = "macs3 callpeak -t " + sample_str + " -c " + input_str + " -g " + str(effective_genome_size) + keep_dup_str + " --nomodel --extsize " + str(extension) + " -q " + str(q_val_cutoff) + " -n " + os.path.join(output_dir, sample_basename + ".narrowPeak")
    
    if DEBUG_MODE:
        print(command)
    else:
        os.system(command)

print("Done!")