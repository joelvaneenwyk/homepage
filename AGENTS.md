# Working on the homepage

This repository builds a static Hugo site for [joelvaneenwyk.com](https://joelvaneenwyk.com/)
and a GitHub Pages mirror under `/homepage/`. Start from `main`. Keep each PR
focused on one issue and explain what you verified.

## Where to edit

- Edit the profile and menu in `config/_default/languages.toml`, featured projects in
  `content/_index.md` and the biography in `content/about/index.md`.
- Write posts under `content/posts/`. The homepage uses
  `layouts/shortcodes/recent-posts.html`. Check the archive and feeds when changing it.
- Keep incident reports in standalone page bundles. Use
  `content/when-www-stopped-working/index.en.md` as the example. Preserve the URL,
  Docs listing and neutral voice. Do not attribute generated text to Joel.
- Prefer site overrides in `layouts/` and `assets/css/_custom.scss` for site-specific
  changes. The local theme lives in `themes/base/`. Edit its JavaScript in
  `themes/base/src/js/` and regenerate the bundle with `corepack yarn build:theme:babel`.
  Use the theme's sync or build scripts for vendored assets.
- Keep generated site output in `dist/` out of commits. This repository is public.
  For posts marked `private: true`, keep `draft: true` and
  `build: {list: never, render: never, publishResources: false}` together.
  Hugo's build options keep them out of draft previews too. Anyone can still
  read the source on GitHub. Keep confidential material outside this repository.
  Leave visibility and authorship unchanged unless explicitly requested.

## Before opening a PR

- Follow [Build and verify](README.md#build-and-verify) for changes to content,
  templates, styles or configuration. Check the production domain and the mirror.
  Use Hugo URL helpers so links and assets work below a subpath.
- For visible changes, preview with `hugo server` and check narrow and wide screens.
  Verify affected links, images and navigation.
- For dependency, bundle or TypeScript changes, also run the
  [development tools checks](README.md#development-tools) using the pinned Yarn version.
  Review generated diffs and keep unrelated lockfile changes out.
- Report checks you could not run. Use signed commits when available. PRs validate
  the builds. For site changes, verify the Azure preview and include the link
  in the review handoff. If unavailable, explain why and point to the build
  artifact. Only pushes to `main` publish the production site.
