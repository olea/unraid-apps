# Release sist2-sqlite

The SQLite variant is published from the shared `olea/unraid-apps` repository. The retired Elasticsearch release is documented in its [archived 0.3.0 release guide](https://github.com/olea/unraid-apps/blob/sist2-v0.3.0/apps/sist2/RELEASE.md).

## Verify the package

Run these commands from the repository root.

```sh
node --test apps/sist2-sqlite/test/startup.test.cjs
python3 apps/sist2-sqlite/test/template.py
docker build --platform linux/amd64 --file apps/sist2-sqlite/Dockerfile --tag unraid-sist2-sqlite:test .
python3 apps/sist2-sqlite/test/smoke.py unraid-sist2-sqlite:test
```

The smoke test runs the SQLite container with loopback-only ports and a disposable appdata volume. It mounts an empty directory at `/archive` and named test directories under `/archives/`. It verifies admin access, combined search and filtering, archive removal and restoration, and rebuilding a missing search index from retained scan files.

For a local install without a public registry, export the locally built image, transfer it to Unraid, then use the manual installation steps in [README.md](README.md).

```sh
docker tag unraid-sist2-sqlite:test ghcr.io/olea/unraid-sist2-sqlite:20261211
docker save --output sist2-sqlite-20261211-amd64.tar ghcr.io/olea/unraid-sist2-sqlite:20261211
```

On an Unraid test instance, stop the previous sist2 variant if present. Import `sist2-sqlite.xml`, select fresh appdata, and keep the fixed `/var/empty` field. Use **Add another Path** to mount two read-only test directories under `/archives/`. Confirm that Unraid passes the named mounts to Docker, that search finds documents from both folders, and that each can be selected in the archive filter. Open port 4091 and check the jobs. Remove one added path and apply the change to verify that its results disappear.

The operator confirmed the fixed-mount template passes the user-added mounts to Docker and works with the current image in Unraid.

## Publish and submit

1. If the GHCR package already exists, grant GitHub Actions access to it from `olea/unraid-apps` in the package settings and link the package to the shared repository.
2. Push the `sist2-sqlite-v20261211` tag for the reviewed commit. The workflow tests before publishing `ghcr.io/olea/unraid-sist2-sqlite:20261211`. Confirm the pinned tag is public and can be pulled anonymously before publishing the new template on `main`.
3. In the [Community Applications submission portal](https://ca.unraid.net/submit/new), select the public `olea/unraid-apps` repository and run **Validate** and **Scan**. Review the sist2 template and submit it for moderation when the checks pass.
4. For subsequent releases, use the release date in `YYYYMMDD` format in the template and in the `sist2-sqlite-vYYYYMMDD` Git tag. Review upstream index compatibility and repeat verification before tagging the release.

[Community Apps builder guide](https://ca.unraid.net/submit/help/builders) · [Template XML reference](https://ca.unraid.net/submit/help/repository-xml) · [GitHub Container Registry documentation](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry)
