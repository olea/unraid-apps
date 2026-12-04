# Release and Community Applications submission

Use the contents of this directory as the root of `olea/unraid-sist2`. The app uses the Docker XML template on Unraid 7.1.4.

## Verify the package

```sh
node --test test/startup.test.cjs
python3 test/template.py
docker build --platform linux/amd64 --tag ghcr.io/olea/unraid-sist2:0.2.0 .
python3 test/smoke.py ghcr.io/olea/unraid-sist2:0.2.0
```

The smoke test keeps appdata in a disposable Docker volume shared by its test containers. It removes the volume after the last container stops, including when a check fails.

For a local install without a public registry, export the locally built image, transfer it to Unraid, then use the manual installation steps in [README.md](README.md).

```sh
docker save --output unraid-sist2-0.2.0-amd64.tar ghcr.io/olea/unraid-sist2:0.2.0
```

On an Unraid 7.1.4 test instance, import the template and map a small sample archive. Add a second read-only path at `/archives/photos` through **Add another Path**. Confirm that installing starts indexing, WebUI shows progress and then search, and the archive filter narrows results to one source. Remove and restore the second path to verify the shared search results follow the active mounts. Confirm that an interrupted first scan is requeued on startup and completed scans are reused. Keep separate appdata and host ports when testing alongside another installation.

## Publish and submit

1. Publish the contents of this directory in a public GitHub repository at `olea/unraid-sist2`, with default branch `main`. Enable GitHub Issues for the template support link.
2. Create and push the `v0.2.0` tag when ready to publish. The image workflow tests before pushing `ghcr.io/olea/unraid-sist2:0.2.0`. Set the GHCR package visibility to public and confirm the pinned tag can be pulled anonymously.
3. Open the [Community Applications submission portal](https://ca.unraid.net/submit/new), select the repository, and run **Validate** and **Scan**. Review the template and submit it for moderation when checks pass.
4. For subsequent releases, update the version in the template and in the local template test, review upstream index compatibility, and repeat verification before creating the next tag.

[Community Apps builder guide](https://ca.unraid.net/submit/help/builders) · [Template XML reference](https://ca.unraid.net/submit/help/repository-xml) · [GitHub Container Registry documentation](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry)
