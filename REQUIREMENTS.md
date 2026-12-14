# Unraid Apps requirements

## sist2

- **A1** Provide a Docker v2 template for Unraid 7.1.4 on x86-64.
- **A2** (superseded for SQLite by [REQ-009](#req-009)) Let the installer select the primary archive, appdata, and host search port. Accept named additional archives through **Add another Path** in the same container. Mount originals read-only and use separate writable storage for settings and indexes.
- **A3** Automatically index new archives and requeue interrupted scans on startup. Reuse scan files where possible and exclude removed archives from search.
- **A4** (superseded by [REQ-003](#req-003)) Offer shared browser search across configured archives, with a filter by archive and indexing status at the same LAN URL. Keep the administration API inside the container.
- **A5** Package sist2 for Community Applications in the `olea/unraid-apps` catalog maintained by Ismael Olea.
- **A6** Use a shared OCR setting, defaulting to Spanish followed by English (`spa+eng`).
- **A7** Display the sist2 logo as the application icon in Unraid and Community Applications.
- **REQ-001** (superseded by [REQ-007](#req-007)) Follow the [sist2 0.3.0 startup flow](https://github.com/olea/unraid-apps/blob/sist2-v0.3.0/apps/sist2/startup.puml) for archive discovery, indexing, recovery, and search availability.

<a id="req-002"></a>

- **REQ-002** (superseded by [REQ-005](#req-005)) Use a separate single-node Elasticsearch container with persistent storage on the app's private Docker bridge. Start the new release with fresh appdata and Elasticsearch storage. Existing SQLite databases and tags do not need to be migrated.

<a id="req-003"></a>

- **REQ-003** (superseded by [REQ-004](#req-004)) Serve shared search, the archive filter, and indexing status on LAN port 4090. Allow administrators to reach sist2 through LAN host port 4091, mapped to container port 8080, with password protection. Keep Elasticsearch on the app's private Docker network without a published port.

<a id="req-004"></a>

- **REQ-004** (superseded by [REQ-006](#req-006)) Serve shared search, the archive filter, and indexing status on LAN port 4090. Publish the admin UI and API on LAN host port 4091, mapped to container port 8080. LAN access is the access boundary for this release. Password protection is deferred under DEBT-003. Keep Elasticsearch on the app's private Docker network without a published port.

<a id="req-005"></a>

- **REQ-005** Provide separate Unraid templates for `sist2-opensearch` and `sist2-sqlite`. Connect the OpenSearch variant to the Unraid store's OpenSearch app using a configurable address and port, and verify its default configuration. Run the SQLite variant in one container with a local search index.

<a id="req-006"></a>

- **REQ-006** Install one variant per server. Serve shared search, the archive filter, and indexing status on LAN port 4090 by default. Publish the admin UI and API on LAN host port 4091, mapped to container port 8080. LAN access remains the access boundary, with authentication deferred under DEBT-003. Switching variants requires fresh appdata and indexing.

<a id="req-007"></a>

- **REQ-007** Validate the read-only archive mounts, connect to OpenSearch or prepare SQLite according to the variant, then index and serve search across enabled archives.
<a id="req-008"></a>

- **REQ-008** Follow the [sist2-sqlite startup diagram](apps/sist2-sqlite/startup.puml) for local search index recovery, indexing, and browser access.

<a id="req-009"></a>

- **REQ-009** In SQLite, retain the fixed read-only `/var/empty` mount at `/archive`. Let the installer select appdata and the host search port and add real archive directories through **Add another Path** as named, read-only mounts under `/archives/`. Keep appdata writable and separate from the archive paths.

<a id="req-010"></a>

- **REQ-010** Version SQLite images by release date using the `YYYYMMDD` format. Publish each image from its matching `sist2-sqlite-vYYYYMMDD` Git tag. [DEC-008](DECISIONS.md#dec-008)

## Catalog scope

<a id="req-011"></a>

- **REQ-011** Exclude FITSInn and its Compose stack from the Unraid catalog. [DEC-010](DECISIONS.md#dec-010)
