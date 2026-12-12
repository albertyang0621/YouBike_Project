// Optional R runner for a machine without desktop R.
// From project root: npm install && node analysis/run_r_webr.mjs
// It executes the same R source in WebR and returns the saved results.
import { WebR } from 'webr';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const webR = new WebR();
await webR.init();
for (const dir of ['/project','/project/data','/project/data/processed','/project/analysis','/project/results']) {
  await webR.FS.mkdir(dir);
}
for (const name of ['daily_city.csv','station_summary.csv']) {
  await webR.FS.writeFile('/project/data/processed/'+name, new Uint8Array(fs.readFileSync(path.join(root,'data/processed',name))));
}
await webR.FS.writeFile('/project/analysis/02_statistics.R', new Uint8Array(fs.readFileSync(path.join(root,'analysis/02_statistics.R'))));
try {
  await webR.evalRVoid("setwd('/project'); source('analysis/02_statistics.R', encoding='UTF-8')");
  fs.mkdirSync(path.join(root,'results'), { recursive:true });
  for (const name of ['group_summary.csv','welch_test.csv','block_bootstrap.csv','hac_model.csv','model_diagnostics.csv','station_test.csv','baseline_comparison.csv','sessionInfo.txt','R_run.log']) {
    fs.writeFileSync(path.join(root,'results',name), await webR.FS.readFile('/project/results/'+name));
  }
  fs.writeFileSync(path.join(root,'renv.lock'), await webR.FS.readFile('/project/renv.lock'));
  console.log('Executed actual R source and saved nine result files.');
  console.log(await webR.evalRString('R.version.string'));
} finally { await webR.close(); }
