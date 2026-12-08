# pugixml-v116-release: zeux/pugixml at 1.12.1 as the agent source and the 1.15/1.16 changelog + manual as the specification.
FROM gcc:14-bookworm
ENV LANG=C.UTF-8 DEBIAN_FRONTEND=noninteractive
RUN apt-get update -qq && apt-get install -y -qq python3 git patch cmake make >/dev/null 2>&1
WORKDIR /workspace/repo
COPY repo/ /workspace/repo/
COPY spec/ /workspace/spec/
RUN git init -q -b main && git add -A && \
    git -c user.name=m -c user.email=m@localhost commit -qm "pugixml 1.12.1 (branch point)" && git gc -q
