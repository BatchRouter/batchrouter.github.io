# Contributing to Wiz directory

## Report a problem or suggest an idea

Check the [open issues](https://github.com/BatchRouter/batchrouter.github.io/issues) and use the **Bug report** or **Feature request** form. Include your version or URL, the relevant platform, and the behavior you expected. Follow [SECURITY.md](SECURITY.md) to report security issues privately.

## Make a change

1. Fork the repository and create a topic branch from `main`.
2. Run the relevant checks below. Keep the changes focused and explain how you tested them.
3. Open a pull request against `main` and link the related issue. A maintainer will review it.

The source for each product site lives in its own repository.

## Check your changes

From the repository root, run `python -m http.server 8000 --bind 127.0.0.1` and open [the local homepage](http://127.0.0.1:8000/). Verify the updated links in a browser. Keep the homepage, [sitemap](sitemap.xml) and [robots.txt](robots.txt) in sync when changing a product URL. GitHub Pages publishes the reviewed `main` branch.

Run `python3 .github/check-directory.py` from the repository root to check the directory locally.

For a bug in an installer or tool, use that project's issue tracker. The [directory README](README.md) has direct links to the product repositories.

Contributions are covered by the [project license](LICENSE). Please follow our [code of conduct](CODE_OF_CONDUCT.md).
