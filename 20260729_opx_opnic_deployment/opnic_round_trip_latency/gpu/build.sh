#!/bin/bash

# Find the latest CUDA version installed
CUDA_PATH=$(ls -d /usr/local/cuda-*/ | sed 's/\/$//' | sort -t'-' -k2,2V -k3,3V | tail -n 1)

# Check if CUDA path was found
if [ -z "$CUDA_PATH" ]; then
    echo "No CUDA installation found."
    exit 1
fi

# Extract the version number from the CUDA path
export CUDA_VERSION=$(basename $CUDA_PATH | cut -d'-' -f2)

# build it
mkdir -p .build
cd .build
cmake .. -DCMAKE_CUDA_COMPILER=/usr/local/cuda-$CUDA_VERSION/bin/nvcc
cmake --build . -j$(nproc)