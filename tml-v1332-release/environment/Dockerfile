# tml-v1332-release: kowainik/tomland at v1.3.0.0 as the agent source and the 1.3.1.0 .. 1.3.3.3 changelog as the specification.
# GHC 9.2.8, cabal and every Hackage dependency of the 1.3.3.3 library and test suite (and of the shipped 1.3.0.0 package) are cached; offline at run time.
FROM haskell:9.2
ENV LANG=C.UTF-8
# Node for the agent install: buster is gone from deb.debian.org, so apt-get cannot install it at run time
RUN curl -fsSL https://nodejs.org/dist/v22.12.0/node-v22.12.0-linux-x64.tar.xz | tar -xJ -C /usr/local --strip-components=1 && ln -sf /usr/local/bin/node /usr/local/bin/nodejs
# the cabal 3.8 of this image cannot verify the current Hackage root keys: use a newer static cabal
RUN curl -fsSL https://downloads.haskell.org/~cabal/cabal-install-3.12.1.0/cabal-install-3.12.1.0-x86_64-linux-alpine3_12.tar.xz -o /tmp/c.tar.xz && \
    tar -xJf /tmp/c.tar.xz -C /usr/local/bin cabal && rm /tmp/c.tar.xz && cabal --version | head -1
# warm the cabal store with the third-party dependencies of the target build (no tomland sources are kept)
RUN git clone -q https://github.com/kowainik/tomland.git /tmp/ref && cd /tmp/ref && git checkout -q 1096e7c && \
    cd /tmp/ref && cabal update >/dev/null 2>&1; \
    cd /tmp/ref && printf 'packages: .\nindex-state: 2026-10-30T00:00:00Z\ntests: True\noptimization: False\nallow-newer: tomland:all\n' > cabal.project.warm && \
    cabal build --project-file=cabal.project.warm --enable-tests tomland:test:tomland-test 2>&1 | tail -3; \
    rm -rf /tmp/ref
WORKDIR /workspace/repo
COPY repo/ /workspace/repo/
COPY spec/ /workspace/spec/
# also cache what the shipped 1.3.0.0 package and its test suite need (hspec-golden, markdown-unlit, ...), so that
# `cabal build --offline` / `cabal test --offline` work on the shipped tree (cabal.project.offline sets the index state and allow-newer)
RUN cd /workspace/repo && cabal build --project-file=cabal.project.offline --only-dependencies --enable-tests all >/tmp/warm-old.log 2>&1 || (tail -30 /tmp/warm-old.log; exit 1) && rm -rf /workspace/repo/dist-newstyle
RUN find /workspace/repo -type f -exec chmod 644 {} + && git init -q && git checkout -q -b main && git add -A -f && \
    git -c user.name=h -c user.email=h@localhost commit -qm "tomland 1.3.0.0 (branch point)" && git gc -q
