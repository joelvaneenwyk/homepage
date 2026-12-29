# Simple Icons

This directory contains the [7.3.0](https://github.com/simple-icons/simple-icons/tree/7.3.0)
SVGs used by the theme's social and sharing options, including disabled services.
See the upstream [license](https://github.com/simple-icons/simple-icons/blob/7.3.0/LICENSE.md),
[disclaimer](https://github.com/simple-icons/simple-icons/blob/7.3.0/DISCLAIMER.md)
and [per-icon metadata](https://github.com/simple-icons/simple-icons/blob/7.3.0/_data/simple-icons.json).

To add a service, copy its SVG from the [pinned icons directory](https://github.com/simple-icons/simple-icons/tree/7.3.0/icons)
into `icons/` here. Match the filename exactly, including case. Use the filename
without `.svg` as the `Simpleicons` value. Custom social overrides need their own
SVG too. Run `corepack yarn workspace loveit-src check-assets` from the repository
root and build the site with the service enabled.
