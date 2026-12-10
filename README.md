# Nuvrak

Personal data engineering toolbox. Snippets, references, and cheatsheets live in one Git-friendly tree you can search instantly from a local Web UI or the terminal.

## Why it exists

Data engineering knowledge tends to scatter: a window function in an old notebook, a join pattern in a gist, an API page lost in browser history. Nuvrak keeps those resources together as plain source files (`.py`, `.sql`, `.yaml`, `.md`) and indexes both their metadata and code bodies into a local **SQLite FTS5** cache (`.nuvrak/index.db`) for millisecond full-text search.

Each resource has a technology, a category, tags, and a status. The status records how far you trust it:

| Status | Meaning |
| --- | --- |
| `collected` | Saved, not reviewed yet |
| `reviewed` | Read and kept on purpose |
| `adapted` | Changed to fit your work |
| `tested` | Used and confirmed |
| `deprecated` | Kept for history, no longer the pattern to copy |

Files inside `knowledge/` are always the single source of truth; `.nuvrak/index.db` is gitignored and incrementally synchronized by file `mtime` on demand.

## Demos

### Web UI (`nuvrak serve`)

Ranked search across titles, tags, descriptions, and code with reactive facet counts, inline copy buttons, and automatic **Related Resources**:

![Nuvrak Web UI search and related resources](docs/images/web-search.png)

Full-text search inside snippet code bodies — matching symbols like `whenNotMatchedInsertAll` surface the exact line preview in the list and highlight/scroll to that line in the code viewer:

![Nuvrak Web UI full-text code search and line highlight](docs/images/web-code-match.png)

Faceted browsing by technology, type, and category with URL-persisted state, SQL/Python syntax highlighting, and a `Code only` / `Full file` toggle:

![Nuvrak Web UI technology filtering and SQL snippet viewer](docs/images/web-browse.png)

### Terminal CLI

`search` queries the incremental SQLite FTS5 index across metadata and code bodies, showing where each result matched:

![nuvrak search window](docs/images/search.png)

`show` prints the metadata for one resource. Names are matched without case sensitivity.

![nuvrak show Broadcast Join](docs/images/show.png)

`read` prints the file. Python and SQL are highlighted.

![nuvrak read Running Total](docs/images/read.png)

With no command, `nuvrak` opens an interactive search: type a query, pick a result, and optionally open its content. `/q` ends the session.

## Setup

Nuvrak needs Python 3.11 or newer and [uv](https://docs.astral.sh/uv/).

```bash
uv sync
uv run nuvrak serve --open
```

`uv sync` creates the environment and installs the project, including the `nuvrak` command.

## Usage

```bash
uv run nuvrak serve --port 8000 --open
uv run nuvrak search "tech:pyspark watermark"
uv run nuvrak search "whenNotMatchedInsertAll" --limit 5
uv run nuvrak reindex
uv run nuvrak show "Broadcast Join"
uv run nuvrak read "Running Total"
uv run nuvrak --help
```

| Command | What it does |
| --- | --- |
| `nuvrak` | Interactive terminal search |
| `nuvrak serve` | Local web server with full-text search, filters, code highlights, and one-click copy |
| `nuvrak search QUERY` | BM25-ranked search across metadata and code (`-n` / `--limit` to cap results) |
| `nuvrak reindex` | Rebuild the local SQLite FTS5 search index (`.nuvrak/index.db`) from disk |
| `nuvrak show NAME` | Metadata for one resource |
| `nuvrak read NAME` | File contents, syntax-highlighted for `.py` and `.sql` |
| `nuvrak add` | Interactive prompt for a new reference or snippet |
| `nuvrak add-reference` | Register an external reference from CLI flags |
| `nuvrak add-snippet` | Register a Python or SQL snippet from `--code` or `--file` |
| `nuvrak add-cheatsheet` | Register a Markdown cheatsheet from `--content` or `--file` |

`read` on a reference that only has a URL reports that there is no content file. The link is on `show`.

## Search Engine & Query Syntax

Both the CLI (`nuvrak search`) and Web UI (`/api/search`) share the same **SQLite FTS5 + BM25** engine:

- **Full-text metadata & code search**: searches titles, tags, technology, category, description, and stripped code/Markdown bodies, with code line excerpts.
- **Smart tokenization**: strips diacritics (`agregação` matches `agregacao`) and splits `camelCase`, `PascalCase`, `snake_case`, and `kebab-case` identifiers (`with column renamed` matches `withColumnRenamed`; `"merge asof"` matches `merge_asof`).
- **Fuzzy typo fallback**: automatically falls back to bounded Damerau-Levenshtein matching when strict search yields no hits (`brodcast` → `broadcast`, `wartermark` → `watermark`).
- **Query operators**:

| Syntax | Example | Effect |
| --- | --- | --- |
| `tech:` / `technology:` | `tech:pyspark join` | Filter by technology |
| `cat:` / `category:` | `cat:delta-lake merge` | Filter by category |
| `tag:` / `tags:` | `tag:kafka` | Filter by tag |
| `type:` | `type:reference delta` | Filter by `snippet`, `reference`, or `cheatsheet` |
| `lang:` / `language:` | `lang:sql window` | Filter by `python`, `sql`, or `markdown` |
| `status:` | `status:tested` | Filter by trust status |
| `-term` / `-op:val` | `tech:pyspark join -rdd` | Exclude matching term or facet |
| `"exact phrase"` | `"window function"` | Require exact phrase match |

## Web UI

Start the local web server for keyboard-driven research and fast copy-paste into your projects:

```bash
uv run nuvrak serve --port 8000 --open
```

Key features:

- **Instant copy workflow**: press `Enter` while searching (or `Ctrl+Shift+C` anywhere / `c` unfocused) to copy the selected snippet without clearing your search, or click `Copy` directly on any result card or the sticky code toolbar.
- **Matched line highlighting**: code-body matches automatically highlight and scroll to the matched line in the syntax-highlighted code viewer.
- **Reactive facets & URL state**: `Tech`, `Type`, and `Category` counts update live for your current query, and filters/selection sync to the URL (`?q=...&tech=...&type=...&cat=...&id=...`) so refreshing or comparing tabs side-by-side works cleanly.
- **Favorites, Recents & Related**: pin favorites (`f` or `★`), browse recently viewed items on the home screen, open the `?` operators/recent-searches popover, and jump between **Related Resources** (snippets, docs, and cheatsheets) at the bottom of each item.
- **Resizable split pane**: drag the divider (or use `←`/`→` when focused) to adjust sidebar width, persisted in `localStorage`.

| Shortcut | Action |
| --- | --- |
| `/` or `Ctrl+K` | Focus search bar |
| `↑` / `↓` (or `j` / `k`) | Navigate results |
| `Enter` (in search) / `c` / `Ctrl+Shift+C` | Copy selected code or reference URL |
| `f` | Toggle favorite (`★`) |
| `Esc` | Close popover → unfocus search → clear search |
| `?` | Toggle operators & recent searches popover |

## Adding a resource

Use the interactive prompt, pass CLI flags, or drop a file directly into `knowledge/`. `show` and `read` look resources up by name, so keep names unique.

### Interactive

```bash
uv run nuvrak add
```

The prompt asks for a reference, a Python snippet, or a SQL snippet, then the name, technology, category, tags, and description. A reference also asks for an `http://` or `https://` URL. A snippet writes a header-only file and leaves the code for you to fill in.

The menu offers these technologies and categories. A file you add by hand can use any other category string.

| Technology | Categories |
| --- | --- |
| `python` | `data-structures`, `functions`, `file-io`, `error-handling`, `performance` |
| `pyspark` | `dataframe`, `joins`, `window-functions`, `transformations`, `aggregations`, `performance` |
| `sql` | `querying`, `joins`, `window-functions`, `cte`, `data-modeling`, `performance` |
| `databricks` | `delta-lake`, `jobs`, `workflows`, `unity-catalog`, `optimization` |

### From the command line

**Reference:**

```bash
uv run nuvrak add-reference \
  --name "Delta Lake Optimize" \
  --technology databricks \
  --category optimization \
  --url https://docs.databricks.com/en/delta/optimize.html \
  --tags "delta,optimize"
```

**Snippet:**

```bash
uv run nuvrak add-snippet \
  --name "Broadcast Join" \
  --technology pyspark \
  --category joins \
  --language python \
  --tags "broadcast,performance" \
  --description "Broadcasts a smaller DataFrame to avoid a shuffle join." \
  --code $'from pyspark.sql.functions import broadcast\nresult = large_df.join(broadcast(small_df), "id")'
```

**Cheatsheet:**

```bash
uv run nuvrak add-cheatsheet \
  --name "PySpark Window Functions" \
  --technology pyspark \
  --category window-functions \
  --tags "window,ranking" \
  --file ./window-functions.md
```

Each command writes slug-named files under `knowledge/<technology>/<type>s/`. If the target file already exists, the command fails and leaves it unchanged.

### Files

```text
knowledge/
└── <technology>/
    ├── snippets/
    │   ├── broadcast-join.py
    │   └── running-total.sql
    ├── references/
    │   └── pyspark-dataframe-api.yaml
    └── cheatsheets/
        ├── window-functions.yaml
        └── window-functions.md
```

**Python snippet.** Put a `.py` file in `knowledge/<technology>/snippets/`. The technology is the folder name. The module docstring holds the metadata: the first line is the name, then `Category`, `Tags`, and `Status`, then a blank line and the description. The code follows the docstring.

```python
"""
Broadcast Join

Category: joins
Tags: performance, optimization
Status: tested

Optimize joins when one DataFrame is sufficiently small
to be broadcast to the worker nodes.
"""
```

**SQL snippet.** Same folder, with a `.sql` file. The metadata is a block comment at the top of the file, using the same fields.

```sql
/*
Running Total

Category: window-functions
Tags: sum, cumulative, running-total, analytics
Status: collected

Calculate cumulative sales values ordered by transaction date.
*/
```

**Reference.** A YAML file outside `snippets/`, conventionally under `references/`. `type` is `reference`, and `url` is required.

```yaml
name: PySpark DataFrame API
type: reference
technology: pyspark
category: dataframe
url: https://spark.apache.org/docs/latest/api/python/reference/pyspark.sql/dataframe.html
tags:
  - pyspark
  - dataframe
status: collected
```

**Cheatsheet.** A YAML file with `type: cheatsheet`, plus an optional Markdown file with the same name in the same directory (`window-functions.yaml` and `window-functions.md`). `read` prints the Markdown when it is present, and the Web UI renders it with per-block copy buttons.

Required fields for every resource are `name`, `type`, `technology`, and `category`. `type` is `snippet`, `reference`, or `cheatsheet`. `tags` is a list. `status` defaults to `collected` and must be one of the values in the table above.
