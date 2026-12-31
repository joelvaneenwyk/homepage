// Keep Hugo's standalone builds usable while auditing the browser files via Yarn.
import { existsSync, globSync, readFileSync, readdirSync, mkdirSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { dirname, join, resolve } from 'node:path';
import postcss from 'postcss';

const require = createRequire(import.meta.url);
const root = resolve(import.meta.dirname, '..');
const update = process.argv.includes('--write');
const versions = require('../package.json').devDependencies;
const inventory = join(root, 'assets/lib/VERSION');
let manifest = readFileSync(inventory, 'utf8');
const assets = 'assets/lib/';

// Include disabled services, which a normal Hugo build won't exercise.
const social = readFileSync(join(root, 'assets/data/social.yml'), 'utf8');
const share = readFileSync(join(root, 'layouts/partials/plugin/share.html'), 'utf8');
const icons = new Set(readdirSync(join(root, assets, 'simple-icons/icons')));
for (const [, slug] of [
  ...social.matchAll(/^\s*Simpleicons:\s*["']?([\w-]+)/gm),
  ...share.matchAll(/dict\s+"Simpleicons"\s+"([^"]+)"/g)
]) {
  if (!icons.has(slug + '.svg')) {
    throw new Error('Missing Simple Icon: ' + slug + '.svg. See assets/lib/simple-icons/README.md.');
  }
}

// Collect literal classes from the source, including controls created after page load.
// Do not depend on an existing Hugo build or discard icons for disabled social links.
const site = resolve(root, '../..');
const classes = new Set();
const sources = [
  'hugo.toml',
  'config/**/*.toml',
  'content/**/*.{md,html}',
  'layouts/**/*.html',
  'assets/**/*.{js,css,scss}',
  'themes/base/layouts/**/*.html',
  'themes/base/src/js/**/*.js',
  'themes/base/assets/data/social.yml'
];
for (const file of globSync(sources, { cwd: site })) {
  const source = readFileSync(join(site, file), 'utf8');
  for (const name of source.match(/\b(?:fa-|animate__)[\w-]+/g) || []) classes.add(name);
}

function subsetIcons(data) {
  const css = postcss.parse(data);
  // Glyphs can have aliases. Keep the entire rule when any alias is used.
  css.walkDecls('--fa', ({ parent }) => {
    if (!parent.selectors.some(selector => classes.has(selector.slice(1)))) parent.remove();
  });
  return Buffer.from(css.toString());
}

function subsetAnimations(data) {
  const css = postcss.parse(data);
  const names = new Set();
  // Keep the shared timing, print and reduced-motion rules intact.
  css.walkDecls('animation-name', ({ parent, value }) => {
    if (classes.has('animate__' + value)) names.add(value);
    else parent.remove();
  });
  css.walkAtRules(/^(?:-webkit-)?keyframes$/, rule => {
    if (!names.has(rule.params)) rule.remove();
  });
  return Buffer.from(css.toString());
}

const files = {
  'animate.css': { 'animate.min.css': 'animate/animate.min.css' },
  'autocomplete.js': { 'dist/autocomplete.min.js': 'autocomplete/autocomplete.min.js' },
  clipboard: { 'dist/clipboard.min.js': 'clipboard/clipboard.min.js' },
  '@fortawesome/fontawesome-free': { 'css/all.min.css': 'fontawesome-free/all.min.css' },
  katex: {
    'dist/katex.min.js': 'katex/katex.min.js',
    'dist/katex.min.css': 'katex/katex.min.css',
    'dist/contrib/auto-render.min.js': 'katex/contrib/auto-render.min.js',
    'dist/contrib/copy-tex.min.js': 'katex/contrib/copy-tex.min.js',
    'dist/contrib/mhchem.min.js': 'katex/contrib/mhchem.min.js'
  },
  lazysizes: { 'lazysizes.min.js': 'lazysizes/lazysizes.min.js' },
  lightgallery: {
    'lightgallery.min.js': 'lightgallery/lightgallery.min.js',
    'css/lightgallery-bundle.min.css': 'lightgallery/css/lightgallery-bundle.min.css',
    'plugins/thumbnail/lg-thumbnail.min.js': 'lightgallery/plugins/thumbnail/lg-thumbnail.min.js',
    'plugins/zoom/lg-zoom.min.js': 'lightgallery/plugins/zoom/lg-zoom.min.js',
    'images/loading.gif': 'lightgallery/images/loading.gif'
  },
  lunr: { 'lunr.min.js': 'lunr/lunr.min.js' },
  'sharer.js': { 'sharer.min.js': 'sharer/sharer.min.js' }
};
const labels = {
  '@fortawesome/fontawesome-free': 'fontawesome-free',
  'autocomplete.js': 'autocomplete',
  clipboard: 'clipboard.js',
  lunr: 'lunr.js'
};

function sync(path, data) {
  const absolute = join(root, path);
  const normalize = buffer => /\.(gif|woff2?|ttf)$/.test(path)
    ? buffer
    : Buffer.from(buffer.toString('utf8').replaceAll('\r\n', '\n'));
  if (existsSync(absolute) && normalize(readFileSync(absolute)).equals(normalize(data))) return;
  if (!update) throw new Error(`Stale theme file: ${path}. Run yarn workspace loveit-src sync-assets.`);
  mkdirSync(dirname(absolute), { recursive: true });
  writeFileSync(absolute, data);
}

for (const [name, entries] of Object.entries(files)) {
  const source = require.resolve.paths(name).map(dir => join(dir, name))
    .find(dir => existsSync(join(dir, 'package.json')));
  if (!source || require(join(source, 'package.json')).version !== versions[name]) {
    throw new Error(`Install the locked version of ${name} first`);
  }
  for (const [from, to] of Object.entries(entries)) {
    let data = readFileSync(join(source, from));
    if (name === 'animate.css') data = subsetAnimations(data);
    if (name === '@fortawesome/fontawesome-free') data = subsetIcons(data);
    sync(assets + to, data);
  }
  const fonts = name === 'katex' ? 'dist/fonts' : name === '@fortawesome/fontawesome-free' ? 'webfonts' : null;
  if (fonts) {
    for (const font of readdirSync(join(source, fonts))) {
      if (/\.(woff2?|ttf)$/.test(font)) {
        sync('static/lib/' + (name === 'katex' ? 'katex/fonts/' : 'webfonts/') + font,
          readFileSync(join(source, fonts, font)));
      }
    }
  }
  const license = ['LICENSE', 'LICENSE.txt', 'LICENSE.md'].find(file => existsSync(join(source, file)));
  if (license) {
    const text = readFileSync(join(source, license), 'utf8').replace(/[ \t]+$/gm, '').trimEnd();
    sync('licenses/' + (labels[name] || name) + '.txt', Buffer.from(text + '\n'));
  }
}

for (const name of [...Object.keys(files), 'typeit']) {
  const label = labels[name] || name;
  const lines = manifest.split('\n');
  const index = lines.findIndex(line => line.startsWith(label + '@'));
  if (index < 0) throw new Error(`Missing inventory entry for ${label}`);
  lines[index] = lines[index].replace(/@\S+/, '@' + versions[name]);
  manifest = lines.join('\n');
}
sync(assets + 'VERSION', Buffer.from(manifest));
