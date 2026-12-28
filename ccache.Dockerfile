# Helium's image comes with sccache, which can't cache anything compiled with modules.
FROM radium-build
USER root
ADD --checksum=sha256:fd8e69ccb112308b60e4d2af96dab4f862f92118d115a10510bd6bfd8f52285b \
    https://github.com/ccache/ccache/releases/download/v4.14.4/ccache-4.14.4-linux-x86_64-musl-static.tar.xz /tmp/ccache.tar.xz
RUN tar xf /tmp/ccache.tar.xz -C /usr/local/bin --strip-components=1 --wildcards '*/ccache'
USER builder
# depend mode and the sloppiness are what ccache needs for modules
ENV CCACHE_DIR=/ccache CCACHE_MAXSIZE=60G CCACHE_COMPILERCHECK=content CCACHE_DEPEND=1 CCACHE_SLOPPINESS=modules
