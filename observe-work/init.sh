#! /bin/bash

# the current code requires observe to be installed in the following directory
OBSERVE_HOME="$HOME/observe"

# add current work directory to the observe home directory
if [ -e "$OBSERVE_HOME/work" ] || [ -L "$OBSERVE_HOME/work" ]; then
    rm -rf -- "$OBSERVE_HOME/work"
fi
ln -sT "$(pwd)" "$OBSERVE_HOME/work"

# add classical and tools directories symlink to current work directory if not already present
for name in classical tools; do
    if [ -e "$name" ] || [ -L "$name" ]; then
        rm -rf -- "$name"
    fi
    ln -sT "$OBSERVE_HOME/$name" "$name"
done