# Restoring www and the Azure deployment

December 28, 2026 · [Hostname repair #191](https://github.com/joelvaneenwyk/homepage/issues/191) · [Release checks #197](https://github.com/joelvaneenwyk/homepage/issues/197)

The site is reachable at both public names. Old links under `www` now redirect permanently to the HTTPS apex, `https://joelvaneenwyk.com/`. A separate deployment failure was keeping an older build online. The [Azure deployment retry](https://github.com/joelvaneenwyk/homepage/actions/runs/52343249764/job/161898398837) succeeded and the new pages identify the apex as their canonical host.

## What broke and what changed

| Observation | Action | Evidence after the change |
| --- | --- | --- |
| Google and Cloudflare returned `NXDOMAIN` for `www`. Azure still showed an inactive custom domain in the `Deleting` state. | Verified the authoritative zone and the app serving the apex. Cleared the inactive binding, created the missing CNAME with a five-minute TTL and registered `www` on that app. | Both resolvers returned the CNAME and an address. Both hostnames passed certificate verification. |
| Once HTTPS worked, both names served the same page directly. | Reviewed the app's hostnames and environments. Set the apex as the [default domain](https://learn.microsoft.com/en-us/azure/static-web-apps/custom-domain-default) after both bindings were ready. | The generated Azure hostname and `www` now redirect to the apex. No other active custom hosts or preview environments were attached. |
| The build and Pages deployment succeeded, but Azure rejected the deployment credential. Live canonical links still pointed to `www`. | Confirmed that the failed push still represented the intended release. Synchronized the existing Actions secret with the current app credential through standard input, then retried only the failed job. | The job succeeded using the existing build artifact. No workflow change or credential rotation was needed. |

The Azure CLI was used to inspect the site and DNS zone and to apply the hosting changes. The version identifiers for the apex address, delegation, MX and TXT records were unchanged. [Mail routing was reviewed separately](https://github.com/joelvaneenwyk/homepage/issues/198).

## What a visitor sees

Each row passed for both `/` and `/about/?via=profile`. All redirects were HTTP 301 responses. The final response was HTTP 200 at the HTTPS apex with the original path and query.

| Starting host | HTTP request | HTTPS request |
| --- | --- | --- |
| Apex | One redirect to HTTPS | Direct |
| www | Upgrade to HTTPS, then redirect to apex | One redirect to apex |
| Generated Azure hostname | Upgrade to HTTPS, then redirect to apex | One redirect to apex |

All 12 checks passed after deployment. To repeat the public deep-link check, run the command below with certificate verification enabled. Inspect the status and `Location` lines, then check the final URL.

```sh
curl --silent --show-error --location --max-redirs 3 --proto-redir '=https' \
  --dump-header - --output /dev/null --write-out '%{http_code} %{url_effective}\n' \
  'http://www.joelvaneenwyk.com/about/?via=profile'
```

Expected final line is `200 https://joelvaneenwyk.com/about/?via=profile`. On Windows, use `curl.exe` and replace `/dev/null` with `NUL`.

## How the deployed build was checked

- Compared the live [homepage](https://joelvaneenwyk.com/), [About page](https://joelvaneenwyk.com/about/) and [2022 update](https://joelvaneenwyk.com/website-updates/) byte for byte with the workflow artifact. Canonical and Open Graph URLs matched each page.
- Compared nine distinct local scripts and stylesheets on those pages with the artifact and recalculated their SHA-512 integrity values. All matched the HTML.
- Checked the preview image, search index, robots sitemap reference, all 68 sitemap locations and all 10 RSS item links and identifiers. Counts describe this release and will change as posts are added.

These checks cover routing and the sampled release files. Interactive search, mobile navigation and the remaining mirror checks are tracked separately in [#197](https://github.com/joelvaneenwyk/homepage/issues/197).

## If this recurs

Check public DNS, certificate validity, redirects and the deployed bytes in that order. If a redirect causes trouble, unset the default domain to let the verified hosts serve directly while investigating. Leave the working apex records in place. For a rejected deployment, confirm the intended app and release before updating any repository secret. Never paste credential values into a log, ticket or pull request.
