#!/bin/bash
# Builds, installs and starts the package in a fresh Arch container, writes .SRCINFO: test.sh <folder>
set -euo pipefail

docker run --rm -v "$(realpath "$1"):/package" archlinux:base-devel bash -euc '
    pacman -Syu --noconfirm >/dev/null
    useradd -m builder
    echo "builder ALL=(ALL) NOPASSWD: ALL" > /etc/sudoers.d/builder
    cp -r /package /home/builder/package
    chown -R builder /home/builder/package
    cd /home/builder/package
    sudo -u builder makepkg -si --noconfirm --noprogressbar
    page="data:text/html,<body><script>document.body.append(6*7)</script>"
    sudo -u builder timeout 60 radium-browser --headless --no-sandbox --dump-dom "$page" | grep "42</body>"
    sudo -u builder makepkg --printsrcinfo > /package/.SRCINFO
'
