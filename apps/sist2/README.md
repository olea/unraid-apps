# sist2 for Unraid

Browse and search one or more archives with [sist2](https://github.com/sist2app/sist2). This package targets Unraid 7.1.4 on x86-64 and uses one container and one SQLite search interface. The archive filter selects collections by name. Each original archive is mounted read-only. Appdata stores the search index, thumbnails, and configuration.

Maintainer is Ismael Olea <ismael@olea.org>. Use the [issue tracker](https://github.com/olea/unraid-apps/issues) for package support.

## Install

1. In Unraid, open **Apps**, search for **sist2**, and select **Install** once the app is listed. For manual installation, add [templates/sist2.xml](../../templates/sist2.xml) to the Unraid flash drive at `/boot/config/plugins/dockerMan/templates-user/my-sist2.xml`, then open **Docker → Add Container** and select **sist2** under **User templates**.
2. Select the primary **Archive directory**. Choose an **Appdata** directory outside all archives. Keep the **Search port** at 4090 or choose a free port.
3. For each additional share, select **Add another Path, Port, Variable, Label or Device**, choose **Path**, and enter its existing **Host Path**. Set **Container Path** to `/archives/NAME` and **Access Mode** to **Read Only**. For example, map `/mnt/user/photographs` to `/archives/photographs`. Use a unique name made of letters, digits, hyphens, or underscores, starting with a letter or digit. The primary archive uses the name `archive`.
4. Keep **OCR languages** at `spa+eng` for Spanish first and English second across every archive. You can enter another combination of installed Tesseract codes or use `off`.
5. Select **Apply** and open **WebUI**. New archives are indexed automatically. After indexing, use sist2’s archive filter to select one or more collections. If Unraid stops the container during indexing, the next start retries the interrupted archive.

For manual installation before the image is publicly available, load a prebuilt archive with the Unraid browser terminal:

```sh
docker load -i /path/on/unraid/unraid-sist2-0.2.0-amd64.tar.gz
```

The archive must contain the same versioned image name as the XML. Alternatively, build the image from this repository and transfer it with `docker save` and `docker load`. [Build and release instructions](RELEASE.md)

## Upgrade from 0.1.0

Edit the existing container and change its **Repository** to `ghcr.io/olea/unraid-sist2:0.2.0`. Keep the primary host archive, its `/archive` target, and appdata. Add paths as shown above. The existing `archive` index is reused when OCR settings stay the same. Change the existing **OCR languages** field to `spa+eng` to opt into bilingual OCR. Changing OCR settings triggers a full scan for each affected archive.

## Use and maintain

- The search UI is for a trusted LAN. Anyone who can reach it can browse and download indexed originals. Keep the port private to the LAN. Tag changes require internal authorization.
- File-format support depends on upstream sist2. Text, OCR, previews, and metadata vary by format. [Supported formats](https://github.com/sist2app/sist2/tree/v4.2.3#format-support)
- If WebUI reports an indexing error, check the container logs in Unraid. Use the container's **Console** to inspect the job and task history.
- To remove an additional archive, remove its path in Unraid and apply the update. The app rebuilds the shared search index from the remaining scan indexes. The removed archive’s scan cache remains in appdata for reuse if you restore that same archive.
- Keep each mount name paired with its source. Use a new name for a different additional archive. If replacing the primary archive, use new appdata.
- Run a manual incremental scan when the task list is idle. Replace `archive` below with the collection name for an additional archive.

```sh
curl -fsS http://127.0.0.1:8080/api/task
curl -fsS http://127.0.0.1:8080/api/task/history
curl -fsS -X POST http://127.0.0.1:8080/api/job/archive/run
```

To retry a failed initial scan after fixing the reported problem, queue a full scan from the container console, wait for a successful scan and index, then restart the container to bring up the search frontend.

```sh
curl -fsS -X POST 'http://127.0.0.1:8080/api/job/archive/run?full=true'
```

The wrapper uses the [Unlicense](../../LICENSE). [Upstream sist2 v4.2.3](https://github.com/sist2app/sist2/tree/v4.2.3) uses GPL-3.0-only. The [Dockerfile](Dockerfile) and [admin changes](docker/secure-admin.cjs) document how this image is built from upstream. The admin API listens on loopback and frontend launch logging omits arguments.
