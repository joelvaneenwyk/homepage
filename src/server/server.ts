import finalHandler from 'finalhandler';
import fs from 'fs';
import { createServer } from 'http';
import { dirname, join } from 'path';
import process from 'process';

import serveStatic from 'serve-static';

function findProjectRoot(startPath: string): string {
  let currentPath = startPath;
  while (currentPath !== dirname(currentPath)) {
    if (fs.existsSync(join(currentPath, 'hugo.toml'))) {
      return currentPath;
    }
    currentPath = dirname(currentPath);
  }
  throw new Error('Could not find hugo.toml in any parent directory');
}

const root = findProjectRoot(__dirname);
const port = process.env.PORT || 13020;

if (process.argv[2] === '--test') {
  console.log('Simple import test, skipping server.');
} else {
  const serve = serveStatic(`${root}/dist/www`, { index: ['index.html', 'index.htm'] });

  // Create server
  const server = createServer(function onRequest(req, res) {
    serve(req, res, finalHandler(req, res));
  });

  // Listen
  server.listen(port, () => console.log('Listening on port', port));
}
