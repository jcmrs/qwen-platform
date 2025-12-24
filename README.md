# qwen-platform

Welcome to the qwen-platform project!

## Overview
This project serves as the main platform for Qwen-related development and tools.

## Structure
- `UPSTREAM/` - Contains independent clones of upstream repositories for study and analysis. Each clone in this directory maintains its own repository structure and remote links, separate from the main project repository.

## Getting Started
Instructions for setting up and using this platform will be added here as the project develops.

## Working with UPSTREAM Clones
To add an upstream repository for study:
1. Navigate to the UPSTREAM/ directory: `cd UPSTREAM/`
2. Clone the desired repository: `git clone <repository-url>`
3. Each clone will maintain its own git history, branches, and remote connections

Important notes:
- Repositories cloned into UPSTREAM/ maintain their own independent git history
- The main project repository does not track the .git directories of upstream clones
- Each upstream clone can be managed independently with its own remotes and branches
- Use this directory for studying upstream code, comparing implementations, or conducting analysis

## Contributing
Please follow standard gitflow practices when contributing to this project.