import { build } from 'esbuild';
import { createRequire } from 'node:module';
import { dirname, resolve } from 'node:path';

const require = createRequire(import.meta.url);
const src = resolve(dirname(require.resolve('typeit')), '../src');

await build({
  entryPoints: [resolve(src, 'TypeIt.ts')],
  outfile: 'assets/lib/typeit/index.umd.js',
  bundle: true,
  minify: true,
  format: 'iife',
  globalName: 'TypeIt',
  footer: { js: 'TypeIt = TypeIt.default;' },
  banner: {
    js: '// TypeIt by Alex MacArthur (GPL-3.0) — https://github.com/alexmacarthur/typeit — modified for explicit strings only'
  },
  plugins: [
    {
      name: 'explicit-strings-only',
      setup(build) {
        // The theme always supplies strings to empty elements. Never turn
        // existing DOM markup into another string of HTML for the animation.
        build.onLoad({ filter: /[/\\]helpers[/\\]splitOnBreak\.ts$/ }, () => ({
          contents: 'export default function splitOnBreak() { return []; }'
        }));
      }
    }
  ]
});
