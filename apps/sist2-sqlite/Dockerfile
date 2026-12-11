FROM docker.io/sist2app/sist2:4.2.3

LABEL org.opencontainers.image.source="https://github.com/olea/unraid-apps" \
      org.opencontainers.image.description="sist2 with single-container SQLite search for Unraid" \
      org.opencontainers.image.licenses="GPL-3.0-or-later"

COPY apps/sist2-sqlite/docker/secure-admin.cjs apps/sist2-sqlite/docker/startup.cjs /opt/unraid-sist2-sqlite/
RUN node /opt/unraid-sist2-sqlite/secure-admin.cjs /root/sist2-admin/server
COPY LICENSE /opt/unraid-sist2-sqlite/LICENSE

EXPOSE 4090/tcp 8080/tcp
ENTRYPOINT ["node", "/opt/unraid-sist2-sqlite/startup.cjs"]
