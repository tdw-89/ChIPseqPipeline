# ChIP-seq pre-processing pipeline

## *Prerequisites:*

These scripts have only been tested on Ubuntu Linux (both native and WSL-based installs)

#### Required software:

-   Python 3

    -   Three python packages need to be installed: Numpy, Pandas and Matplotlib.

        -   `$: sudo pip install numpy pandas matplotlib`

-   Julia ([download](https://julialang.org/downloads/))

    -   Several Julia packages need to be installed as well, and will be automatically installed when the 'util_software_check.py' script is run. Alternatively, you can install all need Julia packages by running the 'util_julia_packages_install.jl' script.

-   Several cli programs:

    -   Bowtie2

    -   FASTQC

    -   MultiQC

    -   Samtools

    -   MACS3 ([download](https://github.com/macs3-project/MACS))

    -   IDR ([download](https://github.com/tdw-89/idr); NOTE: This is a link to a fork of the original repository I made with some bug fixes. See 'Note on IDR usage' below for important info on using this implementation of IDR)

    -   Picard ([download](https://broadinstitute.github.io/picard/))

    -   Trim Galore ([download](https://github.com/FelixKrueger/TrimGalore))

#### Note on IDR usage:

The repository for the python implementation of IDR doesn't seem to be in active development. Therefore, a few bugs that make the program incompatible with the latest version of many python packages (including numpy) are present in the source code. To get around these bugs, I forked (made a copy of) the original repository and made two small changes to the source code. IDR now works, though only if Numpy, Matplotlib, and IDR itself are installed by the root user. In other words, you need to prepend `sudo` to each install command.

i.e.,

`sudo pip install numpy`

`sudo pip install matplotlib`

To install IDR then, clone my forked repository ([here](https://github.com/tdw-89/idr)), then run the setup script again with `sudo`

i.e.,

`git clone https://github.com/tdw-89/idr`

`cd idr`

`sudo python setup.py install`