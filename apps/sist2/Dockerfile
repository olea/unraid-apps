FROM docker.io/sist2app/sist2:4.2.3

LABEL org.opencontainers.image.source="https://github.com/olea/unraid-apps" \
      org.opencontainers.image.description="sist2 with automatic archive indexing for Unraid" \
      org.opencontainers.image.licenses="GPL-3.0-only"

COPY apps/sist2/docker/secure-admin.cjs apps/sist2/docker/startup.cjs /opt/unraid-sist2/
RUN node /opt/unraid-sist2/secure-admin.cjs /root/sist2-admin/server
COPY LICENSE /opt/unraid-sist2/LICENSE

EXPOSE 4090/tcp 8080/tcp
ENTRYPOINT ["node", "/opt/unraid-sist2/startup.cjs"]
