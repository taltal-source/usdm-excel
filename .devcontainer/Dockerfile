FROM mcr.microsoft.com/devcontainers/python:3.12-bullseye

# Node.js LTS (Claude Code の動作に必要)
RUN curl -fsSL https://deb.nodesource.com/setup_lts.x | bash - \
    && apt-get install -y nodejs \
    && rm -rf /var/lib/apt/lists/*

# uv (Python パッケージ管理)
RUN pip install --no-cache-dir uv