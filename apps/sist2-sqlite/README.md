# sist2-sqlite for Unraid

Search one or more read-only archive folders with [sist2](https://github.com/sist2app/sist2). The SQLite variant runs in one container and targets Unraid 7.1.4 on x86-64. Appdata stores the SQLite search index, scan files, thumbnails, settings, and logs.

## Install

1. Stop any previous sist2 variant before installing. Choose a fresh appdata directory. The default is `/mnt/user/appdata/sist2-sqlite`. Switching variants requires indexing the archives again.
2. Select **sist2-sqlite** in Community Applications when available. For manual installation, copy [sist2-sqlite.xml](../../templates/sist2-sqlite.xml) to `/boot/config/plugins/dockerMan/templates-user/my-sist2-sqlite.xml` and select it under **Docker → Add Container**. Use **Bridge** networking.
3. Keep the **Don't modify** field at `/var/empty`. The template mounts this empty directory read-only at `/archive` to satisfy the image's startup requirements. It can appear as an empty collection named `archive`.
4. For each directory you want indexed, choose **Add another Path, Port, Variable, Label or Device** → **Path**. Fill in **Host Path** with an existing directory on Unraid and **Container Path** with a unique destination such as `/archives/photos`. Select **Read Only** and click **Add**. Check that the new row appears in the main editor before clicking **Apply**.
5. In sist2, the collection is named after the final component of **Container Path**, such as `photos`. The **Name** field labels the row in Unraid. Collection names can use letters, digits, underscores, and hyphens, and must start with a letter or digit. The name `archive` is reserved for the fixed mount.
6. Apply the template and open **WebUI** on port `4090`. The app creates one job per mounted archive and opens shared search once indexing finishes. Use the archive filter to select the collections to search.

For a manual test before publication, load the supplied amd64 image on the Unraid host from the test bundle directory. The loaded tag matches the template.

```sh
docker image load --input sist2-sqlite-20261211-amd64.tar
```

## Operate

- Use both ports only on the trusted LAN. Port `4091` opens the admin UI and API without a sign-in prompt. Use it to inspect jobs and task history or manually run a scan.
- Keep `spa+eng` for Spanish and English OCR, choose other installed Tesseract languages, or enter `off` to skip OCR. The setting applies to all archive jobs.
- Remove a user-added **Path** row in Unraid to detach a folder. Removing a folder rebuilds the SQLite catalog from the remaining scan files. Restoring the same mount can reuse its retained scan file.
- If a directory is missing from search, check Unraid's generated Docker command for its host path and `/archives/NAME` destination. Inspect the running container's mounts from the Unraid terminal. The last column should be `false` for archive folders.

```sh
docker inspect --format '{{range .Mounts}}{{println .Source .Destination .RW}}{{end}}' sist2-sqlite
```
- File-format capabilities depend on the upstream sist2 version. [Supported formats](https://github.com/sist2app/sist2/tree/v4.2.3#format-support)

See the [release guide](RELEASE.md) for build and verification steps. Report packaging issues in the [catalog issue tracker](https://github.com/olea/unraid-apps/issues).
