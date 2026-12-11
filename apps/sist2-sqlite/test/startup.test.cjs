const assert = require("node:assert/strict");
const { once } = require("node:events");
const { test } = require("node:test");
const { configure, indexState, readSettings, statusServer, validateMounts } = require("../docker/startup.cjs");

const jobPath = "/api/job/archive";
const frontendPath = "/api/frontend/default";
const archiveMount = "22 12 0:25 /originals /archive ro,relatime - fuse.shfs shfs rw";
const secondMount = "25 12 0:25 /photos /archives/photos ro,relatime - fuse.shfs shfs rw";
const dataMount = "23 12 0:25 /appdata/sist2 /sist2-admin rw,relatime - fuse.shfs shfs rw";
const primary = { name: "archive", path: "/archive" };
const photos = { name: "photos", path: "/archives/photos" };
const archives = [primary];
const backendPath = "/api/search_backend/default-sqlite";
const backend = { backend_type: "sqlite", search_index: "search-index-default-sqlite.sist2" };

test("enforces read-only originals and separate persistent storage", () => {
  validateMounts(archiveMount + "\n" + dataMount);
  assert.throws(() => validateMounts(dataMount), /read-only/);
  assert.throws(() => validateMounts(archiveMount.replace(" ro,", " rw,") + "\n" + dataMount), /read-only/);
  assert.throws(() => validateMounts(archiveMount + "\n" + dataMount.replace("/appdata/sist2", "/originals/appdata")), /outside/);
  const submount = "24 22 0:26 / /archive/submount rw,relatime - ext4 disk rw";
  assert.throws(() => validateMounts([archiveMount, dataMount, submount].join("\n")), /read-only/);
});

test("discovers named read-only archive paths and checks each mount", () => {
  const mountInfo = [archiveMount, dataMount, secondMount].join("\n");
  assert.deepEqual(validateMounts(mountInfo), [primary, photos]);
  assert.throws(() => validateMounts(mountInfo.replace("/archives/photos ro,", "/archives/photos rw,")), /read-only/);
  assert.throws(() => validateMounts(mountInfo.replace("/archives/photos", "/archives/archive")), /unique-name/);
  assert.throws(() => validateMounts(mountInfo.replace("/appdata/sist2", "/photos/appdata")), /outside/);
});

test("validates settings before passing them to sist2", () => {
  assert.deepEqual(readSettings(), { language: "spa+eng", threads: 4 });
  assert.deepEqual(readSettings("off", "64"), { language: null, threads: 64 });
  assert.deepEqual(readSettings("spa+eng", "1"), { language: "spa+eng", threads: 1 });
  assert.throws(() => readSettings("spa;anything"), /language/);
  assert.throws(() => readSettings("eng", "65"), /threads/);
});

test("configures both archives with shared Spanish then English OCR and protected tagging", async () => {
  const writes = [];
  const created = new Set();
  await configure(async (path, method = "GET", data) => {
    if (method !== "GET") {
      writes.push({ path, method, data });
      if (method === "POST") created.add(path);
      return;
    }
    if (path === "/api") return { tesseract_langs: ["spa", "eng"] };
    if (path === backendPath) return backend;
    if (path.startsWith("/api/job/")) return created.has(path) ? { scan_options: {}, index_options: {} } : null;
    assert.equal(path, frontendPath);
    return { jobs: [], auto_start: false, web_options: { tag_auth: null } };
  }, readSettings(), [primary, photos], async (files, searchIndex, changed) => {
    assert.deepEqual(files, []);
    assert.equal(searchIndex, backend.search_index);
    assert.equal(changed, false);
  });
  assert.equal(writes[0].method, "POST");
  assert.deepEqual(writes[1].data.scan_options, {
    path: "/archive", threads: 4, ocr_lang: "spa+eng", ocr_images: true, ocr_ebooks: true
  });
  assert.equal(writes[1].data.index_options.search_backend, "default-sqlite");
  assert.equal(writes[3].data.scan_options.path, photos.path);
  assert.equal(writes[3].data.scan_options.ocr_lang, "spa+eng");
  assert.equal(writes[4].data.auto_start, false);
  assert.deepEqual(writes[4].data.jobs, ["archive", "photos"]);
  assert.match(writes[4].data.web_options.tag_auth, /^tag-admin:[a-f0-9]{64}$/);
});

test("rebuilds the shared catalog before publishing a changed archive list", async () => {
  const calls = [];
  const existing = name => ({
    scan_options: {
      path: name === "archive" ? primary.path : photos.path, threads: 4, ocr_lang: "spa+eng",
      ocr_images: true, ocr_ebooks: true
    },
    index_options: { search_backend: "default-sqlite", incremental_index: true },
    index_path: name + ".sist2"
  });
  for (const [before, after] of [
    [["archive", "photos"], [primary]],
    [["archive"], [primary, photos]]
  ]) {
    calls.length = 0;
    const api = async (path, method = "GET", body) => {
      if (path === "/api") return { tesseract_langs: ["spa", "eng"] };
      if (path.startsWith("/api/job/")) return existing(path.split("/").pop());
      if (path === backendPath) return backend;
      assert.equal(path, frontendPath);
      if (method === "PUT") calls.push(body.jobs);
      return { jobs: before, auto_start: false, web_options: { tag_auth: "configured" } };
    };
    await configure(api, readSettings(), after, async (files, searchIndex, changed) => {
      assert.equal(searchIndex, backend.search_index);
      assert.equal(changed, true);
      calls.push(files);
    });
    assert.deepEqual(calls, [
      after.map(item => item.name + ".sist2"),
      after.map(item => item.name)
    ]);
  }
});

function fakeIndex({ status = "started", force = false, tasks = [], history = [] } = {}) {
  const posts = [];
  const responses = {
    [jobPath]: { status, do_full_scan: force },
    "/api/task": tasks,
    "/api/task/history": history.map(task => ({ ...task, job_name: "archive" }))
  };
  async function api(path, method = "GET") {
    if (method === "POST") posts.push(path);
    else {
      assert.ok(path in responses);
      return responses[path];
    }
  }
  return { api, posts };
}

for (const [label, history] of [
  ["the first launch", []],
  ["a restart interruption", [{ name: "Scan [archive]", return_code: -2 }]],
  ["a restart between scan and index", [{ name: "Scan [archive]", return_code: 0 }]]
]) {
  test("queues a full scan after " + label, async () => {
    const { api, posts } = fakeIndex({ history });
    assert.deepEqual(await indexState(api, archives), { phase: "indexing" });
    assert.deepEqual(posts, [jobPath + "/run?full=true"]);
  });
}

test("avoids a duplicate scan and preserves reported progress", async () => {
  const progress = { done: 2, count: 10 };
  const { api, posts } = fakeIndex({ tasks: [{ job_name: "archive", progress }] });
  assert.deepEqual(await indexState(api, archives), { phase: "indexing", progress });
  assert.deepEqual(posts, []);
});

test("rebuilds after a changed OCR setting and reuses an unchanged index", async () => {
  const initial = fakeIndex({ status: "indexed" });
  assert.deepEqual(await indexState(initial.api, archives), { phase: "ready" });
  assert.deepEqual(initial.posts, []);

  const changed = fakeIndex({ status: "indexed", force: true, history: [{ name: "Index [archive]", return_code: 0 }] });
  assert.deepEqual(await indexState(changed.api, archives), { phase: "indexing" });
  assert.deepEqual(changed.posts, [jobPath + "/run?full=true"]);
});

test("does not automatically repeat failed indexing", async () => {
  const { api, posts } = fakeIndex({ history: [{ name: "Index [archive]", return_code: 3 }] });
  assert.deepEqual(await indexState(api, archives), { phase: "failed" });
  assert.deepEqual(posts, []);
});

test("status page rejects writes and displays only bounded numeric progress", async t => {
  let state = { phase: "indexing", progress: { done: 2, count: 10 } };
  const server = statusServer(() => state).listen(0, "127.0.0.1");
  await once(server, "listening");
  t.after(() => new Promise(resolve => server.close(resolve)));
  const url = "http://127.0.0.1:" + server.address().port;
  const pending = await fetch(url);
  assert.equal(pending.status, 503);
  assert.equal(pending.headers.get("cache-control"), "no-store");
  assert.match(await pending.text(), /2 of 10 entries processed/);
  assert.equal((await fetch(url, { method: "POST" })).status, 405);

  state.progress.done = "<script>private archive</script>";
  assert.doesNotMatch(await (await fetch(url)).text(), /<script>|private archive/);
});
