"""This script will go through each required package for the full pipeline,
and attempt to install it if it is not already installed.
"""

using Pkg
missing_pkgs = []

println("Checking for required packages:")

try 

    println("\tChecking for DataFrames...")
    using DataFrames
catch ArgumentError
    push!(missing_pkgs, "DataFrames")

end

try

    println("\tChecking for CSV...")
    using CSV
catch ArgumentError
    push!(missing_pkgs, "CSV")

end

try

    println("\tChecking for XAM...")
    using XAM
catch ArgumentError
    push!(missing_pkgs, "XAM")

end

try

    println("\tChecking for StatsBase...")
    using StatsBase
catch ArgumentError
    push!(missing_pkgs, "StatsBase")

end

try

    println("\tChecking for ArgParse...")
    using ArgParse
catch ArgumentError
    push!(missing_pkgs, "ArgParse")

end

try

    println("\tChecking for MultivariateStats...")
    using MultivariateStats
catch ArgumentError
    push!(missing_pkgs, "MultivariateStats")

end

try

    println("\tChecking for ProgressMeter...")
    using ProgressMeter
catch ArgumentError
    push!(missing_pkgs, "ProgressMeter")

end

# try

#     println("\tChecking for PlotlyJS...")
#     using PlotlyJS
# catch ArgumentError
#     println("PlotlyJS not found. It will be installed when other checks are finished.")
#     push!(missing_pkgs, "PlotlyJS")

# end

try

    println("\tChecking for CategoricalArrays...")
    using CategoricalArrays
catch ArgumentError
    push!(missing_pkgs, "CategoricalArrays")

end

try

    println("\tChecking for GenomicFeatures...")
    using GenomicFeatures
catch ArgumentError
    push!(missing_pkgs, "GenomicFeatures")

end

try

    println("\tChecking for IntervalTrees...")
    using IntervalTrees
catch ArgumentError
    push!(missing_pkgs, "IntervalTrees")

end

try

    println("\tChecking for Arrow...")
    using Arrow
catch ArgumentError
    push!(missing_pkgs, "Arrow")
    
end

if length(missing_pkgs) == 0
    println("All required packages found!")

else
    println("The following packages are missing: ")
    for pkg in missing_pkgs
        println(pkg)
    end
    println("Installing missing packages...")
    Pkg.add(missing_pkgs)

end

