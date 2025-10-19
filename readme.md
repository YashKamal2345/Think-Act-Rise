# eCourts Cause List Scraper

A Python web application to fetch and download cause lists from eCourts website in real-time.

## Features

- Real-time fetching of states, districts, court complexes, and courts
- Download cause lists for specific courts or entire complexes
- PDF generation of cause lists
- Web interface with responsive design
- CLI interface for automated downloads
- Case listing check functionality

## Setup Instructions

### Prerequisites

1. Install Python 3.7+
2. Install wkhtmltopdf (required for PDF generation)

#### Windows:
Download from: https://wkhtmltopdf.org/downloads.html

#### Ubuntu/Debian:
```bash
sudo apt-get install wkhtmltopdf