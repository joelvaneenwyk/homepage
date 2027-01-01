# Joel Van Eenwyk

[joelvaneenwyk.com](https://joelvaneenwyk.com/) is a collection of software
projects, talks and engineering notes on developer tools and real-time physics.

[About](https://joelvaneenwyk.com/about/) · [Posts](https://joelvaneenwyk.com/posts/) · [Docs](https://joelvaneenwyk.com/categories/documentation/)

## Publishing

Hugo builds the site with the [local theme](themes/base). Pull requests run
checks for both the custom domain and the [GitHub Pages mirror](https://joelvaneenwyk.github.io/homepage/).

On a push to `main`, [GitHub Actions](.github/workflows/azure-static-web-apps-agreeable-bush-057d1041e.yml) publishes the verified builds
to Azure Static Web Apps and GitHub Pages after the build and dependency checks pass.

### Review a pull request

Open the Azure bot’s preview link in the PR conversation, or use the Home and
About links in the workflow summary. Each successful build on a branch in this
repository refreshes the same public preview until the PR closes or merges.
The preview requests no indexing. Anyone with the link can still view it.

Azure’s [free plan](https://learn.microsoft.com/en-us/azure/static-web-apps/quotas)
allows three simultaneous previews. If the slots are full, close an old PR
and rerun the preview job. Fork and Dependabot PRs still get the downloadable
`website` artifact without receiving deployment credentials.

## Editing the site

- **Home** — Edit the [profile and navigation](config/_default/languages.toml) or [featured projects](content/_index.md).
- **About** — Update [experience, talks and credits](content/about/index.md).
- **Contact** — Home and [Contact](content/contact/index.md) share the email address in [the profile](config/_default/languages.toml). Keep the direct address until [domain forwarding](docs/reports/2026-12-28-mail-routing.md) passes a delivery test.
- **Posts** — Add Markdown under [content/posts](content/posts/). Readers can browse by tag or category, or select Docs from the [archive navigation](layouts/partials/post-views.html). The [recent posts list](layouts/shortcodes/recent-posts.html) updates automatically.
- **Docs** — See the [incident report](content/when-www-stopped-working/index.en.md) for an example of a standalone page. Set `showInRecent: true` to include a document in the three newest items on Home while keeping it out of the blog archive and RSS feeds.
- **Design** — Edit [site styles](assets/css/_custom.scss) and keep images and other static files in [static](static/).

## Local preview

Install [Hugo Extended](https://gohugo.io/installation/) and [Dart Sass](https://sass-lang.com/install/)
on your PATH. The deployment workflow uses Hugo 0.173.2 and Dart Sass 2.3.0.
Start the preview server from the repository root.

```sh
hugo server
```

Open [localhost:1313](http://localhost:1313/) to preview changes. To inspect the
built production files after running the checks below, use
`python3 -m http.server 8000 --bind 127.0.0.1 --directory dist/www`.

## Build and verify

With Python 3.9 or later, build and [check both sites](scripts/check-site.py)
using the same command as GitHub Actions. This step needs Hugo Extended and
Dart Sass. No Node installation is needed for content or style changes.

```sh
python3 scripts/check-site.py --build
```

On Windows, use `python` in place of `python3`. The command rebuilds
`dist/www` and `dist/pages` and checks links, scripts, styles, metadata,
drafts, the sitemap, search and RSS. To check existing production output
without rebuilding, omit `--build`.

If you use [Task](https://taskfile.dev/), run `task preview`, `task build` or
`task check`. The same actions are available in VS Code under **Tasks: Run Task**.

### Mobile Lighthouse audits

Pull requests and manual workflow runs audit Home, About, Posts, a technical
article and the incident report in Chrome. The [audit script](scripts/check-lighthouse.py)
reports scores and failed audit IDs in GitHub Actions. Any failed accessibility
audit fails the check. Performance scores are advisory because
the local server omits production caching, compression and remote HTTPS embeds.
Continue to test keyboard navigation and screen reader support manually.

To reproduce after building, use Node.js 26 and Chrome. Open the HTML reports
in `dist/lighthouse` for details. Full reports stay on the machine running the audit.

```sh
npm exec --yes --ignore-scripts --package=lighthouse@13.9.1 -- python3 scripts/check-lighthouse.py
```

### Development tools

Use Node.js 26 and [Corepack](https://github.com/nodejs/corepack) to run the
Yarn version pinned in [package.json](package.json).

The tools workspace uses TypeScript 7 to check the HTML formatter. The root
keeps TypeScript 6 for ESLint and editor plugins that need its compiler API.
`corepack yarn test` runs the formatter's type check. GitHub Actions checks
the generated pages separately in Chrome.

```sh
corepack yarn install --immutable --mode=skip-build
corepack yarn npm audit --all --recursive
corepack yarn workspace loveit-src check-assets
corepack yarn workspace loveit-src build-typeit
git diff --exit-code -- themes/base/assets/lib/typeit/index.umd.js
corepack yarn lint
corepack yarn test
```

The theme ships the Font Awesome glyph rules and Animate.css effects used by
the site. Use complete class names in templates, Markdown, social data and
JavaScript so the sync script can find them. When adding or removing icons or
animations, run `corepack yarn workspace loveit-src sync-assets` and commit
the resulting stylesheet changes. CI checks them against the pinned packages.

See the [dependency update report](docs/reports/2026-12-28-dependency-security.md)
for the reasoning behind the pinned versions.
