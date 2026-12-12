const fs = require('node:fs');
const validator = require('gltf-validator');
(async () => {
  const results = {};
  for (const path of process.argv.slice(2)) {
    const { validatorVersion, issues } = await validator.validateBytes(new Uint8Array(fs.readFileSync(path)));
    results[path] = { validatorVersion, ...issues };
    const {numErrors, numWarnings, numInfos, numHints} = issues;
    console.error(path, {numErrors, numWarnings, numInfos, numHints});
    if (numErrors) process.exitCode = 1;
  }
  console.log(JSON.stringify(results, null, 2));
})().catch(e => {console.error(e); process.exitCode = 1});
