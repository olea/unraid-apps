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


def engine(*arguments):
    return subprocess.check_output(engine_command + list(arguments), text=True).strip()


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
        "--publish", "127.0.0.1::4090",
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


def wait_for_search(container_id):
    address = engine("port", container_id, "4090/tcp").splitlines()[0]
    home = "http://" + address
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


def scan_date(container_id, name="archive"):
    job_url = "http://127.0.0.1:8080/api/job/" + name
    state = json.loads(engine("exec", container_id, "curl", "-fsS", job_url))
    assert state["status"] == "indexed"
    assert state["scan_options"]["ocr_lang"] == "spa+eng"
    return state["last_index_date"]


image = sys.argv[1]
engine_command = sys.argv[2:] or ["docker"]
with tempfile.TemporaryDirectory(prefix="unraid-sist2-smoke-") as directory, appdata_volume() as appdata:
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
        published = engine("port", first)
        assert "8080" not in published
        sockets = engine("exec", first, "cat", "/proc/net/tcp")
        listeners = [line.split()[1] for line in sockets.splitlines()[1:] if line.split()[3] == "0A"]
        assert [address for address in listeners if address.endswith(":1F90")] == ["0100007F:1F90"]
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
print("First scan, shared search, archive filtering, archive removal and restoration, admin isolation, and index reuse passed.")
