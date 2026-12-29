---
title: "Incident report: Broken www links and a stalled Azure deployment"
date: 2026-12-28T09:15:00-08:00
type: incident
showInRecent: true
categories: ["Documentation"]
description: "How a missing DNS record broke www links, why Azure kept serving an older release, and how both repairs were verified."
comment: false
---

**Resolved December 28, 2026.** The site remained available at `joelvaneenwyk.com`,
but links to `www.joelvaneenwyk.com` failed. Some of those links came from
the site itself. Its pages still identified the unreachable address as their
preferred (canonical) URL.

## Why links failed

The DNS record for `www` was missing. Browsers could not find a server to
request a redirect from. Azure Static Web Apps still listed an inactive
registration for that hostname.

The repair removed the inactive registration, restored the DNS alias (CNAME)
and registered `www` again. Once both hostnames passed certificate checks,
the site’s default domain was set to `joelvaneenwyk.com`. Azure then
redirected requests for `www` to the working address.

## Why the old links persisted

The corrected site had built successfully, but Azure had rejected the deployment
credential. The previous release was still online. Synchronizing the GitHub
Actions secret with the existing Azure credential and retrying only the failed
deployment published the verified build.

## How the repair was verified

All 12 routing checks passed. For example, a request to
`http://www.joelvaneenwyk.com/about/?via=profile` took two permanent
redirects, first to HTTPS and then to the bare domain. The final response
was HTTP 200 at `https://joelvaneenwyk.com/about/?via=profile`. Both the
path and the query string survived.

The deployed homepage, About page and a 2022 post matched the build byte for
byte. Their canonical URLs used the bare domain, and all nine checked scripts
and stylesheets passed integrity checks.

[Full repair report, test commands and recovery steps](https://github.com/joelvaneenwyk/homepage/blob/9abc228ff647ed19e3d5589a483c48ac661679c7/docs/reports/2026-12-28-azure-https-and-deployment.md)
