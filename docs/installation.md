# Installation Guide

This guide covers installation on Windows, macOS, and Linux.

## Windows

Open PowerShell as Administrator and run:

```powershell
pip install nexus-cli
```

If pip is not recognised, make sure Python is added to your PATH. You can check this by running:

```powershell
python --version
```

If that fails, reinstall Python from python.org and check the box that says "Add Python to PATH" during setup.

## macOS

Open Terminal and run:

```bash
pip3 install nexus-cli
```

On macOS 12 and later you may need to use a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
pip install nexus-cli
```

## Linux

Most Linux distributions ship with Python 3 pre-installed. Run:

```bash
pip3 install nexus-cli --user
```

If you get a permissions error, add the --user flag as shown above. This installs Nexus to your home directory instead of system-wide.

## Verifying the Installation

Run the following command to confirm everything installed correctly:

```bash
nexus doctor
```

This checks that all dependencies are present and prints a summary. If anything is missing it will tell you exactly what to install.
