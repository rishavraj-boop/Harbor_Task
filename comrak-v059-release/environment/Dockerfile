# comrak-v059-release: kivikakk/comrak at v0.50.0 as the agent source and the 0.51.0-0.59.0 changelog/API listing as the specification.
# A Rust toolchain and the crates of both the v0.50.0 and v0.59.0 builds are cached; offline at run time.
FROM rust:1-bookworm
ENV LANG=C.UTF-8 DEBIAN_FRONTEND=noninteractive CARGO_TERM_COLOR=never
RUN apt-get update -qq && apt-get install -y -qq python3 git patch >/dev/null 2>&1
RUN git clone -q https://github.com/kivikakk/comrak.git /tmp/ref && cd /tmp/ref && \
    for t in v0.50.0 v0.59.0; do git checkout -q $t && rm -f Cargo.lock && \
      (cargo fetch 2>&1 | tail -1; cargo test --no-run 2>&1 | tail -1); git checkout -q -- . ; done; \
    cd / && rm -rf /tmp/ref
WORKDIR /workspace/repo
COPY repo/ /workspace/repo/
COPY spec/ /workspace/spec/
RUN git init -q -b main && git add -A && \
    git -c user.name=m -c user.email=m@localhost commit -qm "comrak 0.50.0 (branch point)" && git gc -q
