# Security Policy

## Supported versions

Security fixes go into the latest release on PyPI. Upgrade to it before you report a problem.

## Reporting a vulnerability

Report it privately through GitHub: **Security → Report a vulnerability** on this repository
(<https://github.com/yolabingo/bunny-cdn-python-sdk/security/advisories/new>).
Do not open a public issue for a vulnerability.

Include the SDK version, what you did, what happened, and the impact you see.
You get an answer within 7 days. A fix is released and the advisory is published
once it is ready, and you are credited unless you ask not to be.

## Secrets

The SDK redacts API keys, passwords and tokens in its debug logs (see [docs/LOGGING.md](docs/LOGGING.md)).
If you find a log line or exception that shows one, report it as a vulnerability.
