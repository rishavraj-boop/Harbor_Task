# toml11-v440-release: ToruNiina/toml11 at v3.8.1 as the agent source and the v4.4.0 docs/README as the specification.
# gcc 14, CMake and Ninja are installed; offline at run time. The tests vendor doctest.
FROM gcc:14-bookworm
ENV DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8
RUN apt-get update -qq && apt-get install -y -qq cmake ninja-build python3 git patch >/dev/null 2>&1
WORKDIR /workspace/repo
COPY repo/ /workspace/repo/
COPY spec/ /workspace/spec/
RUN find /workspace/repo -type f -exec chmod 644 {} + && git init -q -b main && git add -A && \
    git -c user.name=c -c user.email=c@localhost commit -qm "toml11 v3.8.1 (branch point)" && git gc -q
