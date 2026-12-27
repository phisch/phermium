#!/bin/bash
# Removes preinstalled tools from a GitHub runner, Chromium needs the space.
set -euo pipefail
df -h / /mnt || true
sudo rm -rf /opt/ghc /opt/hostedtoolcache/* /opt/az /opt/microsoft /opt/google \
    /usr/local/lib/android /usr/local/.ghcup /usr/local/share/powershell \
    /usr/local/share/boost /usr/local/share/chromium /usr/lib/jvm \
    /usr/lib/google-cloud-sdk /usr/lib/dotnet /usr/share/dotnet /usr/share/swift
docker image prune -af >/dev/null
df -h /
