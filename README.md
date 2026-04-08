# NML to RSS Converter

A Python script that converts Dow Jones News Markup Language (.nml) files to RSS 2.0 format.

## Overview

This tool parses Dow Jones NML (DJNML) files and converts them into standard RSS feeds, making it easy to syndicate and consume news articles from Dow Jones sources.

## Features

- ✅ Converts DJNML files to RSS 2.0 format
- ✅ Extracts article metadata (headline, author, publication date)
- ✅ Preserves full article content with HTML formatting
- ✅ Includes subject categories and geographic tags
- ✅ Generates valid RSS feeds compatible with all RSS readers

## Requirements

- Python 3.6 or higher
- No external dependencies (uses standard library only)

## Installation

Clone this repository:

```bash
git clone https://github.com/SuryaMylavarapu/nml_to_rss.git
cd nml_to_rss
```

Make the script executable (optional):

```bash
chmod +x djnml_to_rss.py
```

## Usage

### Quick Start with Sample File

Try the converter with the included example:

```bash
python3 djnml_to_rss.py examples/sample.nml -o output.rss
```

### Basic Usage

```bash
python3 djnml_to_rss.py input.nml
```

This will create an RSS file named `input.rss` in the same directory.

### Specify Output File

```bash
python3 djnml_to_rss.py input.nml -o output.rss
```

### Customize Feed Metadata

```bash
python3 djnml_to_rss.py input.nml \
  -t "My News Feed" \
  -d "Custom description for my feed" \
  -l "https://example.com"
```

### Command-Line Options

- `input` - Input .nml file path (required)
- `-o, --output` - Output RSS file path (default: input_name.rss)
- `-t, --title` - RSS feed title (default: "Dow Jones News Feed")
- `-d, --description` - RSS feed description (default: "Converted from DJNML")
- `-l, --link` - RSS feed link (default: "https://www.wsj.com")

## Example

```bash
# Convert a Dow Jones NML file to RSS using the sample file
python3 djnml_to_rss.py examples/sample.nml -o feed.rss

# Output:
# Parsing DJNML file: examples/sample.nml
# Found 1 article(s)
#   1. USA250: The Business of Work (A Special Report)...
# RSS feed written to: feed.rss
```

The `examples/` directory contains a sample DJNML file (Wall Street Journal article about the history of work in America) that you can use to test the converter.

## RSS Feed Structure

The generated RSS feed includes:

### Channel Elements
- Title
- Description
- Link
- Language (en-us)
- Last build date
- Generator

### Item Elements
- Title (article headline)
- Link (generated from accession number)
- Description (first 500 characters)
- Content (full article text in HTML)
- Author (extracted from metadata)
- Publication date
- GUID (unique identifier)
- Categories (subject tags and geographic codes)

## NML File Format

This script is designed for Dow Jones News Markup Language (DJNML) files with the following structure:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE doc SYSTEM "djnml-1.0b.dtd">
<doc>
  <djnml>
    <head>
      <docdata>
        <djn>
          <djn-newswires>
            <djn-mdata>
              <!-- Metadata here -->
            </djn-mdata>
          </djn-newswires>
        </djn>
      </docdata>
    </head>
    <body>
      <headline>Article Title</headline>
      <text>
        <p>Article content...</p>
      </text>
    </body>
  </djnml>
</doc>
```

## Output Format

The script generates valid RSS 2.0 XML:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <title>Dow Jones News Feed</title>
    <description>Converted from DJNML</description>
    <link>https://www.wsj.com</link>
    <item>
      <title>Article Headline</title>
      <link>https://www.wsj.com/articles/...</link>
      <description>Article excerpt...</description>
      <content>Full article content...</content>
      <author>Author Name</author>
      <pubDate>Mon, 01 Dec 2025 07:00:02 +0000</pubDate>
      <guid>djnml-accession-number</guid>
      <category>Subject Tag</category>
    </item>
  </channel>
</rss>
```

## Validation

The generated RSS feeds are validated and comply with the RSS 2.0 specification. You can validate your output using:

- [W3C Feed Validation Service](https://validator.w3.org/feed/)
- Python's xml.etree.ElementTree parser
- Any RSS reader application

## License

MIT License - feel free to use and modify as needed.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Author

Surya Mylavarapu

## Support

For issues or questions, please open an issue on GitHub.
