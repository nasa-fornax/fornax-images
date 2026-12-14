#!/bin/bash


# install copilot
curl -fsSL https://gh.io/copilot-install | PREFIX="/opt/envs/base" bash

# insall claude
curl -fsSL https://claude.ai/install.sh | bash
cp -L ~/.local/bin/claude /opt/envs/base/bin/