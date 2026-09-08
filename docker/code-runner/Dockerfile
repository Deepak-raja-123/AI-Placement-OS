# Minimal Python sandbox image for code execution
# Intentionally stripped down — no network, no secrets, no source code access
FROM python:3.11-slim

# Create an unprivileged user for code execution
RUN groupadd -r sandbox && useradd -r -g sandbox -d /sandbox -s /sbin/nologin sandbox

# Create isolated working directory owned by sandbox user
RUN mkdir -p /sandbox && chown sandbox:sandbox /sandbox

# Drop to unprivileged user
USER sandbox
WORKDIR /sandbox

# No CMD — container is invoked with code passed via stdin or mounted file
