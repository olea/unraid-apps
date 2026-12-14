# Decisions

## DEC-001 (2026-12-10) — Stock Elasticsearch companion

Superseded by [DEC-004](#dec-004).

**Question.** How should the Unraid 7.1.4 template reach Elasticsearch?

**Decision.** Define the stock Elasticsearch 8.19.26 image in a companion Compose file with persistent storage on the sist2 Docker bridge. Keep mount-defined archive jobs in the existing sist2 container.

**Rationale.** One dedicated node provides the shared index and keeps its service port off the host. The 8.19 series is compatible with sist2 4.2.3 and is within Elastic's maintenance term at the time of this decision. [REQ-002](REQUIREMENTS.md#req-002) · [Elastic lifecycle policy](https://www.elastic.co/support/eol)

## DEC-002 (2026-12-10) — Password-protected admin port

Superseded by [DEC-003](#dec-003).

**Question.** How should LAN users authenticate to the previously container-local admin server?

**Decision.** Map host port 4091 to container port 8080. Require HTTP Basic authentication on every admin UI and API route with a password provided at installation. Reject browser writes from outside the admin origin.

**Rationale.** The pinned upstream server has no built-in admin login. Putting the check ahead of its router covers the UI and API without adding another service. The search interface continues to use port 4090. [REQ-003](REQUIREMENTS.md#req-003)

<a id="dec-003"></a>

## DEC-003 (2026-12-10) — Use the trusted LAN as the admin access boundary

**Question.** How should the first Elasticsearch release expose administration?

**Decision.** Publish the upstream admin server on host port 4091, mapped to container port 8080. Defer password protection under DEBT-003.

**Rationale.** The target server is reachable only from the trusted LAN. Using the upstream listener keeps this release focused on Elasticsearch, indexing, and Unraid packaging. [REQ-004](REQUIREMENTS.md#req-004)

The trusted LAN boundary also applies to the two replacement variants. [REQ-006](REQUIREMENTS.md#req-006)

<a id="dec-004"></a>

## DEC-004 (2026-12-11) — Separate SQLite and OpenSearch templates

**Question.** How should the catalog offer different search engines through Unraid application templates?

**Decision.** Deliver the single-container SQLite template first, using sist2's local SQLite backend. Keep the published Elasticsearch template available during the transition. The OpenSearch template will connect to an OpenSearch app installed separately through Unraid. Install one sist2 variant per server and start with fresh appdata when switching.

**Rationale.** SQLite can be installed and verified on its own. Sequencing the releases keeps OpenSearch compatibility work independent of the SQLite release. [REQ-005](REQUIREMENTS.md#req-005) · [REQ-006](REQUIREMENTS.md#req-006)

## DEC-005 (2026-12-11) — Independent SQLite build and release resources

**Question.** How should the catalog prevent the SQLite build from replacing or publishing another sist2 variant's image?

**Decision.** Give the SQLite app its own Dockerfile and Docker build inputs under `apps/sist2-sqlite/`, tests, workflow, GHCR image, and `sist2-sqlite-v` tag prefix.

**Rationale.** Each variant can build, test, and publish independently. Its template points to its own pinned image. [REQ-005](REQUIREMENTS.md#req-005)

## DEC-006 (2026-12-11) — Optional second archive field in the SQLite template

Superseded by [DEC-007](#dec-007).

**Question.** How should the Unraid editor make a second read-only archive easy to add?

**Decision.** Define an optional **Archive directory 2** field with a fixed `/archives/archive-2` destination and empty host path. Continue to accept additional named read-only paths from the Unraid editor.

**Rationale.** The installer only needs to pick a host directory for the second archive. DockerMan emits the bind mount once both paths are set and skips it when the host value is empty. [A2](REQUIREMENTS.md) · [REQ-008](REQUIREMENTS.md#req-008) · [DockerMan mount generation](https://github.com/unraid/webgui/blob/master/emhttp/plugins/dynamix.docker.manager/include/Helpers.php)

<a id="dec-007"></a>

## DEC-007 (2026-12-11) — Fixed empty mount and user-defined archive paths

**Question.** How should the SQLite template support multiple archive sources while using the existing image?

**Decision.** Keep `/var/empty` mounted read-only at `/archive` and use **Add another Path** for all real archive directories. Set fresh appdata by default at `/mnt/user/appdata/sist2-sqlite`.

**Rationale.** The fixed field satisfies the image's existing `/archive` requirement while allowing the installer to add named archives in the Unraid editor. The operator confirmed this setup works with the current image. [REQ-009](REQUIREMENTS.md#req-009)

<a id="dec-008"></a>

## DEC-008 (2026-12-11) — Date-based SQLite image versions

**Question.** How should SQLite image versions identify a release?

**Decision.** Use the release date in `YYYYMMDD` format as the Docker tag. Keep the variant prefix on the Git tag and validate its date against the template before building or publishing. The first date-based version is `20261211`.

**Rationale.** The version identifies the release date directly. Matching the template and Git tag keeps Unraid pointed at the image that the workflow publishes. [REQ-010](REQUIREMENTS.md#req-010)

## DEC-009 (2026-12-11) — Retire the Elasticsearch catalog entry after SQLite publication

**Question.** When can the previous Elasticsearch catalog app and images be retired?

**Decision.** Verify that the SQLite image can be pulled anonymously, then retire the legacy template and its publishing workflow. Remove the `0.2.0` and `0.3.0` GHCR image versions after their template has been removed from the public catalog source.

**Rationale.** This order makes the SQLite replacement available before removing a catalog download. The 0.3.0 Git tag retains the legacy source and documentation for reference. [REQ-005](REQUIREMENTS.md#req-005)

<a id="dec-010"></a>

## DEC-010 (2026-12-14) — Retire FITSInn

**Question.** Should the catalog keep the FITSInn gateway template?

**Decision.** Remove the template and its companion packaging under [REQ-011](REQUIREMENTS.md#req-011).

**Rationale.** The template installs only the gateway. Users still need a separately managed Docker Compose backend to run FITSInn.
