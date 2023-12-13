"""This script will go through each required package for the full pipeline,
and attempt to install it if it is not already installed.
"""

using Pkg

try 

    using DataFrames
catch ArgumentError
    println("DataFrames not found, installing...")
    Pkg.add("DataFrames")

end

try

    using CSV
catch ArgumentError
    println("CSV not found, installing...")
    Pkg.add("CSV")

end

try
    using XAM
catch ArgumentError
    println("XAM not found, installing...")
    Pkg.add("XAM")

end

try
    using StatsBase
catch ArgumentError
    println("StatsBase not found, installing...")
    Pkg.add("StatsBase")

end

try
    using ArgParse
catch ArgumentError
    println("ArgParse not found, installing...")
    Pkg.add("ArgParse")

end

try

    using MultivariateStats
catch ArgumentError
    println("MultivariateStats not found, installing...")
    Pkg.add("MultivariateStats")

end

try

    using ProgressMeter
catch ArgumentError
    println("ProgressMeter not found, installing...")
    Pkg.add("ProgressMeter")

end

try

    using PlotlyJS
catch ArgumentError
    println("PlotlyJS not found, installing...")
    Pkg.add("PlotlyJS")

end

try

    using CategoricalArrays
catch ArgumentError
    println("CategoricalArrays not found, installing...")
    Pkg.add("CategoricalArrays")

end

try

    using GenomicFeatures
catch ArgumentError
    println("GenomicFeatures not found, installing...")
    Pkg.add("GenomicFeatures")

end

try

    using IntervalTrees
catch ArgumentError
    println("IntervalTrees not found, installing...")
    Pkg.add("IntervalTrees")

end

try

    using Arrow
catch ArgumentError
    println("Arrow not found, installing...")
    Pkg.add("Arrow")
    
end