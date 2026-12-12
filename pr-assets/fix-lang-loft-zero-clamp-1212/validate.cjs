const fs = require("node:fs");
const validator = require("gltf-validator");
async function main() {
  const filename = process.argv[2];
  const bytes = new Uint8Array(fs.readFileSync(filename));
  const report = await validator.validateBytes(bytes, { uri: filename, maxIssues: 200 });
  console.log(JSON.stringify(report, null, 2));
  if (report.issues.numErrors) process.exitCode = 1;
}
main().catch(error => { console.error(error); process.exitCode = 1; });
