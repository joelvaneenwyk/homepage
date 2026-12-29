# Dependency and security review · 28 December 2026

## What changed

Nine Dependabot branches were integrated together so the final lockfile and
deployment workflow could be tested as a unit. Each branch remains in the Git
history. The table describes what actually shipped in the combined change.

| PRs | Decision |
| --- | --- |
| #202, #207, #208 | Refresh the application and theme packages, including Node types and core-js. Use a shared Yarn 4.19.0 lockfile for the root, server, tools and theme. |
| #210, #211, #213 | Pin CodeQL v4, setup-node v7 and checkout v7 to reviewed commits. |
| #212 | Integrate the setup-go update, then remove the unused Go installation. The three CodeQL analyses run without a build. |
| #167 | Keep Husky 9.1.7. The proposed 9.1.6 would be a downgrade. |
| #209 | Keep the commit at the tip of Azure's v1 deployment branch. The proposed older tag was 28 commits behind it. |

The original lockfile accounted for 154 open Dependabot alerts. Updating direct
packages alone left vulnerable transitive dependencies. Removing the unused
static server and replacing Browserify and the HTML formatter with esbuild and
Prettier eliminated the remaining affected paths. No advisory exceptions were
added. Dependency install scripts are disabled.

Removed unused example service credentials from the theme configuration.
Search continues to use the local Lunr index.

The language menus now check the destination origin and protocol before
navigation. The optional TypeIt animation accepts the theme's explicit strings
and skips parsing existing markup. Its modified bundle can be regenerated with
`corepack yarn workspace loveit-src build-typeit`.

Hugo Extended 0.173.2 uses Dart Sass for the theme. CI verifies the Sass archive
checksum before extracting it. The language settings and taxonomy templates now
use the current Hugo conventions.

## Browser assets

The first clean workspace audit missed a vendored copy of KaTeX 0.16.0.
Checking the scripts and styles referenced by the generated HTML against npm
found six advisories for that version. The theme now ships KaTeX 0.19.4,
Font Awesome Free 7.3.1, lightGallery 3.0.0 and Sharer.js 0.5.4.

The nine browser packages used by the generated pages now have direct pins in
the theme workspace. CI compares the checked-in assets with those packages and
rebuilds the optional TypeIt bundle. This keeps standalone Hugo builds usable.
After updating a pin, run `corepack yarn workspace loveit-src sync-assets` and
review the resulting diff, including license and font changes.

This check covers the active local browser packages. Review dormant theme
integrations before enabling them. Externally hosted scripts such as the
comments widget are outside this lockfile.

## Verification

- An immutable install, a recursive Yarn audit of every workspace, ESLint,
  TypeScript checks and the compiled server smoke test passed locally. The audit
  reported no advisories.
- A local headless Chrome test rendered math and icons, returned a matching
  search result and opened a sample lightGallery image without script errors.
- Both URL configurations passed the site checker. The production sitemap
  retained the same 71 URLs as the preceding release.
- The deploy workflow now requires the dependency checks and both site builds.
  Pull requests validate the artifacts without deploying them.
- CodeQL runs on JavaScript/TypeScript, Actions workflows and Python. Check the
  default branch after merging because PR results alone cannot establish the
  final repository alert counts.

See [local build instructions](../../README.md#build-and-verify) and the
[workflow history](https://github.com/joelvaneenwyk/homepage/actions) for
reproduction and release results.

## Update policy and limits

TypeScript stays at 6.0.3 while the lint tooling requires a version below 6.1.
Yarn's minimum publication age remains in effect for new releases. Recheck
compatibility and eligible releases during the next scheduled update. A clean
audit covers known advisories for the resolved packages at the time of the
check. It cannot establish the absence of vulnerabilities in all shipped code.
