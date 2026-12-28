---
title: "The link my homepage got wrong"
date: 2026-12-28T09:15:00-08:00
summary: "My homepage loaded just fine. Its own canonical link went to a hostname that didn’t exist. Fixing www turned up a second problem in how I deployed the site."
description: "Restoring HTTPS for www on Azure Static Web Apps and checking that a Hugo release actually reached the web."
tags: ["Web", "Hugo", "Azure"]
categories: ["News"]
weight: 1
draft: false
---

I could open [my About page](https://joelvaneenwyk.com/about/), view the source, copy the URL out of its canonical link, paste it into a new tab and get a DNS error.

The difference was four characters. The page loaded at `joelvaneenwyk.com`. My site had added `www.` to the front of the address it recommended.

When I [moved this site to Hugo](https://joelvaneenwyk.com/website-hugo-refresh/), I was pretty happy to get rid of a lot of moving parts. Apparently I kept enough of them to break a link to the page I was already on.

## Where do you put a redirect?

I wanted old links to keep working, including links to individual posts. A redirect seemed like a small change. The interesting part was figuring out how far a request got before it failed.

Both Google and Cloudflare returned `NXDOMAIN` for `www`. A browser following that canonical link couldn’t find a server to ask for the redirect. Even with DNS fixed, a browser opening an HTTPS link would need to accept a certificate for `www` before it could read the response.

I worked through this with Codex, using the Azure CLI to trace the working address back to the Static Web App. The DNS zone had no `www` record, but the app still had an old registration for it marked `Deleting`. Clearing that inactive registration let us point a new CNAME at the app and register the hostname again. We left the working address and the mail records alone.

For a little while I had two perfectly good copies of my About page. That was useful. I could check both certificates before asking Azure to [redirect the other hostnames](https://learn.microsoft.com/en-us/azure/static-web-apps/custom-domain-default) to the bare domain. That setting also affects the address Azure generates for the app, so I checked what else was attached first.

## The test I’d keep

A redirect from the front page to the front page can hide a fairly annoying bug. If every link ends up at the front page, that test still passes.

I used a path and a query string I could recognize at a glance.

```sh
curl -sS -L --max-redirs 3 -o /dev/null \
  -w '%{http_code} %{num_redirects} %{url_effective}\n' \
  'http://www.joelvaneenwyk.com/about/?via=profile'
```

```text
200 2 https://joelvaneenwyk.com/about/?via=profile
```

The first redirect switched to HTTPS. The second dropped `www`. Starting with HTTPS took one hop, and going straight to the final address took none.

## Why was the old link still there?

With the redirect working, I looked at the source again. It still said `www`.

The [recent build changes](https://github.com/joelvaneenwyk/homepage/pull/199) already told Hugo to use the bare domain. The build even checked the generated canonical links, sitemap and RSS feed. It passed. So did the deployment to [GitHub Pages](https://joelvaneenwyk.github.io/homepage/).

The Azure deployment had failed. The old site was still doing a perfectly good job of serving the old files.

After fixing deployment authentication, I retried just that job. Having the original build saved as a GitHub Actions artifact made this part particularly satisfying. I could compare the actual bytes served for the homepage, About page and [an older post](https://joelvaneenwyk.com/website-updates/) with the files that had passed the checks. I also recalculated the integrity hashes of the scripts and stylesheets those pages loaded. All nine matched.

Opening the homepage would have worked before I started, halfway through the fix and after I finished. Next time I’ll also follow a link the site wrote for me.

[Repair report and verification results](https://github.com/joelvaneenwyk/homepage/pull/203)
