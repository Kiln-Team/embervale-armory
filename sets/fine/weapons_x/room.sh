#!/bin/bash
# waits until at least ${1:-5} GB may still be committed (at most 30 minutes); says so if not
for i in $(seq 90); do g=$(powershell -NoProfile -Command "[int]((Get-CimInstance Win32_OperatingSystem).FreeVirtualMemory/1MB)" | tr -d '\r'); [ "$g" -ge "${1:-5}" ] && exit 0; sleep 20; done; echo "NO ROOM: $g GB"; exit 1
