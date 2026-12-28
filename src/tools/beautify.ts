import fs from 'fs';
import { format } from 'prettier';
import path, { join, resolve } from 'path';

function getFiles(directory: fs.PathLike): string[] {
  const files: string[] = [];

  fs.readdirSync(directory).forEach((filename) => {
    const absolutePath = path.resolve(`${directory.toString()}/${filename}`);

    if (fs.statSync(absolutePath).isDirectory()) {
      getFiles(absolutePath).forEach((directoryFilename) => files.push(directoryFilename));
    } else {
      files.push(absolutePath);
    }
  });

  return files;
}

function getRelativePath(inputPath: string): string {
  const absolutePath = path.resolve('./');
  return inputPath.replace(absolutePath, '').replace(/\\/g, '/');
}

async function main(): Promise<void> {
  const root = resolve('../../');
  const distRoot = join(root, 'dist');
  const files = getFiles(distRoot);
  for (const filename of files.filter(file => file.endsWith('.html'))) {
    const data = fs.readFileSync(filename, 'utf8');
    const pretty = await format(data, { parser: 'html', tabWidth: 2 });
    if (data !== pretty) {
      fs.writeFileSync(filename, pretty);
      console.log('Beautified:', getRelativePath(filename));
    }
  }

  console.log(`Beautified output files: ${distRoot}`);
}

main();
