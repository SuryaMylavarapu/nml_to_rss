#!/usr/bin/env python3
"""
Convert Dow Jones NML (News Markup Language) files to RSS format.

This script parses Dow Jones .nml files and converts them to RSS 2.0 format.
"""

import xml.etree.ElementTree as ET
from datetime import datetime
import argparse
import sys
from pathlib import Path
import re


def parse_djnml_file(nml_path):
    """Parse a Dow Jones NML file and extract article information."""
    try:
        tree = ET.parse(nml_path)
        root = tree.getroot()

        articles = []

        # Find all djnml elements (there may be multiple articles)
        for djnml in root.findall('.//djnml'):
            article = {}

            # Extract metadata
            mdata = djnml.find('.//djn-mdata')
            if mdata is not None:
                article['brand'] = mdata.get('brand', '')
                article['display_date'] = mdata.get('display-date', '')
                article['accession_number'] = mdata.get('accession-number', '')
                article['page_citation'] = mdata.get('page-citation', '')

            # Extract headline
            headline = djnml.find('.//headline')
            if headline is not None:
                article['headline'] = headline.text.strip() if headline.text else ''
            else:
                article['headline'] = 'Untitled Article'

            # Extract body text
            text_elem = djnml.find('.//text')
            if text_elem is not None:
                # Gather all paragraphs
                paragraphs = []
                for p in text_elem.findall('.//p'):
                    if p.text:
                        text = p.text.strip()
                        if text:  # Skip empty paragraphs
                            paragraphs.append(text)

                article['content'] = '\n\n'.join(paragraphs)
            else:
                article['content'] = ''

            # Extract coding/subject information
            subjects = []
            for subject in djnml.findall('.//djn-subject/c'):
                if subject.text:
                    subjects.append(subject.text.strip())
            article['subjects'] = subjects

            # Extract geographic codes
            geo_codes = []
            for geo in djnml.findall('.//djn-geo/c'):
                if geo.text:
                    geo_codes.append(geo.text.strip())
            article['geo'] = geo_codes

            # Extract function metadata for author
            author = 'Unknown'
            for func in djnml.findall('.//djn-function/c'):
                if func.text and func.text.startswith('F/UN='):
                    author = func.text.replace('F/UN=', '').strip()
                    break
            article['author'] = author

            # Parse display date
            try:
                if article.get('display_date'):
                    # Format: 20251201T070002.572Z
                    date_str = article['display_date']
                    dt = datetime.strptime(date_str[:15], '%Y%m%dT%H%M%S')
                    article['pub_date'] = dt.strftime('%a, %d %b %Y %H:%M:%S +0000')
                else:
                    article['pub_date'] = datetime.now().strftime('%a, %d %b %Y %H:%M:%S +0000')
            except (ValueError, AttributeError):
                article['pub_date'] = datetime.now().strftime('%a, %d %b %Y %H:%M:%S +0000')

            articles.append(article)

        return articles

    except ET.ParseError as e:
        print(f"Error parsing NML file: {e}", file=sys.stderr)
        sys.exit(1)
    except FileNotFoundError:
        print(f"File not found: {nml_path}", file=sys.stderr)
        sys.exit(1)


def create_rss_feed(articles, title="Dow Jones News Feed", description="Converted from DJNML", link="https://www.wsj.com"):
    """Create an RSS feed from article data."""

    # Create RSS root element - simple version without namespace complications
    rss = ET.Element('rss')
    rss.set('version', '2.0')

    channel = ET.SubElement(rss, 'channel')

    # Add channel metadata
    ET.SubElement(channel, 'title').text = title
    ET.SubElement(channel, 'description').text = description
    ET.SubElement(channel, 'link').text = link
    ET.SubElement(channel, 'language').text = 'en-us'
    ET.SubElement(channel, 'lastBuildDate').text = datetime.now().strftime('%a, %d %b %Y %H:%M:%S +0000')
    ET.SubElement(channel, 'generator').text = 'DJNML to RSS Converter'

    # Add items for each article
    for article in articles:
        item = ET.SubElement(channel, 'item')

        # Title
        ET.SubElement(item, 'title').text = article.get('headline', 'Untitled Article')

        # Link (use accession number to create unique link)
        accession = article.get('accession_number', 'unknown')
        article_link = f"{link}/articles/{accession}"
        ET.SubElement(item, 'link').text = article_link

        # Description (first 500 chars of content)
        content = article.get('content', '')
        description = content[:500] + '...' if len(content) > 500 else content
        ET.SubElement(item, 'description').text = description

        # Full content (without namespace - use extension field)
        if content:
            content_elem = ET.SubElement(item, 'content')
            paragraphs = content.split('\n\n')
            html_paragraphs = '\n'.join([f'<p>{para}</p>' for para in paragraphs])
            content_elem.text = html_paragraphs

        # Author
        author = article.get('author', 'Unknown')
        ET.SubElement(item, 'author').text = author

        # Publication date
        ET.SubElement(item, 'pubDate').text = article.get('pub_date', '')

        # GUID
        guid_elem = ET.SubElement(item, 'guid', isPermaLink='false')
        guid_elem.text = f"djnml-{article.get('accession_number', datetime.now().timestamp())}"

        # Categories (from subjects)
        for subject in article.get('subjects', []):
            ET.SubElement(item, 'category').text = subject

        # Add geographic tags as categories
        for geo in article.get('geo', []):
            ET.SubElement(item, 'category').text = f"Geography: {geo}"

    return rss


def write_rss_file(rss_element, output_path):
    """Write RSS element to file with proper formatting."""

    # Write directly using ElementTree
    tree = ET.ElementTree(rss_element)
    ET.indent(tree, space='  ')

    with open(output_path, 'wb') as f:
        f.write(b'<?xml version="1.0" encoding="UTF-8"?>\n')
        tree.write(f, encoding='utf-8', xml_declaration=False)

    print(f"RSS feed written to: {output_path}")


def main():
    parser = argparse.ArgumentParser(
        description='Convert Dow Jones NML files to RSS format'
    )
    parser.add_argument('input', help='Input .nml file path')
    parser.add_argument('-o', '--output', help='Output RSS file path (default: input_name.rss)')
    parser.add_argument('-t', '--title', default='Dow Jones News Feed', help='RSS feed title')
    parser.add_argument('-d', '--description', default='Converted from DJNML',
                       help='RSS feed description')
    parser.add_argument('-l', '--link', default='https://www.wsj.com', help='RSS feed link')

    args = parser.parse_args()

    # Determine output path
    if args.output:
        output_path = args.output
    else:
        input_path = Path(args.input)
        output_path = input_path.with_suffix('.rss')

    # Parse NML file
    print(f"Parsing DJNML file: {args.input}")
    articles = parse_djnml_file(args.input)

    if not articles:
        print("Warning: No articles found in NML file", file=sys.stderr)
    else:
        print(f"Found {len(articles)} article(s)")
        for i, article in enumerate(articles, 1):
            print(f"  {i}. {article.get('headline', 'Untitled')[:80]}")

    # Create RSS feed
    rss = create_rss_feed(articles, args.title, args.description, args.link)

    # Write to file
    write_rss_file(rss, output_path)


if __name__ == '__main__':
    main()
