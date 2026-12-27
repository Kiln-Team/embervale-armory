// node lods.mjs <work folder>: jobs.json there names meshes (m<i>.pos/.att/.idx); writes m<i>_<level>.idx, each level simplified from the full mesh within half a pixel
import fs from "fs"; import { createRequire } from "module"; import { pathToFileURL } from "url";
const { MeshoptSimplifier: S } = await import(pathToFileURL(process.env.MESHOPT || (process.env.GEAR_WORK || "../work") + "/lod/node_modules/meshoptimizer/index.js").href); await S.ready;
const D = process.argv[2], jobs = JSON.parse(fs.readFileSync(D + "/jobs.json")), rd = (f, T) => { const b = fs.readFileSync(f); return new T(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)); };
const out = [];
for (const j of jobs) {
  const p = rd(`${D}/${j.id}.pos`, Float32Array), a = rd(`${D}/${j.id}.att`, Float32Array), i = rd(`${D}/${j.id}.idx`, Uint32Array), scale = S.getScale(p, 3), got = [];
  for (let k = 0; k < j.pixels.length; k++) {
    const e = (j.pixels[k] > .02 ? .3 : .5) * j.pixels[k] / scale;   // the far levels stricter: they came out darker
    const [x, err] = S.simplifyWithAttributes(i, p, 3, a, 5, [.15, .15, .15, .3, .3], null, 12, e, ["Prune", "Permissive"]);
    fs.writeFileSync(`${D}/${j.id}_${k}.idx`, Buffer.from(x.buffer, x.byteOffset, x.byteLength)); got.push([x.length / 3, err * scale]);
  }
  out.push({ id: j.id, got });
}
fs.writeFileSync(D + "/done.json", JSON.stringify(out));
