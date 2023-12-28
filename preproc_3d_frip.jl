# NOTE: Need to change so that .arrow files are used instead, this way
# no bam index files are needed (and so the actual bam files used for peak calling,
# which are query sorted, can be used)
using StatsBase
using DataFrames
using CSV
using XAM
using ArgParse

################
#= FUNCTIONS: =#
################

function countmapped(bam_reader::XAM.BAM.Reader)

    n_mapped = Iterators.filter(BAM.ismapped, bam_reader) |> collect |> length
    return n_mapped
end

###################################
#= Parse command line arguments: =#
###################################

s = ArgParseSettings()
@add_arg_table s begin
    "--bam_peak_map", "-m"
        help = "Path to the file containing the mapping between the BAM files and the peak files.\n
        NOTE: This should be a tab-delimted file with no header and two columns: 1. BAM samples, 2. Peak file.\n
        The BAM samples should be full paths, and should be ';' delimited if there are multiple BAM files per\n
        peak file. The BAM files should not contain control samples.\n
        The peak files should also be the full paths.\n
        NOTE: Each BAM file has to have a matching index file with the same path and the '.bai' extension."
        required = true
    "--chrom_lengths", "-l"
        help = "Path to the file containing the chromosome lengths. NOTE: This should be a tab-delimted file with two columns: 1. Chromosome name, 2. Chromosome length"
        required = true
    "--output_dir", "-o"
        help = "(Optional) Path to the output directory where the results will be written (default: present working directory)"
    "--use_threads", "-t"
        help = "Use all available threads for parallelization"
        action = :store_true
        
end

# Parse the command line arguments:
cmd_args = parse_args(s)
if !isfile(cmd_args["bam_peak_map"])
    error("BAM peak map file not found: $(cmd_args["bam_peak_map"])")
    
end

if !isfile(cmd_args["chrom_lengths"])
    error("Chromosome lengths file not found: $(cmd_args["chrom_lengths"])")

end

mapping_df = CSV.read(cmd_args["bam_peak_map"], DataFrame, header=false)
output_dir = cmd_args["output_dir"]
chrom_lengths_file = cmd_args["chrom_lengths"]
use_threads = cmd_args["use_threads"]

output_dir = isnothing(output_dir) ? pwd() : output_dir
if !isdir(output_dir)
    error("Output directory not found: $output_dir")

end

# TESTING:
#=
mapping_df = CSV.read("D:\\lee_lab\\pipeline\\output\\peaks\\de_duplicated\\single_rep\\p_val_0_05\\bam_peak_map.txt", DataFrame, header=false)
output_dir = "D:\\lee_lab\\pipeline\\output\\peaks\\de_duplicated\\single_rep\\p_val_0_05"
chrom_lengths_file = "D:\\lee_lab\\worm_references\\ce10.chrom.sizes"
use_threads = true
=#

# Split the bam file paths into vectors of individual paths (possibly of length 1 if only one sample per peak file), and check that all bam files also have an index file:
mapping_df[!,1] = map(x -> String.(split(x, ";")), mapping_df[:,1])
insertcols!(mapping_df, 2, "Index" => [String[] for i in 1:nrow(mapping_df)])
for (i, bam_files) in enumerate(mapping_df[:,1])

    for fn in bam_files

        if !isfile(fn)
        
            error("BAM file not found: $fn")
        end
        if !isfile(fn * ".bai")
        
            error("No index file found for BAM file: $fn")
        else

            push!(mapping_df[i,2], fn * ".bai")
        end
    end
end

bam_files = reduce(vcat, mapping_df[:,1])
index_files = reduce(vcat, mapping_df[:,2])
peak_files = reduce(vcat, [fill(fn, length(mapping_df[i,1])) for (i, fn) in enumerate(mapping_df[:,3])])
n_bams = length(bam_files)
mapping_df = DataFrame("BAMFile" => bam_files, "Index" => index_files, "PeakFile" => peak_files)

# Check that all peak files exist. If so, load into a dataframe:
peak_df_list = Tuple{String, DataFrame}[]
for fn in mapping_df[:,3]

    if !isfile(fn)
    
        error("Peak file not found: $fn")
    else

        push!(peak_df_list, (basename(fn), CSV.read(fn, DataFrame, header=false)))
    end
end

# BED is 0-based, so need to increment the start position by 1 for all peaks:
for (peak_file, peak_df) in peak_df_list

    peak_df[!,2] = peak_df[!,2] .+ 1
end

count_df = DataFrame("BAMFile" => fill("", n_bams), 
                     "PeakFile" => fill("", n_bams), 
                     "OverlapCount" => zeros(Int, n_bams), 
                     "TotalMapped" => zeros(Int, n_bams), 
                     "FRiP" => zeros(Float64, n_bams))

progress_flags = [false for i in 1:n_bams]

if use_threads

    Threads.@threads for i in 1:nrow(mapping_df)
        peak_file, peak_df = peak_df_list[i]
        bam_file = mapping_df[i,1]
        index_file = mapping_df[i,2]
        overlap_count = 0

        # Count the total mapped (then close a re-open, as the iterator will have been exhausted):
        temp_reader = open(BAM.Reader, bam_file, index=index_file)
        total_mapped = countmapped(temp_reader)
        close(temp_reader)
        temp_reader = open(BAM.Reader, bam_file, index=index_file)

        for peak in eachrow(peak_df)
            interval_chrom = peak[1]
            peak_start = peak[2]
            peak_end = peak[3]
            overlap_itr = BAM.eachoverlap(temp_reader, interval_chrom, peak_start:peak_end)

            for rec in overlap_itr
                overlap_count += 1

            end
        end

        frip = overlap_count / total_mapped

        close(temp_reader)

        count_df[i,1] = bam_file
        count_df[i,2] = peak_file
        count_df[i,3] = overlap_count
        count_df[i,4] = total_mapped
        count_df[i,5] = frip

        progress_flags[i] = true
        println("Finished processing BAM file $(sum(progress_flags)) / $n_bams") # Should be thread-safe, as no thread should be writing to the same bit
    end
else

    for i in 1:nrow(mapping_df)
        peak_file, peak_df = peak_df_list[i]
        bam_file = mapping_df[i,1]
        index_file = mapping_df[i,2]
        overlap_count = 0
        temp_reader = open(BAM.Reader, bam_file, index=index_file)

        for peak in eachrow(peak_df)
            interval_chrom = peak[1]
            peak_start = peak[2]
            peak_end = peak[3]
            overlap_itr = BAM.eachoverlap(temp_reader, interval_chrom, peak_start:peak_end)
                    
            for rec in overlap_itr
                overlap_count += 1

            end
        end

        total_mapped = countmapped(temp_reader)
        frip = overlap_count / total_mapped

        close(temp_reader)

        count_df[i,1] = bam_file
        count_df[i,2] = peak_file
        count_df[i,3] = overlap_count
        count_df[i,4] = total_mapped
        count_df[i,5] = frip
    end
end

CSV.write(joinpath(output_dir, "frip.csv"), count_df)