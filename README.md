# Nuvrak

Personal data engineering toolbox. Snippets, references, and cheatsheets live in one tree you can search from the terminal.

## Why it exists

Data engineering knowledge tends to scatter: a window function in an old notebook, a join pattern in a gist, an API page lost in browser history. Nuvrak keeps those resources together and makes them searchable.

Each resource has a technology, a category, tags, and a status. Search can find a pattern by any of those fields, and the status records how far you trust it:

| Status | Meaning |
| --- | --- |
| `collected` | Saved, not reviewed yet |
| `reviewed` | Read and kept on purpose |
| `adapted` | Changed to fit your work |
| `tested` | Used and confirmed |
| `deprecated` | Kept for history, no longer the pattern to copy |

Snippets are stored as source files and displayed with highlighting. Nuvrak only reads their metadata.

## Demos

Search across names, tags, technologies, categories, and descriptions. Every word in the query has to match.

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
uv run nuvrak
```

`uv sync` creates the environment and installs the project, including the `nuvrak` command.

## Usage

```bash
uv run nuvrak search window
uv run nuvrak show "Broadcast Join"
uv run nuvrak read "Running Total"
uv run nuvrak --help
```

| Command | What it does |
| --- | --- |
| `nuvrak` | Interactive search |
| `nuvrak search QUERY` | Ranked matches for every term in the query |
| `nuvrak show NAME` | Metadata for one resource |
| `nuvrak read NAME` | File contents, highlighted for `.py` and `.sql` |
| `nuvrak add` | Interactive prompt for a new reference or snippet |
| `nuvrak add-reference` | Register an external reference from flags |

`read` on a reference that only has a URL reports that there is no content file. The link is on `show`.

## Adding a resource

Use the prompts, pass flags, or drop a file into `knowledge/`. `show` and `read` look resources up by name, so keep names unique.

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

### Reference from the command line

```bash
uv run nuvrak add-reference \
  --name "Delta Lake Optimize" \
  --technology databricks \
  --category optimization \
  --url https://docs.databricks.com/en/delta/optimize.html \
  --tags "delta,optimize"
```

That writes `knowledge/databricks/references/delta-lake-optimize.yaml`. The filename is a slug of the name. If that file already exists, the command fails and leaves it unchanged.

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

**Cheatsheet.** A YAML file with `type: cheatsheet`, plus an optional Markdown file with the same name in the same directory (`window-functions.yaml` and `window-functions.md`). `read` prints the Markdown when it is present.

Required fields for every resource are `name`, `type`, `technology`, and `category`. `type` is `snippet`, `reference`, or `cheatsheet`. `tags` is a list. `status` defaults to `collected` and must be one of the values in the table above.
