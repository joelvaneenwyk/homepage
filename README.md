# Joel Van Eenwyk

These are the pages and source for [joelvaneenwyk.github.io](https://joelvaneenwyk.github.io/).

[![Code Climate](https://codeclimate.com/github/joelvaneenwyk/homepage/badges/gpa.svg)](https://codeclimate.com/github/joelvaneenwyk/homepage)

This is the source code for the homepage of Joel Van Eenwyk (<https://www.joelvaneenwyk.com>). Going open source was not my original plan for this, but there are a lot of benefits to doing this. Perhaps my favorite reason being continuous integration (CI) support for free if hosted on a public repository.

The staging branch is also deployed automatically to Heroku at [jvaneenwyk.HerokuApp.com](http://jvaneenwyk.herokuapp.com/).

![Joel Van Eenwyk](./static/images/jve_stamp.png)

## Structure

- 📁 `content` - Markdown files and the text content of the site.
- 📁 `static` - Assets not intended to change e.g., stylesheets, images,
  etc.

## Principles and Guidelines

Based on the previous version of this site, there were a lot of learnings. The primary take-away is that the previous site was too complicated. This was especially apparent when trying to go back and revise/update it. This is in part poor documentation but also just relying on unreliable technology. Unfortunately, in the world of the web this is hard to avoid -- it moves at an incredible pace and technology you choose **will** get deprecated and replaced by something that may or may not be production ready.

1. Use only statically typed languages i.e., no JavaScript
2. Everything in the project must be linted
3. CI must be enabled from the start
4. Architecture must be well documented

**Keep it simple.**

## Build and Run

For a local preview, install [Hugo Extended](https://gohugo.io/installation/) and
[Dart Sass](https://sass-lang.com/install/) on your PATH. CI uses Hugo 0.173.2
and Dart Sass 2.3.0. Run `hugo server` from the repository root.

To check the production build, use Python 3 and run the following commands.

```sh
hugo --cleanDestinationDir --destination dist/www
python scripts/check-site.py dist/www https://joelvaneenwyk.com/
```

The developer tools use Node.js 26 and [Corepack](https://github.com/nodejs/corepack)
to run the Yarn version pinned in `package.json`. Run these checks from the root.

```sh
corepack yarn install --immutable --mode=skip-build
corepack yarn npm audit --all --recursive
corepack yarn workspace loveit-src check-assets
corepack yarn lint
corepack yarn test
```

See the [dependency update report](docs/reports/2026-12-28-dependency-security.md)
for the update decisions and verification steps.

## Resources

- 🔒 [jvaneenwyk | Heroku](https://dashboard.heroku.com/apps/jvaneenwyk)
