"""
Author: Tom Wolfe
  - University of Massachusetts, Lowell

This script takes as input a path to a list of IDR output files and a significance threshold value (e.g., 0.05).
"""

using DataFrames
using CSV
using ArgParse

################
#= FUNCTIONS: =#
################

function check_files(file_list::Vector{S}) where S <: AbstractString

    missing_fns = String[]

    for fn in file_list
        if !isfile(fn)
            push!(missing_fns, fn)

        end
    end

    if isempty(missing_fns)
        println("All peak files found.")
        return true

    end
    
    println("The following files were not found:")
    for fn in missing_fns
        println(fn)

    end

    return false
end

###################################
#= Parse command line arguments: =#
###################################


    
s = ArgParseSettings()
@add_arg_table s begin
    "idr_file_list"
        help = "A file containing a list of IDR output files."
        required = true
    "--threshold"
        help = "The IDR threshold to use for filtering the peaks."
        required = true
    "--output_dir", "-o"
        help = "The directory to write the output files to."
        required = false
end

# Parse the command line arguments:
cmd_args = parse_args(s)

# Get the IDR file list:
idr_file_list = cmd_args["idr_file_list"]
output_dir = cmd_args["output_dir"]
threshold = parse(Float64, cmd_args["threshold"])

# Read in the IDR file list and check that the files exist:
idr_files = readlines(idr_file_list)
if !check_files(idr_files)
    println("One or more IDR files not found.")
    exit(1)

end

# Check that the output directory exists:
if !isdir(output_dir)
    error("Output directory not found.")

end

# Create the output file names:
output_names = map(fn -> joinpath(output_dir, "idr_filt_" * basename(fn)), idr_files)

# Filter by column 12 (global IDR):
threshold = -log10(threshold)
for (ifn, ofn) in zip(idr_files, output_names)
    df = CSV.read(ifn, DataFrame, header=false)
    filter!(row -> row[12] >= threshold, df)
    df = df[:,[1:7...,11,12,10]] # <- this replaces the p-value and q-value columns (8 & 9) with local and global idr columns, respectively
    CSV.write(ofn, df, header=false, delim='\t')
end

println("Done.")