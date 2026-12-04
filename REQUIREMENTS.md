# sist2 for Unraid requirements

- **A1** Provide a portable Docker v2 template targeting Unraid 7.1.4 on x86-64.
- **A2** Let the installer select the primary archive, appdata, and host search port. Accept named additional archives through Unraid’s **Add another Path** in the same container. Mount originals read-only and use separate writable storage for settings and indexes.
- **A3** Automatically index new archives and requeue interrupted scans on startup. Reuse existing scan indexes where possible and exclude removed archives from search.
- **A4** Offer shared browser search across all configured archives, with a filter by archive and indexing status at the same LAN URL. Keep the administration API inside the container.
- **A5** Package the source, container build, template, and repository profile for Community Applications submission by Ismael Olea.
- **A6** Use a shared OCR setting, defaulting to Spanish followed by English (`spa+eng`).
- **A7** Display the sist2 logo as the application icon in Unraid and Community Applications.

The [startup diagram](startup.puml) shows how the container implements A2–A4. See [README.md](README.md) to install and [RELEASE.md](RELEASE.md) to verify and submit.
