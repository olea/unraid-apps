const { spawn } = require("node:child_process");
const { randomBytes } = require("node:crypto");
const { readFileSync } = require("node:fs");
const { stat, unlink, writeFile } = require("node:fs/promises");
const { createServer } = require("node:http");
const { basename, join } = require("node:path");
const { setTimeout: delay } = require("node:timers/promises");

const archive = "/archive";
const additionalArchives = "/archives/";
const data = "/sist2-admin";
const backend = "default-elasticsearch";
const elasticsearchUrl = "http://elasticsearch:9200";
const searchIndex = "sist2";
const frontendPath = "/api/frontend/default";
const searchBind = "0.0.0.0:4090";
const adminUrl = "http://127.0.0.1:8080";
const pollInterval = 5000;

function validateMounts(mountInfo) {
  const mounts = mountInfo.trim().split("\n").map(line => line.split(" "));
  const original = mounts.find(fields => fields[4] === archive);
  const appData = mounts.find(fields => fields[4] === data);
  if (!original) {
    throw new Error("Map a host directory to /archive in read-only mode.");
  }
  if (!appData?.[5]?.split(",").includes("rw")) {
    throw new Error("Map a separate writable host directory to /sist2-admin.");
  }

  const extraMounts = mounts.filter(fields => {
    const target = fields[4];
    return target?.startsWith(additionalArchives) &&
      !target.slice(additionalArchives.length).includes("/");
  }).sort((left, right) => left[4].localeCompare(right[4]));

  return [original, ...extraMounts].map(fields => {
    const target = fields[4];
    const name = target === archive ? "archive" : target.slice(additionalArchives.length);
    if (target !== archive && (name === "archive" || !/^[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}$/.test(name))) {
      throw new Error("Additional archive targets must be /archives/<unique-name> using letters, numbers, hyphens, or underscores.");
    }

    const writableChild = mounts.some(mount =>
      mount[4]?.startsWith(target + "/") && mount[5]?.split(",").includes("rw")
    );
    if (!fields[5]?.split(",").includes("ro") || writableChild) {
      throw new Error("Archive mount must be read-only: " + name);
    }
    const root = fields[3].replace(/\/$/, "");
    if (fields[2] === appData[2] &&
        (fields[3] === appData[3] || appData[3].startsWith(root + "/"))) {
      throw new Error("Appdata must be outside every archive directory.");
    }
    return { name, path: target };
  });
}

function jobPath(name) {
  return "/api/job/" + encodeURIComponent(name);
}

function indexFile(name) {
  if (!name || name !== basename(name) || !name.endsWith(".sist2")) {
    throw new Error("Invalid sist2 index filename.");
  }
  return join(data, name);
}

function readSettings(language = "spa+eng", threads = "4") {
  if (language !== "off" && !/^[a-z0-9_]{1,24}(\+[a-z0-9_]{1,24}){0,7}$/.test(language)) {
    throw new Error("OCR language must be off or one or more Tesseract language codes.");
  }
  if (!/^([1-9]|[1-5][0-9]|6[0-4])$/.test(threads)) {
    throw new Error("Scan threads must be an integer from 1 to 64.");
  }
  return { language: language === "off" ? null : language, threads: Number(threads) };
}

async function admin(path, method = "GET", data, allowMissing = false) {
  const response = await fetch(adminUrl + path, {
    method,
    headers: data === undefined ? undefined : { "Content-Type": "application/json" },
    body: data === undefined ? undefined : JSON.stringify(data),
    redirect: "error",
    signal: AbortSignal.timeout(10000)
  });
  if (allowMissing && response.status === 404) return null;
  if (!response.ok) throw new Error(method + " " + path + " returned HTTP " + response.status);
  return method === "GET" ? response.json() : null;
}

async function configureJob(api, settings, archive) {
  const path = jobPath(archive.name);
  let job = await api(path, "GET", undefined, true);
  if (!job) {
    await api(path, "POST");
    job = await api(path);
  }

  const scanOptions = {
    path: archive.path, threads: settings.threads, ocr_lang: settings.language,
    ocr_images: settings.language !== null, ocr_ebooks: settings.language !== null
  };
  if (Object.entries(scanOptions).some(([key, value]) => job.scan_options[key] !== value) ||
      job.index_options.search_backend !== backend || !job.index_options.incremental_index) {
    await api(path, "PUT", {
      scan_options: scanOptions,
      index_options: { search_backend: backend, incremental_index: true }
    });
  }
  return job;
}

async function elasticsearch(path, method = "GET", allowMissing = false) {
  const response = await fetch(elasticsearchUrl + path, {
    method, redirect: "error", signal: AbortSignal.timeout(10000)
  });
  if (!response.ok && !(allowMissing && response.status === 404)) {
    throw new Error("Elasticsearch returned HTTP " + response.status);
  }
  return response;
}

function pushScanFile(file, reset) {
  const args = ["index", indexFile(file), "--es-url=" + elasticsearchUrl, "--es-index=" + searchIndex];
  if (reset) args.push("--force-reset");
  return new Promise((resolve, reject) => {
    const child = spawn("/root/sist2", args, { stdio: ["ignore", "ignore", "inherit"] });
    child.once("error", reject);
    child.once("close", code => {
      if (code === 0) resolve();
      else reject(new Error("Could not rebuild the Elasticsearch catalog."));
    });
  });
}

async function reconcileSearchIndex(files, membershipChanged) {
  const marker = join(data, "elasticsearch-rebuild-pending");
  const interrupted = await stat(marker).then(() => true, error => {
    if (error.code === "ENOENT") return false;
    throw error;
  });
  const indexPath = "/" + searchIndex;
  if (!membershipChanged && !interrupted &&
      (!files.length || (await elasticsearch(indexPath, "HEAD", true)).ok)) return;

  await writeFile(marker, "");
  if (!files.length) await elasticsearch(indexPath, "DELETE", true);
  for (const [position, file] of files.entries()) await pushScanFile(file, position === 0);
  await unlink(marker);
}

async function configure(api, settings, archives, reconcile = reconcileSearchIndex) {
  const info = await api("/api");
  if (settings.language?.split("+").some(code => !info.tesseract_langs.includes(code))) {
    throw new Error("The requested OCR language is unavailable in this image.");
  }
  const search = await api("/api/search_backend/" + backend);
  if (search.backend_type !== "elasticsearch" || search.es_url !== elasticsearchUrl ||
      search.es_index !== searchIndex || search.es_mappings || search.es_settings) {
    throw new Error("Restore the default Elasticsearch backend settings for the companion container.");
  }

  const jobs = [];
  for (const archive of archives) jobs.push(await configureJob(api, settings, archive));

  const frontend = await api(frontendPath);
  const names = archives.map(archive => archive.name);
  const removed = frontend.jobs.some(name => !names.includes(name));
  const restored = jobs.some((job, index) => job.index_path && !frontend.jobs.includes(names[index]));
  await reconcile(jobs.map(job => job.index_path).filter(Boolean), removed || restored);
  if (frontend.auto_start || frontend.jobs.length !== names.length ||
      frontend.jobs.some((name, index) => name !== names[index]) ||
      frontend.web_options.search_backend !== backend || frontend.web_options.bind !== searchBind ||
      !frontend.web_options.tag_auth) {
    await api(frontendPath, "PUT", {
      jobs: names,
      auto_start: false,
      web_options: {
        ...frontend.web_options,
        search_backend: backend,
        bind: searchBind,
        tagline: "sist2 Archive Search",
        tag_auth: frontend.web_options.tag_auth || "tag-admin:" + randomBytes(32).toString("hex")
      }
    });
  }
}

async function indexState(api, archives) {
  const names = archives.map(archive => archive.name);
  const tasks = await api("/api/task");
  const running = tasks.find(task => names.includes(task.job_name));
  if (running) return { phase: "indexing", progress: running.progress };

  const history = await api("/api/task/history");
  for (const name of names) {
    const path = jobPath(name);
    const job = await api(path);
    const last = history.find(task => task.job_name === name);
    const interrupted = last?.return_code === -2;
    const missingIndexTask = last?.return_code === 0 && last.name === "Scan [" + name + "]";
    if (job.status === "indexed" && !job.do_full_scan && !interrupted && !missingIndexTask) continue;

    const newSettings = job.do_full_scan && last?.name === "Index [" + name + "]" &&
      (last.return_code === 0 || last.return_code === 1);
    if (!last || interrupted || missingIndexTask || newSettings) {
      await api(path + "/run?full=true", "POST");
      return { phase: "indexing" };
    }
    return { phase: "failed" };
  }
  return { phase: "ready" };
}

function statusServer(getState) {
  return createServer({ headersTimeout: 10000, requestTimeout: 10000 }, (request, response) => {
    if (request.method !== "GET" && request.method !== "HEAD") {
      response.writeHead(405, { Allow: "GET, HEAD" }).end();
      return;
    }

    const { phase, progress } = getState();
    const title = phase === "failed" ? "Indexing needs attention" :
      phase === "indexing" ? "Indexing archive" : "Starting archive search";
    const count = progress?.count;
    const done = progress?.done;
    const detail = phase === "failed" ? "Open the container logs in Unraid for details." :
      phase === "indexing" && Number.isSafeInteger(done) && Number.isSafeInteger(count) &&
      done >= 0 && count > 0 && done <= count ? done + " of " + count + " entries processed." :
      "Search will open after the Elasticsearch index is ready.";

    const headers = {
      "Content-Type": "text/html; charset=utf-8",
      "Cache-Control": "no-store",
      "Content-Security-Policy": "default-src 'none'; frame-ancestors 'none'",
      "X-Content-Type-Options": "nosniff"
    };
    if (phase !== "failed") {
      headers.Refresh = "15";
      headers["Retry-After"] = "15";
    }
    response.writeHead(503, headers).end(request.method === "HEAD" ? undefined :
      '<!doctype html><html lang="en"><meta charset="utf-8"><title>' +
      title + '</title><meta name="viewport" content="width=device-width, initial-scale=1">' +
      "<main><h1>" + title + "</h1><p>" + detail + "</p></main></html>");
  });
}

async function waitForService(check, signal) {
  for (let attempt = 0; attempt < 30; attempt++) {
    signal.throwIfAborted();
    try {
      await check();
      return;
    } catch (error) {
      if (attempt === 29) throw error;
      await delay(1000, undefined, { signal });
    }
  }
}

async function main() {
  let state = { phase: "starting" };
  const server = statusServer(() => state);
  const signal = new AbortController();
  let child;
  function shutdown() {
    signal.abort();
    child?.kill("SIGTERM");
    server.close();
  }
  process.once("SIGTERM", shutdown);
  process.once("SIGINT", shutdown);

  await new Promise((resolve, reject) => {
    server.once("error", reject);
    server.listen(4090, "0.0.0.0", resolve);
  });
  try {
    const archives = validateMounts(readFileSync("/proc/self/mountinfo", "utf8"));
    for (const archive of archives) {
      if (!(await stat(archive.path)).isDirectory()) {
        throw new Error("Archive mount must be a directory: " + archive.name);
      }
    }
    const settings = readSettings(process.env.SIST2_OCR_LANGUAGE, process.env.SIST2_SCAN_THREADS);
    child = spawn(process.execPath, ["/root/sist2-admin/server/main.js"], {
      stdio: "inherit",
      env: { ...process.env, ADMIN_PORT: "8080", DATA_FOLDER: data }
    });
    child.once("error", error => {
      console.error("Could not start sist2-admin:", error.message);
    });
    child.once("close", code => {
      if (!signal.signal.aborted) {
        console.error("sist2-admin exited with code", code);
        process.exitCode = 1;
      }
      signal.abort();
      server.close();
    });

    await waitForService(() => admin("/api"), signal.signal);
    await waitForService(async () => {
      const response = await elasticsearch("/_cluster/health?wait_for_status=yellow&timeout=5s");
      const health = await response.json();
      if (health.timed_out || !["yellow", "green"].includes(health.status)) {
        throw new Error("The Elasticsearch companion is not ready.");
      }
    }, signal.signal);
    await configure(admin, settings, archives);
    for (;;) {
      signal.signal.throwIfAborted();
      state = await indexState(admin, archives);
      if (state.phase === "ready" || state.phase === "failed") break;
      await delay(pollInterval, undefined, { signal: signal.signal });
    }
    if (state.phase === "failed") {
      console.error("Indexing failed. Inspect sist2 task history and logs before retrying.");
      return;
    }

    await new Promise(resolve => {
      server.close(resolve);
      server.closeAllConnections();
    });
    if (!(await admin(frontendPath)).running) await admin(frontendPath + "/start", "POST");
    console.log("Archive search is ready.");
  } catch (error) {
    if (signal.signal.aborted) return;
    state = { phase: "failed" };
    console.error("Archive search startup:", error.message);
    if (!server.listening) {
      server.on("error", listenError => console.error("Status page:", listenError.message));
      server.listen(4090, "0.0.0.0");
    }
  }
}

module.exports = { admin, configure, indexState, readSettings, statusServer, validateMounts };
if (require.main === module) {
  main().catch(error => {
    console.error("Could not open the status page:", error.message);
    process.exitCode = 1;
  });
}
