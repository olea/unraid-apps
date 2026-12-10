import contextlib
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path


def engine(*arguments):
    return subprocess.check_output(engine_command + list(arguments), text=True).strip()


@contextlib.contextmanager
def search_backend():
    project = f"unraid-sist2-smoke-{uuid.uuid4().hex}"
    compose_file = Path(__file__).resolve().parents[1] / "elasticsearch.compose.yaml"
    compose = ("compose", "--env-file", os.devnull, "-p", project, "-f", str(compose_file))
    try:
        engine(*compose, "up", "--wait", "--wait-timeout", "150")
        backend_id = engine(*compose, "ps", "-q", "elasticsearch")
        assert not engine("port", backend_id)
        # The disposable index contains two tiny files. Retain disk protection
        # with absolute thresholds so a mostly full host can still run the test.
        watermarks = {
            "cluster.routing.allocation.disk.watermark.low": "2gb",
            "cluster.routing.allocation.disk.watermark.high": "1gb",
            "cluster.routing.allocation.disk.watermark.flood_stage": "512mb",
        }
        result = engine(
            "exec", backend_id, "curl", "-fsS", "-X", "PUT", "-H", "Content-Type: application/json",
            "-d", json.dumps({"transient": watermarks}), "http://127.0.0.1:9200/_cluster/settings",
        )
        assert json.loads(result)["acknowledged"]
        yield project + "_default"
    finally:
        engine(*compose, "down", "--volumes")


@contextlib.contextmanager
def appdata_volume():
    volume = engine("volume", "create", f"unraid-sist2-smoke-{uuid.uuid4().hex}")
    try:
        yield volume
    finally:
        engine("volume", "rm", volume)


@contextlib.contextmanager
def container(archive, appdata, photos=None):
    additional = [] if photos is None else ["--volume", f"{photos}:/archives/photos:ro"]
    container_id = engine(
        "run", "--rm", "--detach", "--init",
        "--security-opt", "no-new-privileges",
        "--network", network,
        "--publish", "127.0.0.1::4090",
        "--publish", "127.0.0.1::8080",
        "--volume", f"{archive}:/archive:ro",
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
    clause = {"must": {"simple_query_string": {"query": term, "fields": ["name", "content"]}}}
    if archive_id is not None:
        clause["filter"] = {"term": {"index": archive_id}}
    query = {"query": {"bool": clause}, "size": 10}
    request = urllib.request.Request(
        home + "/es", json.dumps(query).encode(),
        {"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=5) as response:
        return {hit["_source"]["name"] for hit in json.load(response)["hits"]["hits"]}


def indices(home):
    with urllib.request.urlopen(home + "/i", timeout=5) as response:
        return {index["name"]: index["id"] for index in json.load(response)["indices"]}


def scan_date(container_id, name="archive"):
    with admin_request(container_id, "/api/job/" + name) as response:
        state = json.load(response)
    assert state["status"] == "indexed"
    assert state["scan_options"]["ocr_lang"] == "spa+eng"
    assert state["index_options"]["search_backend"] == "default-elasticsearch"
    return state["last_index_date"]


def admin_request(container_id, path):
    return urllib.request.urlopen(address(container_id, 8080) + path, timeout=5)


image = sys.argv[1]
engine_command = sys.argv[2:] or ["docker"]
with (
    tempfile.TemporaryDirectory(prefix="unraid-sist2-smoke-") as directory,
    search_backend() as network,
    appdata_volume() as appdata,
):
    root = Path(directory)
    archive = root / "archive"
    photos = root / "photos"
    archive.mkdir()
    photos.mkdir()
    original = archive / "sample.txt"
    original.write_text("archivo: archivemarker\n", encoding="utf-8")
    (photos / "photo-caption.txt").write_text("archivo: archivemarker extraonly\n", encoding="utf-8")
    with container(archive, appdata) as first:
        assert search(wait_for_search(first)) == {"sample"}
        indexed = scan_date(first)
        assert indexed
        assert "--tag-auth=" not in engine("logs", first)
        with admin_request(first, "/") as response:
            assert response.status == 200 and b"<html" in response.read().lower()
    with container(archive, appdata, photos) as second:
        home = wait_for_search(second)
        assert search(home) == {"sample", "photo-caption"}
        names = indices(home)
        assert set(names) == {"archive", "photos"}, names
        assert search(home, archive_id=names["photos"]) == {"photo-caption"}
        assert scan_date(second) == indexed
        photos_indexed = scan_date(second, "photos")
    with container(archive, appdata) as removed:
        home = wait_for_search(removed)
        assert set(indices(home)) == {"archive"}
        assert search(home) == {"sample"}
        assert search(home, "extraonly") == set()
        assert scan_date(removed) == indexed
    with container(archive, appdata, photos) as restored:
        assert search(wait_for_search(restored)) == {"sample", "photo-caption"}
        assert scan_date(restored, "photos") == photos_indexed
    assert original.read_text(encoding="utf-8") == "archivo: archivemarker\n"
    assert list(archive.iterdir()) == [original]
print("Elasticsearch search, archive filtering, removal and restoration, admin access, and index reuse passed.")
