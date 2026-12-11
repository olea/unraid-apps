import contextlib
import json
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path


first_job = "documents"
second_job = "photos"


def engine(*arguments):
    return subprocess.check_output(engine_command + list(arguments), text=True).strip()


@contextlib.contextmanager
def appdata_volume():
    volume = engine("volume", "create", f"unraid-sist2-sqlite-smoke-{uuid.uuid4().hex}")
    try:
        yield volume
    finally:
        engine("volume", "rm", volume)


@contextlib.contextmanager
def container(placeholder, archive, appdata, photos=None):
    additional = [] if photos is None else ["--volume", f"{photos}:/archives/{second_job}:ro"]
    container_id = engine(
        "run", "--rm", "--detach", "--init",
        "--security-opt", "no-new-privileges",
        "--network", "bridge",
        "--publish", "127.0.0.1::4090",
        "--publish", "127.0.0.1::8080",
        "--volume", f"{placeholder}:/archive:ro",
        "--volume", f"{archive}:/archives/{first_job}:ro",
        "--mount", f"type=volume,source={appdata},target=/sist2-admin,volume-nocopy",
        *additional,
        image,
    )
    try:
        yield container_id
    except Exception:
        print(engine("logs", container_id), file=sys.stderr)
        raise
    finally:
        engine("stop", container_id)


def address(container_id, port):
    return "http://" + engine("port", container_id, f"{port}/tcp").splitlines()[0]


def wait_for_search(container_id):
    home = address(container_id, 4090)
    deadline = time.monotonic() + 90
    state = "unreachable"
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(home, timeout=3) as response:
                body = response.read()
                if response.status == 200 and b"<html" in body:
                    return home
        except urllib.error.HTTPError as error:
            state = error.read().decode()
            if "Indexing needs attention" in state:
                break
        except (urllib.error.URLError, ConnectionError, TimeoutError) as error:
            state = str(error)
        time.sleep(0.5)
    raise RuntimeError(f"Search frontend did not become ready: {state}")


def search(home, term="archivemarker", archive_id=None):
    query = {"query": term, "pageSize": 10, "sort": "score"}
    if archive_id is not None:
        query["indexIds"] = [archive_id]
    request = urllib.request.Request(
        home + "/fts/search", json.dumps(query).encode(),
        {"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=5) as response:
        return {hit["_source"]["name"] for hit in json.load(response)["hits"]["hits"]}


def indices(home):
    with urllib.request.urlopen(home + "/i", timeout=5) as response:
        return {index["name"]: index["id"] for index in json.load(response)["indices"]}


def scan_date(container_id, name=first_job):
    with admin_request(container_id, "/api/job/" + name) as response:
        state = json.load(response)
    assert state["status"] == "indexed"
    assert state["scan_options"]["ocr_lang"] == "spa+eng"
    assert state["index_options"]["search_backend"] == "default-sqlite"
    return state["last_index_date"]


def admin_request(container_id, path):
    return urllib.request.urlopen(address(container_id, 8080) + path, timeout=5)


def lose_search_index(appdata, filename):
    assert filename == "search-index-default-sqlite.sist2"
    engine(
        "run", "--rm", "--network", "none", "--entrypoint", "node",
        "--mount", f"type=volume,source={appdata},target=/sist2-admin,volume-nocopy",
        image, "-e", "require('node:fs').unlinkSync(process.argv[1])", f"/sist2-admin/{filename}",
    )


image = sys.argv[1]
engine_command = sys.argv[2:] or ["docker"]
assert engine(
    "image", "inspect", "--format", '{{ index .Config.Labels "org.opencontainers.image.licenses" }}', image,
) == "GPL-3.0-or-later"
with (
    tempfile.TemporaryDirectory(prefix="unraid-sist2-sqlite-smoke-") as directory,
    appdata_volume() as appdata,
):
    root = Path(directory)
    placeholder = root / "empty"
    archive = root / "archive"
    photos = root / "photos"
    placeholder.mkdir()
    archive.mkdir()
    photos.mkdir()
    original = archive / "sample.txt"
    original.write_text("archivo: archivemarker\n", encoding="utf-8")
    (photos / "photo-caption.txt").write_text("archivo: archivemarker extraonly\n", encoding="utf-8")
    with container(placeholder, archive, appdata) as first:
        home = wait_for_search(first)
        assert search(home) == {"sample"}
        names = indices(home)
        assert set(names) == {"archive", first_job}, names
        assert search(home, archive_id=names["archive"]) == set()
        indexed = scan_date(first)
        assert indexed
        assert "--tag-auth=" not in engine("logs", first)
        with admin_request(first, "/") as response:
            assert response.status == 200 and b"<html" in response.read().lower()
    with container(placeholder, archive, appdata, photos) as second:
        home = wait_for_search(second)
        assert search(home) == {"sample", "photo-caption"}
        names = indices(home)
        assert set(names) == {"archive", first_job, second_job}, names
        assert search(home, archive_id=names[second_job]) == {"photo-caption"}
        assert scan_date(second) == indexed
        photos_indexed = scan_date(second, second_job)
    with container(placeholder, archive, appdata) as removed:
        home = wait_for_search(removed)
        assert set(indices(home)) == {"archive", first_job}
        assert search(home) == {"sample"}
        assert search(home, "extraonly") == set()
        assert scan_date(removed) == indexed
    with container(placeholder, archive, appdata, photos) as restored:
        assert search(wait_for_search(restored)) == {"sample", "photo-caption"}
        assert scan_date(restored, second_job) == photos_indexed
        with admin_request(restored, "/api/search_backend/default-sqlite") as response:
            search_index = json.load(response)["search_index"]
    lose_search_index(appdata, search_index)
    with container(placeholder, archive, appdata, photos) as recovered:
        assert search(wait_for_search(recovered)) == {"sample", "photo-caption"}
        assert scan_date(recovered) == indexed
        assert scan_date(recovered, second_job) == photos_indexed
    assert original.read_text(encoding="utf-8") == "archivo: archivemarker\n"
    assert list(archive.iterdir()) == [original]
print("SQLite search, archive filtering, removal and restoration, admin access, and index recovery passed.")
