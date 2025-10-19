import requests
from bs4 import BeautifulSoup
import json
import time
import os
from datetime import datetime, timedelta
import re
from urllib.parse import urlencode
import pdfkit

class ECourtsScraper:
    def __init__(self):
        self.base_url = "https://services.ecourts.gov.in/ecourtindia_v6/"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
    def get_states(self):
        """Fetch all states from eCourts website"""
        try:
            url = f"{self.base_url}?p=cause_list/index"
            response = self.session.get(url)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            state_select = soup.find('select', {'id': 'sate_code'})
            if state_select:
                states = []
                options = state_select.find_all('option')[1:]  # Skip first option
                for option in options:
                    state_code = option.get('value')
                    state_name = option.get_text(strip=True)
                    if state_code and state_name:
                        states.append({'code': state_code, 'name': state_name})
                return states
            return []
        except Exception as e:
            print(f"Error fetching states: {e}")
            return []

    def get_districts(self, state_code):
        """Fetch districts for a given state"""
        try:
            url = f"{self.base_url}?p=cause_list/district"
            data = {
                'sate_code': state_code,
                'court_level': '2',  # District Courts
                'court_complex_code': ''
            }
            
            response = self.session.post(url, data=data)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            district_select = soup.find('select', {'id': 'dist_code'})
            if district_select:
                districts = []
                options = district_select.find_all('option')[1:]  # Skip first option
                for option in options:
                    district_code = option.get('value')
                    district_name = option.get_text(strip=True)
                    if district_code and district_name:
                        districts.append({'code': district_code, 'name': district_name})
                return districts
            return []
        except Exception as e:
            print(f"Error fetching districts: {e}")
            return []

    def get_court_complexes(self, state_code, district_code):
        """Fetch court complexes for a given district"""
        try:
            url = f"{self.base_url}?p=cause_list/court_complex"
            data = {
                'sate_code': state_code,
                'dist_code': district_code,
                'court_level': '2'  # District Courts
            }
            
            response = self.session.post(url, data=data)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            complex_select = soup.find('select', {'id': 'court_complex_code'})
            if complex_select:
                complexes = []
                options = complex_select.find_all('option')[1:]  # Skip first option
                for option in options:
                    complex_code = option.get('value')
                    complex_name = option.get_text(strip=True)
                    if complex_code and complex_name:
                        complexes.append({'code': complex_code, 'name': complex_name})
                return complexes
            return []
        except Exception as e:
            print(f"Error fetching court complexes: {e}")
            return []

    def get_courts(self, state_code, district_code, court_complex_code):
        """Fetch courts for a given court complex"""
        try:
            url = f"{self.base_url}?p=cause_list/court_est"
            data = {
                'sate_code': state_code,
                'dist_code': district_code,
                'court_complex_code': court_complex_code,
                'court_level': '2'
            }
            
            response = self.session.post(url, data=data)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            court_select = soup.find('select', {'id': 'court_code'})
            if court_select:
                courts = []
                options = court_select.find_all('option')[1:]  # Skip first option
                for option in options:
                    court_code = option.get('value')
                    court_name = option.get_text(strip=True)
                    if court_code and court_name:
                        courts.append({'code': court_code, 'name': court_name})
                return courts
            return []
        except Exception as e:
            print(f"Error fetching courts: {e}")
            return []

    def download_court_cause_list(self, state_code, district_code, court_complex_code, court_code, date_str):
        """Download cause list for a specific court"""
        try:
            # Convert date to required format
            date_obj = datetime.strptime(date_str, '%Y-%m-%d')
            formatted_date = date_obj.strftime('%d/%m/%Y')
            
            url = f"{self.base_url}?p=cause_list/cause_list_report"
            
            params = {
                'sate_code': state_code,
                'dist_code': district_code,
                'court_complex_code': court_complex_code,
                'court_code': court_code,
                'court_level': '2',
                'causelist_date': formatted_date
            }
            
            # Generate PDF using the cause list URL
            cause_list_url = f"{url}&{urlencode(params)}"
            
            # Configure pdfkit options
            options = {
                'page-size': 'A4',
                'margin-top': '0.75in',
                'margin-right': '0.75in',
                'margin-bottom': '0.75in',
                'margin-left': '0.75in',
                'encoding': "UTF-8",
                'custom-header': [
                    ('User-Agent', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
                ],
                'no-outline': None
            }
            
            # Create downloads directory
            downloads_dir = os.path.join(os.path.dirname(__file__), 'downloads')
            os.makedirs(downloads_dir, exist_ok=True)
            
            # Generate filename
            filename = f"cause_list_{state_code}_{district_code}_{court_complex_code}_{court_code}_{date_str}.pdf"
            filepath = os.path.join(downloads_dir, filename)
            
            # Generate PDF
            pdfkit.from_url(cause_list_url, filepath, options=options)
            
            return filename
            
        except Exception as e:
            print(f"Error downloading cause list: {e}")
            return None

    def download_complex_cause_list(self, state_code, district_code, court_complex_code, date_str):
        """Download cause list for all courts in a complex"""
        try:
            # Get all courts in the complex
            courts = self.get_courts(state_code, district_code, court_complex_code)
            
            if not courts:
                return None
            
            # Convert date to required format
            date_obj = datetime.strptime(date_str, '%Y-%m-%d')
            formatted_date = date_obj.strftime('%d/%m/%Y')
            
            # Create downloads directory
            downloads_dir = os.path.join(os.path.dirname(__file__), 'downloads')
            os.makedirs(downloads_dir, exist_ok=True)
            
            filename = f"complex_cause_list_{state_code}_{district_code}_{court_complex_code}_{date_str}.pdf"
            filepath = os.path.join(downloads_dir, filename)
            
            # Generate PDF with all courts
            options = {
                'page-size': 'A4',
                'margin-top': '0.75in',
                'margin-right': '0.75in',
                'margin-bottom': '0.75in',
                'margin-left': '0.75in',
                'encoding': "UTF-8",
                'custom-header': [
                    ('User-Agent', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
                ]
            }
            
            # Create a temporary HTML file with all cause list iframes
            temp_html = f"""
            <html>
            <head>
                <title>Court Complex Cause List - {date_str}</title>
                <style>
                    body {{ font-family: Arial, sans-serif; margin: 20px; }}
                    .court-section {{ margin-bottom: 40px; page-break-after: always; }}
                    h2 {{ color: #333; border-bottom: 2px solid #333; padding-bottom: 10px; }}
                    iframe {{ width: 100%; height: 800px; border: 1px solid #ccc; }}
                </style>
            </head>
            <body>
                <h1>Court Complex Cause List</h1>
                <h3>Date: {date_str}</h3>
            """
            
            for court in courts:
                court_url = f"{self.base_url}?p=cause_list/cause_list_report&sate_code={state_code}&dist_code={district_code}&court_complex_code={court_complex_code}&court_code={court['code']}&court_level=2&causelist_date={formatted_date}"
                
                temp_html += f"""
                <div class="court-section">
                    <h2>{court['name']}</h2>
                    <iframe src="{court_url}"></iframe>
                </div>
                """
            
            temp_html += "</body></html>"
            
            # Save temporary HTML and convert to PDF
            temp_html_path = os.path.join(downloads_dir, "temp_cause_list.html")
            with open(temp_html_path, 'w', encoding='utf-8') as f:
                f.write(temp_html)
            
            pdfkit.from_file(temp_html_path, filepath, options=options)
            
            # Clean up temporary file
            try:
                os.remove(temp_html_path)
            except:
                pass
            
            return filename
            
        except Exception as e:
            print(f"Error downloading complex cause list: {e}")
            return None

    def check_case_listing(self, cnr=None, case_type=None, case_number=None, case_year=None):
        """Check if a case is listed today or tomorrow"""
        try:
            # This would require additional implementation for case search
            # For now, returning a placeholder response
            return {
                'success': True,
                'listed': False,
                'message': 'Case search feature to be implemented',
                'details': {}
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}

# CLI Interface
def main():
    import argparse
    import sys
    
    parser = argparse.ArgumentParser(description='eCourts Cause List Scraper')
    parser.add_argument('--today', action='store_true', help='Download cause list for today')
    parser.add_argument('--tomorrow', action='store_true', help='Download cause list for tomorrow')
    parser.add_argument('--causelist', action='store_true', help='Download cause list for specific date')
    parser.add_argument('--date', type=str, help='Date in YYYY-MM-DD format')
    parser.add_argument('--state', type=str, help='State code')
    parser.add_argument('--district', type=str, help='District code')
    parser.add_argument('--complex', type=str, help='Court complex code')
    parser.add_argument('--court', type=str, help='Court code')
    
    args = parser.parse_args()
    
    scraper = ECourtsScraper()
    
    if args.today:
        date_str = datetime.now().strftime('%Y-%m-%d')
    elif args.tomorrow:
        date_str = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
    elif args.date:
        date_str = args.date
    else:
        print("Please specify a date or use --today/--tomorrow")
        sys.exit(1)
    
    if args.court:
        # Download specific court
        pdf_path = scraper.download_court_cause_list(
            args.state, args.district, args.complex, args.court, date_str
        )
    elif args.complex:
        # Download entire complex
        pdf_path = scraper.download_complex_cause_list(
            args.state, args.district, args.complex, date_str
        )
    else:
        print("Please specify court complex or specific court")
        sys.exit(1)
    
    if pdf_path:
        print(f"Cause list downloaded: {pdf_path}")
    else:
        print("Failed to download cause list")

if __name__ == "__main__":
    main()
