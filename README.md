# Wiz tools

The [Wiz tools homepage](https://batchrouter.github.io/) helps visitors choose an open-source tool for files, storage or APIs. Each product site is built and published from its own public repository.

| Website | What it does | Source |
| --- | --- | --- |
| [SearchWiz](https://batchrouter.github.io/SearchWiz/) | Find files and folders by name from an index on your computer. Search from the desktop or with the srw command. | [GitHub](https://github.com/BatchRouter/SearchWiz) |
| [GrepWiz](https://batchrouter.github.io/GrepWiz/) | Search text inside files, folders or streams. View surrounding lines, emit JSON and preview replacements. | [GitHub](https://github.com/BatchRouter/GrepWiz) |
| [WatchWiz](https://batchrouter.github.io/WatchWiz/) | Watch for file creates, edits, renames and removals. Filter events or stream them as JSON Lines. | [GitHub](https://github.com/BatchRouter/WatchWiz) |
| [CopyWiz](https://batchrouter.github.io/CopyWiz/) | Copy files and directory trees. Verify transferred bytes and see which file metadata the destination could preserve. | [GitHub](https://github.com/BatchRouter/CopyWiz) |
| [ZipWiz](https://batchrouter.github.io/ZipWiz/) | Browse and extract common archives. Create and verify .zwz archives from the desktop or command line. | [GitHub](https://github.com/BatchRouter/ZipWiz) |
| [HashWiz](https://batchrouter.github.io/HashWiz/) | Create BLAKE3 or SHA-256 manifests, verify copies against them and find byte-identical duplicates. | [GitHub](https://github.com/BatchRouter/HashWiz) |
| [SpaceWiz](https://batchrouter.github.io/SpaceWiz/) | See what fills a drive in an interactive treemap. Review large files and folders before deciding what to remove. | [GitHub](https://github.com/BatchRouter/SpaceWiz) |
| [DiskWiz](https://batchrouter.github.io/DiskWiz/) | Inspect drives and partition layouts. Plan partition changes and write a new GPT disk image for a test workflow. | [GitHub](https://github.com/BatchRouter/DiskWiz) |
| [BenchWiz](https://batchrouter.github.io/BenchWiz/) | Compare repeated command runs and measure temporary-file I/O. Export timings and all raw samples. | [GitHub](https://github.com/BatchRouter/BenchWiz) |
| [ApiWiz](https://batchrouter.github.io/ApiWiz/) | Build and send HTTP requests. Organize collections and inspect the response status, headers and body. | [GitHub](https://github.com/BatchRouter/ApiWiz) |
| [McpWiz](https://batchrouter.github.io/McpWiz/) | Connect an MCP client to the Wiz file tools in a local workspace. Use read-only tools by default. | [GitHub](https://github.com/BatchRouter/McpWiz) |
| [StartWiz](https://batchrouter.github.io/StartWiz/) | Choose your operating system and get installers, portable packages and SHA-256 checksums. | [GitHub](https://github.com/BatchRouter/StartWiz) |
| [DocWiz](https://batchrouter.github.io/DocWiz/) | Find command examples, installation guides and troubleshooting for the Wiz tools. | [GitHub](https://github.com/BatchRouter/DocWiz) |
| [CoreWiz](https://batchrouter.github.io/CoreWiz/) | Set up the developer workspace, find shared Rust crates and explore reproducible research. | [GitHub](https://github.com/BatchRouter/CoreWiz) |
| [DesignWiz](https://batchrouter.github.io/DesignWiz/) | Try the Wiz palettes, controls and searchable settings. Reuse the shared stylesheet. | [GitHub](https://github.com/BatchRouter/DesignWiz) |

## Preview the homepage

From the repository root, run `python -m http.server 8000 --bind 127.0.0.1` and open `http://127.0.0.1:8000/`. The public homepage is a static page served by GitHub Pages from this repository.

## Search and sitemap files

The root `sitemap.xml` lists the canonical homepage and the fourteen product homepages. `robots.txt` links to it and to each product’s sitemap. Update the homepage, sitemap and robots references together when a project joins or moves. The existing public `.txt` verification file remains at the root for [IndexNow](https://www.indexnow.org/).

## Website analytics

The homepage uses the shared consent interface and loader from [CoreWiz](https://github.com/BatchRouter/CoreWiz/tree/main/presentation/analytics). Analytics runs only on the public homepage after acceptance. [Privacy notice](https://batchrouter.github.io/DocWiz/privacy/)

The bundled Inter font is licensed under the [SIL Open Font License 1.1](assets/Inter-LICENSE.txt).


## Contributing and license

See [CONTRIBUTING.md](CONTRIBUTING.md) to report a problem or update the directory. Report security issues through [SECURITY.md](SECURITY.md).

The original directory source and documentation are licensed under the [Apache License 2.0](LICENSE). See [NOTICE](NOTICE) for attribution. Third-party assets retain their own licenses.
