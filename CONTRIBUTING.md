# Contributing to AutoHedge

Thanks for your interest in contributing. This guide is the one linked
from the README.

## Getting started

1. Fork the repository.
2. Create a feature branch (`git checkout -b feature/AmazingFeature`).
3. Make your change and keep it focused on one thing.
4. Commit with a clear message (`git commit -m 'Add some AmazingFeature'`).
5. Push to your fork (`git push origin feature/AmazingFeature`).
6. Open a pull request describing what changed and why.

## Before you open the pull request

- Run the linters and tests that apply to the files you touched.
- Never commit API keys, wallet keys, `.env` files, or trade logs with
  account data. Use `.env.example` to document new variables instead.
- If your change touches order execution or risk sizing, say so plainly
  in the pull request and explain how you tested it without real funds.

## Reporting issues

Use the GitHub issue tracker and include the version, your Python
version, and the smallest example that reproduces the problem. Please
remove any keys or account details from logs before posting them.
