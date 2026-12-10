# syntax=docker/dockerfile:1
FROM python:3.13.7-slim-bookworm AS runtime
WORKDIR /workspace
RUN --mount=type=cache,target=/var/cache/apt,sharing=locked \
    --mount=type=cache,target=/var/lib/apt,sharing=locked \
    sed -i 's|http://deb.debian.org|https://deb.debian.org|g' /etc/apt/sources.list.d/debian.sources \
    && apt-get -o Acquire::Retries=3 update \
    && apt-get -o Acquire::Retries=3 install -y --no-install-recommends clang-16 gcc libc6-dev \
    && ln -s /usr/bin/clang-16 /usr/local/bin/clang \
    && groupadd --gid 10001 compiler \
    && useradd --uid 10001 --gid compiler --create-home compiler \
    && mkdir /artifacts && chown compiler:compiler /artifacts /workspace
ENV PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY --chown=10001:10001 . /workspace
USER 10001:10001
LABEL org.opencontainers.image.title="mini-C compiler course project"
ENTRYPOINT ["python", "scripts/container.py"]
CMD ["stage"]
