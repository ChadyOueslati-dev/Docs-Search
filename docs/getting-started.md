# Getting Started

Nexus CLI is a command-line tool for managing and searching internal documentation. It indexes markdown and text files, then lets you search them using both keyword and semantic search.

## Requirements

- Python 3.9 or higher
- At least 512MB of free disk space
- A folder containing markdown or text files

## Installation

Download the latest release from the repository and run the installer script.

```bash
pip install nexus-cli
```

After installation, verify it works by running:

```bash
nexus --version
```

You should see the version number printed in the terminal.

## Your First Search

Point Nexus at a folder of docs and run the index command:

```bash
nexus index ./docs
```

Once indexing is complete, start the search server:

```bash
nexus serve
```

Open your browser at http://localhost:8000 to use the search interface.
