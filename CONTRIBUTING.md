# Contributing to the BatchRouter homepage

## Report a problem or suggest an idea

Check the [open issues](https://github.com/BatchRouter/batchrouter.github.io/issues) and use the bug report or feature request form. Include the affected URL, browser, operating system and expected behavior. Follow [SECURITY.md](SECURITY.md) to report security issues privately.

Each project maintains its own website and issue tracker. For example, report problems with the Wiz installer in [StartWiz](https://github.com/BatchRouter/StartWiz/issues).

## Make a change

1. Fork the repository and create a topic branch from `main`.
2. Edit [index.html](index.html), [404.html](404.html) or the relevant assets.
3. Run `python3 .github/check-directory.py` from the repository root. The check covers the two card destinations, the error page link, local assets, canonical URL, sitemap, robots directives and IndexNow file.
4. [Preview the site locally](README.md#preview-and-check-the-site). Test both cards by keyboard and pointer on narrow and wide layouts. Check that the error page leads back home.
5. Open a pull request against `main`. Link the related issue and describe how you tested the change.

Keep the root sitemap limited to the homepage. Update the project sitemap links in [robots.txt](robots.txt) when a project site moves.

Contributions are covered by the [project license](LICENSE). Please follow our [code of conduct](CODE_OF_CONDUCT.md).
