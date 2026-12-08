# fmt-v1220-release: fmtlib/fmt at 12.0.0 as the agent source and the 12.1.0 / 12.2.0 changelog as the specification.
FROM gcc:14-bookworm
ENV LANG=C.UTF-8 DEBIAN_FRONTEND=noninteractive
RUN apt-get update -qq && apt-get install -y -qq python3 git patch cmake make >/dev/null 2>&1
WORKDIR /workspace/repo
COPY repo/ /workspace/repo/
COPY spec/ /workspace/spec/
RUN git init -q -b main && git add -A -f && \
    git -c user.name=m -c user.email=m@localhost commit -qm "fmt 12.0.0 (branch point)" && git gc -q
