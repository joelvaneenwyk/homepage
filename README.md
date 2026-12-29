# Joel Van Eenwyk

[joelvaneenwyk.com](https://joelvaneenwyk.com/) is a collection of software
projects, talks and engineering notes on developer tools and real-time physics.

[About](https://joelvaneenwyk.com/about/) · [Posts](https://joelvaneenwyk.com/posts/) · [Docs](https://joelvaneenwyk.com/categories/documentation/)

## Publishing

Hugo builds the site with the [local theme](themes/base). Pull requests run
checks for both the custom domain and the [GitHub Pages mirror](https://joelvaneenwyk.github.io/homepage/).

On a push to `main`, [GitHub Actions](.github/workflows/azure-static-web-apps-agreeable-bush-057d1041e.yml) publishes the verified builds
to Azure Static Web Apps and GitHub Pages after the build and dependency checks pass.

## Editing the site

- **Home** — Edit the [profile and navigation](config/_default/languages.toml) or [featured projects](content/_index.md).
- **About** — Update [experience, talks and credits](content/about/index.md).
- **Posts** — Add Markdown under [content/posts](content/posts/). The [recent posts list](layouts/shortcodes/recent-posts.html) updates automatically.
- **Docs** — See the [incident report](content/when-www-stopped-working/index.en.md) for an example of a standalone page.
- **Design** — Edit [site styles](assets/css/_custom.scss) and keep images and other static files in [static](static/).

## Local preview

Install [Hugo Extended](https://gohugo.io/installation/) and [Dart Sass](https://sass-lang.com/install/)
on your PATH. The deployment workflow uses Hugo 0.173.2 and Dart Sass 2.3.0.
Start the preview server from the repository root.

```sh
hugo server
```

Open [localhost:1313](http://localhost:1313/) to preview changes.

## Build and verify

Run the [site checks](scripts/check-site.py) with Python 3 for both destinations.
The script verifies canonical links, local assets, the sitemap, search and RSS feeds.

```sh
hugo --cleanDestinationDir --destination dist/www
python3 scripts/check-site.py dist/www https://joelvaneenwyk.com/

hugo --cleanDestinationDir --destination dist/pages --baseURL https://joelvaneenwyk.github.io/homepage/
python3 scripts/check-site.py dist/pages https://joelvaneenwyk.github.io/homepage/
```

### Development tools

Use Node.js 26 and [Corepack](https://github.com/nodejs/corepack) to run the
Yarn version pinned in [package.json](package.json).

```sh
corepack yarn install --immutable --mode=skip-build
corepack yarn npm audit --all --recursive
corepack yarn workspace loveit-src check-assets
corepack yarn workspace loveit-src build-typeit
git diff --exit-code -- themes/base/assets/lib/typeit/index.umd.js
corepack yarn lint
corepack yarn test
```

See the [dependency update report](docs/reports/2026-12-28-dependency-security.md)
for the reasoning behind the pinned versions.
