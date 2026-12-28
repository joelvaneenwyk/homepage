# Mail routing review

December 28, 2026 · [Issue #198](https://github.com/joelvaneenwyk/homepage/issues/198) · Read-only review

**No mail records changed.** The web repair left the existing mail route and sender policy intact. The remaining decision is whether to move inbound forwarding to a free service. No account was created, no messages were sent and no provider change was made.

## What was checked

The authoritative Azure DNS zone and two public resolvers agreed on the inbound MX records and the published SPF policy. The services named by those records differ. This can be intentional because a domain can receive mail through one provider and send through another. DNS alone cannot establish whether a particular address forwards successfully or which senders are still in use.

The MX and apex TXT record versions were identical before and after [the web repair](https://github.com/joelvaneenwyk/homepage/issues/191). Current forwarding entitlements and end-to-end delivery remain unverified. No current outbound sample was available to validate SPF and DKIM alignment. Those checks belong in a private review.

## A no-cost option

[ImprovMX's free tier](https://improvmx.com/pricing/) lists one domain, 25 aliases and 500 forwarded messages per day at the time of review. It can forward to an existing inbox while registration and authoritative DNS stay where they are. The forwarding service would process inbound mail. [Sending as the domain](https://improvmx.com/guides/forwarding-vs-smtp/) is a separate capability. Ordinary replies would use the destination account's address.

## Checking availability privately

The registrar's domain portfolio confirms registration. Use the [GoDaddy Forwards dashboard](https://www.godaddy.com/help/create-edit-or-delete-forwards-with-email-forwarding-42254) to check forwarding credits and active rules. The documented [GoDaddy MCP email tools](https://developer.godaddy.com/en/docs/api-users/mcp/tools/email) check mailbox eligibility, which does not establish whether a forwarding rule exists.

If ImprovMX is selected, its [official CLI](https://github.com/improvmx/cli) supports two read-only checks after authentication. Run them privately for the configured domain. The alias list contains destinations and should stay out of CI logs.

```sh
improvmx alias list example.com
improvmx domain check example.com
```

## Before any migration

1. Confirm the complete alias inventory and intended recipients privately. Check existing forwards and any catch-all rule to avoid dropping mail. Get approval for the provider and the routing change.
2. Verify the destination and prepare explicit aliases. ImprovMX [creates a catch-all by default](https://improvmx.com/guides/catchall-wildcard-aliases/). Remove that new wildcard before switching traffic if only named addresses should receive mail. Keep a private copy of the current mail records and retain the old service through the transition.
3. Compare the provider's [DNS requirements](https://improvmx.com/guides/generic-dns-configuration/) with the authorized senders. Maintain a single SPF policy and preserve unrelated TXT records. Do not infer sender authorization from the MX targets.
4. After an approved cutover, verify the public answers and test each alias from an independent account. Check delivery and reply identity privately. Restore the prior mail route if delivery fails.
5. If the domain sends mail, inspect a real received message from each authorized sender for SPF, DKIM and alignment with the visible From domain. Start [DMARC monitoring](https://learn.microsoft.com/en-us/microsoft-365/security/office-365-security/use-dmarc-to-validate-email?view=o365-worldwide) with `p=none` and a verified aggregate-report destination before considering enforcement.

Keep mailbox names, destinations, raw headers, report contents and account identifiers out of the repository. Record only the outcome of the checks in the public issue.
