const { readFileSync, writeFileSync } = require("node:fs");
const { join } = require("node:path");

function replaceExactlyOnce(file, before, after) {
  const contents = readFileSync(file, "utf8");
  if (contents.split(before).length !== 2) {
    throw new Error("Unexpected upstream source in " + file);
  }
  writeFileSync(file, contents.replace(before, after));
}

const serverDirectory = process.argv[2];
replaceExactlyOnce(
  join(serverDirectory, "sist2.js"),
  'logger.info(`Starting frontend ${SIST2_BINARY} ${args.join(" ")}`);',
  'logger.info(`Starting frontend ${SIST2_BINARY}`);'
);
