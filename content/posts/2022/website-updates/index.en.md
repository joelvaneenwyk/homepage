---
title: "Website Updates and Cleanup"
date: 2022-11-10T15:58:26+08:00
summary: "Moving to a static site simplified hosting. I still had to update the build tools and replace deprecated GitHub Actions."
description: "Updating Yarn dependencies and replacing deprecated GitHub Actions commands on a Hugo site in 2022."
tags: ["News", "Programming", "Web"]
categories: ["News"]
weight: 1
draft: false
---

Moving to a static site simplified hosting. When I came back to the project, two parts of the build needed attention.

* [Update the Yarn and npm dependencies and run the audit fixes](https://github.com/joelvaneenwyk/homepage/commit/5f8068aaec308cb4a9165ee07d50211d89680284)
  * [yarn-audit-fix](https://www.npmjs.com/package/yarn-audit-fix)
* [Replace deprecated GitHub Actions commands](https://github.com/joelvaneenwyk/homepage/commit/c89f452d9ad5f7d9ae204cd1917bfb2cf9a49f98).
  * [GitHub Actions: Deprecating save-state and set-output commands | GitHub Changelog](https://github.blog/changelog/2022-10-11-github-actions-deprecating-save-state-and-set-output-commands/)
