# Release sist2

The app is published from the shared `olea/unraid-apps` repository and uses the Docker XML template on Unraid 7.1.4.

## Verify the package

Run these commands from the repository root.

```sh
node --test apps/sist2/test/startup.test.cjs
python3 apps/sist2/test/template.py
docker compose --env-file /dev/null -f apps/sist2/elasticsearch.compose.yaml config --quiet
docker build --platform linux/amd64 --file apps/sist2/Dockerfile --tag unraid-sist2:test .
python3 apps/sist2/test/smoke.py unraid-sist2:test
```

The smoke test starts a disposable project from the Elasticsearch Compose file and uses loopback-only ports for the sist2 test containers. It verifies admin access, unpublished Elasticsearch ports, combined search, removal and restoration, and reuse of scan files. It removes the project and volumes after testing.

For a local install without a public registry, export the locally built image, transfer it to Unraid, then use the manual installation steps in [README.md](README.md).

```sh
docker tag unraid-sist2:test ghcr.io/olea/unraid-sist2:0.3.0
docker save --output unraid-sist2-0.3.0-amd64.tar ghcr.io/olea/unraid-sist2:0.3.0
```

On an Unraid 7.1.4 test instance, start the companion, import the template, and map a small sample archive. Add a second read-only path at `/archives/photos` through **Add another Path**. Confirm that installing starts indexing, WebUI shows progress and then search, and the archive filter narrows results to one source. Open the admin UI from the trusted LAN on port 4091. Remove and restore the second path to verify search follows the active mounts. Confirm that an interrupted first scan is requeued on startup and completed scans are reused.

The operator confirmed search across both test archives, filtering by archive, and access to the admin UI on a test Unraid server. The exact Unraid version and XML import path are still to be recorded.

## Publish and submit

1. If the GHCR package already exists, grant GitHub Actions access to it from `olea/unraid-apps` in the package settings and link the package to the shared repository.
2. Push the `sist2-v0.3.0` tag for the reviewed commit. The workflow tests before publishing `ghcr.io/olea/unraid-sist2:0.3.0`. Confirm the pinned tag is public and can be pulled anonymously before publishing the updated template on `main`.
3. In the [Community Applications submission portal](https://ca.unraid.net/submit/new), select the public `olea/unraid-apps` repository and run **Validate** and **Scan**. Review the sist2 template and submit it for moderation when the checks pass.
4. For subsequent releases, update the version in the template and local template test, review upstream index compatibility, and repeat verification before creating the next `sist2-vX.Y.Z` tag.

[Community Apps builder guide](https://ca.unraid.net/submit/help/builders) · [Template XML reference](https://ca.unraid.net/submit/help/repository-xml) · [GitHub Container Registry documentation](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry)
