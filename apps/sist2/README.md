# sist2 for Unraid

Browse and search one or more read-only archives with [sist2](https://github.com/sist2app/sist2) and Elasticsearch. The Docker template targets Unraid 7.1.4 on x86-64. Elasticsearch stores the search catalog in its own volume. sist2 appdata stores scan files, thumbnails, settings, and logs.

Maintainer is Ismael Olea <ismael@olea.org>. Use the [issue tracker](https://github.com/olea/unraid-apps/issues) for package support.

## Install

### Start Elasticsearch

Save [the companion Compose file](elasticsearch.compose.yaml) from this repository and start it on the Unraid host from the directory containing the file. It runs Elastic's stock single-node image, creates `sist2-search_default`, and keeps port 9200 inside that network. Attach only trusted containers to the network. The node uses a 2 GB Java heap and needs additional memory for the operating system and file cache. Ensure the Docker data filesystem has enough free space for indexing. Elasticsearch can block index writes at its flood-stage disk watermark. Follow Elastic's Docker host settings if Elasticsearch reports a `vm.max_map_count` bootstrap error. [Elastic Docker requirements](https://www.elastic.co/docs/deploy-manage/deploy/self-managed/install-elasticsearch-docker-prod) · [Elasticsearch disk watermarks](https://www.elastic.co/docs/troubleshoot/elasticsearch/fix-watermark-errors)

```sh
docker compose --env-file /dev/null -f elasticsearch.compose.yaml up -d
docker compose --env-file /dev/null -f elasticsearch.compose.yaml ps
```

Wait for Elasticsearch to show as healthy before installing sist2.

If `docker compose version` is unavailable, you can start the companion with Docker Engine alone. Run this alternative on a fresh test server.

```sh
docker network create sist2-search_default
docker volume create sist2-search_search-data
docker run --detach --name sist2-search-elasticsearch-1 \
  --network sist2-search_default --network-alias elasticsearch \
  --restart unless-stopped \
  --mount type=volume,source=sist2-search_search-data,target=/usr/share/elasticsearch/data \
  --env discovery.type=single-node --env xpack.security.enabled=false \
  --env 'ES_JAVA_OPTS=-Xms2g -Xmx2g' \
  docker.elastic.co/elasticsearch/elasticsearch:8.19.26
```

Run the health check until the status is `yellow` or `green`.

```sh
docker exec sist2-search-elasticsearch-1 curl -fsS \
  'http://127.0.0.1:9200/_cluster/health?wait_for_status=yellow&timeout=5s'
```

### Install sist2

1. In Unraid, open **Apps**, search for **sist2**, and select **Install** once the app is listed. For manual installation, add [templates/sist2.xml](../../templates/sist2.xml) to the Unraid flash drive at `/boot/config/plugins/dockerMan/templates-user/my-sist2.xml`, then open **Docker → Add Container** and select **sist2** under **User templates**.
2. Select the `sist2-search_default` network and the primary **Archive directory**. Choose a new **Appdata** directory outside all archives. Keep the **Search port** at 4090 and the **Admin port** at 4091, or choose free ports.
3. For each additional share, select **Add another Path, Port, Variable, Label or Device**, choose **Path**, and enter its existing **Host Path**. Set **Container Path** to `/archives/NAME` and **Access Mode** to **Read Only**. For example, map `/mnt/user/photographs` to `/archives/photographs`. Use a unique name made of letters, digits, hyphens, or underscores, starting with a letter or digit. The primary archive uses the name `archive`.
4. Keep **OCR languages** at `spa+eng` for Spanish first and English second across every archive. You can enter another combination of installed Tesseract codes or use `off`.
5. Select **Apply** and open **WebUI**. New archives are indexed automatically. After indexing, use sist2’s archive filter to select one or more collections. If Unraid stops the container during indexing, the next start retries the interrupted archive.

For the first Elasticsearch install, use fresh sist2 appdata and a fresh Elasticsearch volume. Existing SQLite jobs, search indexes, and custom tags are not migrated. Keep the original archive paths mounted read-only and let the app scan them again. [Build and release instructions](RELEASE.md)

## Use and maintain

- The search UI is for a trusted LAN. Anyone who can reach it can browse and download indexed originals. Keep the port private to the LAN. Tag changes require internal authorization.
- File-format support depends on upstream sist2. Text, OCR, previews, and metadata vary by format. [Supported formats](https://github.com/sist2app/sist2/tree/v4.2.3#format-support)
- Open `http://UNRAID-IP:4091/` from the trusted LAN. Anyone who can reach that port can administer sist2 without signing in. Use the admin UI to inspect jobs, task history, and indexing errors, or run a scan. Keep both ports private to the LAN.
- Add and remove archive mounts in Unraid. On restart, the app configures one job per mount and applies the shared OCR settings. Removing an archive rebuilds the Elasticsearch catalog using the remaining scan files. Restoring it can reuse the retained scan file. The rebuild clears Elasticsearch-only tag edits.
- Keep each mount name paired with its source. Use a new name for a different additional archive. If replacing the primary archive, use new appdata.
- Run a manual incremental scan from the job page when the task list is idle. To retry a failed initial scan, fix the problem, run a full scan in the admin UI, wait for the scan and index to finish, then restart the sist2 container.

The wrapper uses the [Unlicense](../../LICENSE). [Upstream sist2 v4.2.3](https://github.com/sist2app/sist2/tree/v4.2.3) uses GPL-3.0-only. The [Dockerfile](Dockerfile) and [admin changes](docker/secure-admin.cjs) document how this image is built from upstream.
