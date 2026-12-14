#!/bin/zsh
# Compile the two Swift tools next to this script (binaries are not committed).
H=${0:A:h}; cd $H && swiftc -O enc.swift -o enc 2>&1 | grep -E "error" ; swiftc -O vidtool.swift -o vidtool 2>&1 | grep -E "error"; ls -l enc vidtool
