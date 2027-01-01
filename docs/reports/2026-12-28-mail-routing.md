# Mail routing review

December 28, 2026 · Updated December 31, 2026 · [Issue #198](https://github.com/joelvaneenwyk/homepage/issues/198)

**Restore incoming mail first.** Keep the direct Gmail links on Home and Contact until forwarding works end to end. The [site checks](../../scripts/check-site.py) verify that both pages point to the same direct inbox on each build. They run offline and cannot verify delivery.

## What the review established

- **December 28.** The authoritative Azure DNS zone and two public resolvers agreed on the incoming mail servers (MX) and sender policy (SPF). The MX and apex TXT record versions stayed identical through [the web repair](https://github.com/joelvaneenwyk/homepage/issues/191).
- **December 31.** Google Public DNS and Cloudflare still returned two GoDaddy MX records and one SPF policy referencing Google. Neither returned a DMARC record at `_dmarc`. Receiving and sending can use different providers. These records cannot confirm a working forward or an active sender.
- **Delivery remains unverified.** Historical forwarding was confirmed privately. The review found no current outbound sample to verify sender authentication. Home and Contact on both live sites still link directly to the same inbox. No account, forward, DNS record or public address changed. No test mail was sent.

## Restore and verify forwarding privately

1. Check [My Products](https://account.godaddy.com/products/) for an active **Email Forwarding** product. GoDaddy [retired credits bundled with domain purchases](https://www.godaddy.com/help/create-edit-or-delete-forwards-with-email-forwarding-42254). A registered domain alone does not establish eligibility.
2. If active, open **Forwards** in the [Email & Office Dashboard](https://productivity.godaddy.com/). Verify the intended alias and ownership of its destination before sending anything. If a rule is missing or wrong, get approval to restore that rule. Leave matching MX records alone.
3. With permission, send a uniquely labeled, non-sensitive test from an independent account to each intended alias. [Sending from the destination itself can hide a forwarded copy](https://improvmx.com/guides/testing-forwarding-same-gmail-account/). Confirm receipt, delivery time and spam placement. Check the reply address before replying. If delivery fails, inspect the bounce or forwarding log privately.
4. Keep the direct contact link until delivery succeeds. Address any change to the public address in a separate review. Receiving a forward does not enable sending from the domain.

## Sender policy

Preserve the current SPF record during recovery. Before enabling outbound mail, confirm the authorized services privately. For each service, inspect the receiving provider's authentication results on a real message. Check the SPF result and envelope domain, the DKIM result and signing domain, and alignment with the visible From domain. A forwarded message from a third party cannot validate this domain's sending setup.

For [DMARC](https://www.rfc-editor.org/rfc/rfc9989.html), start with monitoring only (`p=none`) once an approved, private aggregate-report destination (`rua`) is working. Review the sources and investigate unexpected failures before considering quarantine or rejection. Publishing a policy requires separate approval.

## If the existing service is unavailable

One fallback is [ImprovMX forwarding](https://improvmx.com/pricing/). It would process inbound mail. [Sending as the domain](https://improvmx.com/guides/forwarding-vs-smtp/) is a separate capability.

If ImprovMX is selected, its [official CLI](https://github.com/improvmx/cli) supports two read-only checks after authentication. Run them privately for the configured domain. The alias list contains destinations and should stay out of CI logs.

```sh
improvmx alias list example.com
improvmx domain check example.com
```

1. Confirm the complete alias inventory and intended recipients privately. Check existing forwards and any catch-all rule to avoid dropping mail. Get approval for the provider and the routing change.
2. Verify the destination and prepare explicit aliases. ImprovMX [creates a catch-all by default](https://improvmx.com/guides/catchall-wildcard-aliases/). Remove that new wildcard before switching traffic if only named addresses should receive mail. Keep a private copy of the current mail records and retain the old service through the transition.
3. Compare the provider's [DNS requirements](https://improvmx.com/guides/generic-dns-configuration/) and [bounce handling](https://improvmx.com/guides/why-does-improvmx-need-spf/) with the authorized senders. Maintain a single SPF policy and preserve unrelated TXT and web records.
4. After an approved cutover, verify the public answers and repeat the delivery test. If the new route fails, restore the saved records and recheck delivery. Restoring records cannot reactivate an expired account.

Keep mailbox names, destinations, raw headers, report contents and account identifiers out of the repository. Record only the outcome of the checks in the public issue.
