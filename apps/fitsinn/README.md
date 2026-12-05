# FITSInn for Unraid

FITSInn characterizes files and lets you explore their technical metadata. This package runs the upstream images on Unraid and stores collection metadata in ClickHouse under the Unraid appdata share.

## Install with Compose

You need an x86-64 Unraid server with Docker enabled and a working Docker Compose v2 plugin or newer. Compose Manager Plus is one way to provide Compose and manage stacks from the Unraid WebGUI. [Compose Manager Plus on Unraid Community Apps](https://ca.unraid.net/apps/compose-manager-plus-0wft8je0ra0zhy)

1. Copy [compose.yaml](compose.yaml) and the [config](config/) directory together to a folder on your Unraid server, such as `/mnt/user/appdata/fitsinn/stack`.
2. From the Unraid terminal, open that folder and run the command below. Replace `192.168.1.10` with your server's LAN address. Keep the same settings for subsequent Compose operations. If using a Compose manager, point it at that folder and configure the same variables in the stack.

   ```sh
   cd /mnt/user/appdata/fitsinn/stack
   FITSINN_BIND_IP=192.168.1.10 docker compose up -d --wait
   ```

3. Open `http://192.168.1.10:8082/` in a browser using your server's address. The API is available at the same origin under `/api/`. To check the connection, open `http://192.168.1.10:8082/api/health`.

| Setting | Default | Purpose |
| --- | --- | --- |
| `FITSINN_BIND_IP` | `127.0.0.1` | Host address for the UI and API |
| `FITSINN_PORT` | `8082` | Host HTTP port |
| `FITSINN_APPDATA` | `/mnt/user/appdata/fitsinn` | Parent directory of the persistent `clickhouse/` data |

Use the app on a trusted network. The upstream UI and API use HTTP and allow access to collections without a login.

## Install the web gateway from the Unraid template

1. Copy the Compose and configuration files to the server as above. From the stack directory, run `docker compose up -d --wait rest` to start REST, FITS characterization, and ClickHouse. Keep the Compose project name `fitsinn` so it creates the `fitsinn_default` network.
2. Use the FITSInn listing when it is available in Community Apps. For a local install, copy [templates/fitsinn.xml](../../templates/fitsinn.xml) to `/boot/config/plugins/dockerMan/templates-user/my-fitsinn.xml` on your server and select it under **Docker → Add Container**.
3. Select `fitsinn_default` as the network and confirm the Nginx config field points to the copied `config/nginx.conf` file. In **Advanced View**, change `127.0.0.1` in **Extra Parameters** to your server's LAN address for LAN access. The template uses port `8082` by default.
4. Apply the template and open `http://<server-address>:8082/`. Run `docker compose logs rest fits db-docker` in the stack directory to diagnose backend startup issues.

Choose one way to run the gateway. If a full Compose installation is already running, use `docker compose stop web` before starting the template gateway. Keep the same appdata path to retain your collections. Stop the template gateway before bringing the full Compose stack back up.

## Backups and upgrades

Create a consistent ClickHouse backup or stop the stack before copying its `clickhouse/` directory. Back up the Compose files and the deployment settings separately. Keep the same appdata path when recreating or upgrading the stack.

For Unraid template and packaging support, open an [issue in the shared catalog](https://github.com/olea/unraid-apps/issues). For FITSInn features and upstream support, see the [FITSInn project](https://github.com/datascience/fitsinn).

## Community Apps submission

Select the shared `olea/unraid-apps` repository in the [Unraid submission portal](https://ca.unraid.net/submit/new). Run **Validate** and **Scan**, then verify that the FITSInn listing shows the Compose backend prerequisite before submitting. If you added the standalone repository as a template source, use the shared repository URL for future template updates.

The icon comes from upstream FITSInn and is included under the [MIT license](LICENSE).
