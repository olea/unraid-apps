# Unraid Apps requirements

## sist2

- **A1** Provide a Docker v2 template for Unraid 7.1.4 on x86-64.
- **A2** Let the installer select the primary archive, appdata, and host search port. Accept named additional archives through **Add another Path** in the same container. Mount originals read-only and use separate writable storage for settings and indexes.
- **A3** Automatically index new archives and requeue interrupted scans on startup. Reuse scan files where possible and exclude removed archives from search.
- **A4** (superseded by [REQ-003](#req-003)) Offer shared browser search across configured archives, with a filter by archive and indexing status at the same LAN URL. Keep the administration API inside the container.
- **A5** Package sist2 for Community Applications in the `olea/unraid-apps` catalog maintained by Ismael Olea.
- **A6** Use a shared OCR setting, defaulting to Spanish followed by English (`spa+eng`).
- **A7** Display the sist2 logo as the application icon in Unraid and Community Applications.
- **REQ-001** Follow the [sist2 startup flow](apps/sist2/startup.puml) for archive discovery, indexing, recovery, and search availability.

<a id="req-002"></a>

- **REQ-002** Use a separate single-node Elasticsearch container with persistent storage on the app's private Docker bridge. Start the new release with fresh appdata and Elasticsearch storage. Existing SQLite databases and tags do not need to be migrated.

<a id="req-003"></a>

- **REQ-003** (superseded by [REQ-004](#req-004)) Serve shared search, the archive filter, and indexing status on LAN port 4090. Allow administrators to reach sist2 through LAN host port 4091, mapped to container port 8080, with password protection. Keep Elasticsearch on the app's private Docker network without a published port.

<a id="req-004"></a>

- **REQ-004** Serve shared search, the archive filter, and indexing status on LAN port 4090. Publish the admin UI and API on LAN host port 4091, mapped to container port 8080. LAN access is the access boundary for this release. Password protection is deferred under DEBT-003. Keep Elasticsearch on the app's private Docker network without a published port.
