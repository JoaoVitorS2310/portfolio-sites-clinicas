// Converte os SVGs "master" em WebP com srcset (480/960/1440w).
// Uso: npm run assets:webp
import sharp from 'sharp';
import { mkdir, readdir } from 'node:fs/promises';
import path from 'node:path';

const root = path.resolve('public/images');
const groups = [
  ['hero/happy-person', 300],
  ['hero/clinic-interior', 1200],
  ['avatars/avatar-1', 100],
  ['avatars/avatar-2', 100],
  ['avatars/avatar-3', 100],
  ['team/team-1', 400],
  ['team/team-2', 400],
  ['team/team-3', 400],
  ['before-after/before', 1200],
  ['before-after/after', 1200],
];
const widths = [480, 960, 1440];

for (const [name, native] of groups) {
  const svg = path.join(root, `${name}.svg`);
  const outDir = path.dirname(path.join(root, name));
  await mkdir(outDir, { recursive: true });
  const base = path.basename(name);
  for (const w of widths) {
    // não amplia além do dobro do arquivo master para não gerar peso inútil
    if (w > native * 2 && w !== 960) continue;
    const buf = await sharp(svg, { density: 384 }).resize({ width: w }).webp({ quality: 82, effort: 4 }).toBuffer();
    await new Promise((res, rej) => {
      import('node:fs').then(fs =>
        fs.writeFile(path.join(outDir, `${base}-${w}.webp`), buf, e => (e ? rej(e) : res()))
      );
    });
  }
}

console.log('WebP gerados.');
