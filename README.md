# BatchRouter homepage

[batchrouter.github.io](https://batchrouter.github.io/) has two cards. The **BatchRouter** card opens [batchrouter.com](https://batchrouter.com/). The **Wiz tools** card opens [StartWiz](https://batchrouter.github.io/StartWiz/) for tool downloads and installation.

## Preview and check the site

Run these commands from the repository root with Python 3.9 or later.

```sh
python3 .github/check-directory.py
python3 -m http.server 8000 --bind 127.0.0.1
```

Open [the homepage](http://127.0.0.1:8000/) and [the error page](http://127.0.0.1:8000/404.html). GitHub Pages serves the static files directly from `main`.

## Search and discovery

The homepage identifies the site as **BatchRouter** in its Open Graph tags and `WebSite` structured data. The directory check verifies that both names agree and that the structured URL matches the canonical homepage. Keep each product at its own destination when updating the cards.

The [root sitemap](sitemap.xml) lists the homepage. [robots.txt](robots.txt) also links to the individual project sitemaps. The directory check covers StartWiz, ContextWiz, NoteWiz and MailWiz. Check the deployed XML before adding a project. Each entry must resolve under its own GitHub Pages path. When a new site goes live, add its sitemap to the root crawler list and the directory check. The [IndexNow verification file](3d72d861cd90f692338201cfc950705d.txt) belongs at the site root.

See [Contributing](CONTRIBUTING.md) for change and review instructions. Report security issues through [the security policy](SECURITY.md).

The site source and documentation are licensed under the [Apache License 2.0](LICENSE). See [NOTICE](NOTICE) for attribution. Third-party assets retain their own licenses.
