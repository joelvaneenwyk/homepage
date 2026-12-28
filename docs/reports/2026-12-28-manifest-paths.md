# Keeping manifest icons under the Pages path

December 28, 2026 · Follow-up to [the Hugo release checks](https://github.com/joelvaneenwyk/homepage/pull/199)

The theme links to `site.webmanifest`, which already used relative icon paths. The older `manifest.json` is still published. Its six icon paths started with a slash, so a client reading that file on the GitHub Pages mirror requested icons outside the site.

| Site | Old 36 px icon path | Corrected path |
| --- | --- | --- |
| Custom domain | `/android-chrome-36x36.png` | `/android-chrome-36x36.png` |
| Pages mirror | `/android-chrome-36x36.png` | `/homepage/android-chrome-36x36.png` |

All six paths now resolve relative to the manifest. The validator checks every icon in both files against the build's base URL and local files.

## Reproducing the check

With Hugo Extended 0.145.0 and Python on the path, run the same two builds as CI from the repository root.

```sh
hugo --cleanDestinationDir --destination dist/www
python scripts/check-site.py dist/www https://joelvaneenwyk.com/
hugo --cleanDestinationDir --destination dist/pages --baseURL https://joelvaneenwyk.github.io/homepage/
python scripts/check-site.py dist/pages https://joelvaneenwyk.github.io/homepage/
```

With the expanded check and the original manifest, the Pages build failed on the first icon because its URL lacked `/homepage/`. After the path change both builds passed, including eight icon entries across the two manifests. The theme's choice of manifest and the deployment workflow are unchanged.
