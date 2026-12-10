# Changelog

## 2026-12-10

- Prepared sist2 0.3.0 with a stock Elasticsearch companion, a LAN admin port, and automatic jobs for multiple read-only mounts. Updated the sist2 image, Compose file, Unraid template, validation, smoke tests, workflow, and documentation. REQ-002 covers the companion, REQ-004 covers LAN access, and DEBT-003 tracks deferred password protection. The SQLite release must be replaced with a fresh install and full scan. SQLite search indexes and custom tags are not migrated.

- The operator confirmed search across two archives, filtering by archive, and admin access on a test Unraid server. Recorded the checks in the release guide and narrowed the pending Unraid verification under DEBT-001. No breaking changes.
