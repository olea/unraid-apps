# Unraid Apps maintainer handout

`olea/unraid-apps` is Ismael Olea’s shared Unraid Community Applications catalog. The [repository profile](ca_profile.xml) supplies catalog metadata. The XML files under [templates/](templates/) describe the apps, and each directory under [apps/](apps/) holds its packaging, assets, and installation guide.

| App | Installation | Maintainer references |
| --- | --- | --- |
| sist2-sqlite | One x86-64 Docker container for Unraid 7.1.4. Mount archives read-only and use separate appdata for indexes and configuration. Search uses LAN port 4090 and admin uses LAN port 4091. | [Install](apps/sist2-sqlite/README.md) · [Template](templates/sist2-sqlite.xml) · [Release guide](apps/sist2-sqlite/RELEASE.md) · [Startup diagram](apps/sist2-sqlite/startup.puml) |
| FITSInn | Run the full Compose stack or run the backend with Compose and install the web gateway through the Unraid template. ClickHouse data defaults to `/mnt/user/appdata/fitsinn/clickhouse`. The gateway defaults to loopback on port 8082. | [Install and back up](apps/fitsinn/README.md) · [Template](templates/fitsinn.xml) · [Compose stack](apps/fitsinn/compose.yaml) |

Use the [catalog issue tracker](https://github.com/olea/unraid-apps/issues) for Unraid templates and packaging. Include the app name, Unraid version, and installation method.

## Project documentation

- [Catalog guide](README.md) covers installation and support for users.
- [Requirements](REQUIREMENTS.md) and [decisions](DECISIONS.md) record approved behavior and its rationale.
- [Technical debt](TECHNICAL_DEBT.md) tracks pending work. The [changelog](CHANGELOG.md) records completed work, including removal of the legacy Elasticsearch template and GHCR package under DEC-009.

## Verify changes

Run these checks from the repository root.

```sh
git diff --check
xmllint --noout ca_profile.xml templates/*.xml
docker compose --env-file /dev/null -f apps/fitsinn/compose.yaml config --quiet
```

- **sist2-sqlite.** Run the startup unit tests and template checks, build the amd64 image, then run the Docker smoke test. The [release guide](apps/sist2-sqlite/RELEASE.md#verify-the-package) lists the commands and manual Unraid cases. The [GitHub Actions workflow](.github/workflows/sist2-sqlite.yml) runs the automated checks.
- **FITSInn.** Test the full stack with separate appdata and a free host port. Check that the UI loads and `/api/health` returns `OK`. To test the template path, stop the Compose web service, keep the backend running, and confirm the Unraid gateway can reach it over `fitsinn_default`. Use a consistent ClickHouse backup before testing a deployment change with existing collections.

## Publish and submit

1. Keep one XML file per app under `templates/` and point `TemplateURL` at its exact raw URL on `main`. Check the app’s icon, install guide, support link, and prerequisites.
2. For a sist2-sqlite release, use a `sist2-sqlite-vYYYYMMDD` Git tag and pin the template to `ghcr.io/olea/unraid-sist2-sqlite:YYYYMMDD`. Follow the release guide and verify that the pinned image can be pulled anonymously. FITSInn uses upstream images through its Compose stack and gateway template. [sist2-sqlite release guide](apps/sist2-sqlite/RELEASE.md#publish-and-submit)
3. Select `olea/unraid-apps` in the Unraid submission portal and run **Validate** and **Scan** after a meaningful XML change. Review both listings before submitting. FITSInn’s listing should show the Compose backend prerequisite. [Submission portal](https://ca.unraid.net/submit/new)

## Recorded verification

- The sist2-sqlite release passed startup tests, template validation, an amd64 image build, and the Docker smoke test. The operator verified user-added archive paths in the Unraid WebGUI. The `20261211` image was pulled anonymously from GHCR.
- The FITSInn import passed Compose and XML validation. Both the full stack and a separate template-equivalent gateway served the UI and API in local Docker tests.
- The live Community Applications Validate and Scan checks remain open under DEBT-011. [Technical debt](TECHNICAL_DEBT.md)
