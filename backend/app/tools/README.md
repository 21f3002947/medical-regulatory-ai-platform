# Tools

Tool definitions for agent use.

## Overview

Tools are functions that agents can call to perform specific tasks.

## Structure

Each tool should:
- Have a clear, descriptive name
- Include comprehensive docstrings
- Define strict input/output schemas
- Handle errors gracefully
- Be composable with other tools

## Examples

- `search_evidence()` - Search evidence database
- `retrieve_document()` - Retrieve document from storage
- `extract_metadata()` - Extract metadata from document
