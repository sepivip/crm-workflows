# Security policy

## Supported versions

Security fixes are applied to the latest release and the `main` branch.

## Report a vulnerability

Please do not open a public issue for a vulnerability that could expose credentials, private CRM data, personal information, or unsafe external actions. Use GitHub's private vulnerability reporting for this repository. If that feature is unavailable, contact the maintainer at `bekaz@adwise.ge` with the subject `CRM Workflows security report`.

Include the affected skill or file, the host and version, reproduction steps using synthetic data, the likely impact, and a suggested mitigation if you have one. Do not include real customer records, access tokens, transcripts, or production exports.

## Trust boundary

This repository contains instructions and development scripts; it does not contain CRM credentials or a bundled connector. Installed skills can only access tools and data exposed by the host environment. Review a skill before installation, grant the minimum permissions needed, and inspect every proposed external action before confirmation.
