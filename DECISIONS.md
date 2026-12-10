# Decisions

## DEC-001 (2026-12-10) — Stock Elasticsearch companion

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
