# Changelog

## 2026-12-10

- Prepared sist2 0.3.0 with a stock Elasticsearch companion, a LAN admin port, and automatic jobs for multiple read-only mounts. Updated the sist2 image, Compose file, Unraid template, validation, smoke tests, workflow, and documentation. REQ-002 covers the companion, REQ-004 covers LAN access, and DEBT-003 tracks deferred password protection. The SQLite release must be replaced with a fresh install and full scan. SQLite search indexes and custom tags are not migrated.

- The operator confirmed search across two archives, filtering by archive, and admin access on a test Unraid server. Recorded the checks in the release guide and narrowed the pending Unraid verification under DEBT-001. No breaking changes.

## 2026-12-11

- Prepared `sist2-sqlite` 0.4.0 as a single-container alternative in `apps/sist2-sqlite/`. Added its startup wrapper, tests, startup diagram, guides, `templates/sist2-sqlite.xml`, independent GitHub Actions workflow, and dedicated GHCR image and Git tag names. Superseded the Elasticsearch-only requirements and companion decision under REQ-005 through REQ-008, DEC-004, and DEC-005. Built and smoke-tested the amd64 image and assembled a local Unraid test bundle. Recorded the remaining manual and catalog checks under DEBT-011. The 0.3.0 Elasticsearch template and image remain available during the transition. Switching to SQLite requires fresh appdata and reindexing.
- Added an optional read-only second archive field to `templates/sist2-sqlite.xml` after a manual Unraid test reported missing mount arguments. Updated the install and release guides, template validation, and smoke test, and recorded DEC-006. The existing Docker image supports the new mount path. No breaking changes.
- Reviewed the operator’s SQLite template changes, including the fixed `/var/empty` bind mount, removal of the optional archive field, and new appdata default. XML syntax passed; the existing template check and guides still describe the previous archive fields. The review itself modified no files or modules. No breaking changes from the review.
- Aligned SQLite requirements, startup diagram, install and release guides, and template and smoke tests with the operator-verified fixed mount and user-added paths. Recorded REQ-009 and DEC-007 and updated DEBT-011. The Docker image and operator's XML were retained. No breaking changes to the runtime.
- Updated the SQLite image's OCI license label in `apps/sist2-sqlite/Dockerfile` to `GPL-3.0-or-later`, matching `GPLv3.0+` in the Unraid template. Added checks in the template and smoke tests. No breaking changes.
- Changed the SQLite release candidate's image tag from `0.4.0` to `20261211` and updated its XML template, release workflow, validation, and guides. Recorded REQ-010 and DEC-008. The first date-based image uses Git tag `sist2-sqlite-v20261211`. Existing manual test installations must update the image tag to use the date-based image. No runtime or data-format changes.
- Published `ghcr.io/olea/unraid-sist2-sqlite:20261211` and verified an anonymous `linux/amd64` pull. The GitHub Actions checks passed, and the tested local image was pushed directly after the workflow's publishing step failed. No source files or modules changed during publication. No breaking changes.
- Retired the legacy Elasticsearch entry under DEC-009 by removing `apps/sist2/`, `templates/sist2.xml`, and its publishing workflow. Updated the catalog guides and recorded DEBT-001 and DEBT-002 as obsolete. Existing Elasticsearch installations must switch to a current template and use fresh appdata to install from the catalog.
- Deleted the retired Elasticsearch container package `ghcr.io/olea/unraid-sist2` under DEC-009. Removed `0.2.0` first, then deleted the package containing `0.3.0`. Verified package removal and confirmed the public `ghcr.io/olea/unraid-sist2-sqlite:20261211` digest. Removed the temporary maintenance branch. Only CHANGELOG.md changed in the catalog. Existing Elasticsearch installations can no longer pull their image from GHCR.
- Updated HANDOUT.md with the project documentation map, the sist2-sqlite template and release workflow, and the recorded verification. Linked the legacy package retirement under DEC-009 and the outstanding Community Applications checks under DEBT-011. The handout and changelog were the only files changed. No breaking changes.

## 2026-12-14

- Retired FITSInn under REQ-011 and DEC-010. Removed `apps/fitsinn/` and `templates/fitsinn.xml`, updated README.md and HANDOUT.md, and recorded the scope and rationale in REQUIREMENTS.md and DECISIONS.md. New installations can no longer use this catalog for FITSInn. Existing deployments and stored data are unchanged.
