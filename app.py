from flask import Flask, render_template, request, jsonify, send_file
from scraper import ECourtsScraper
import json
import os
from datetime import datetime, timedelta
import threading

app = Flask(__name__)
scraper = ECourtsScraper()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/get_states', methods=['GET'])
def get_states():
    """Get all states"""
    try:
        states = scraper.get_states()
        return jsonify({'success': True, 'states': states})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/get_districts', methods=['POST'])
def get_districts():
    """Get districts for selected state"""
    try:
        state_code = request.json.get('state_code')
        districts = scraper.get_districts(state_code)
        return jsonify({'success': True, 'districts': districts})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/get_court_complexes', methods=['POST'])
def get_court_complexes():
    """Get court complexes for selected district"""
    try:
        state_code = request.json.get('state_code')
        district_code = request.json.get('district_code')
        court_complexes = scraper.get_court_complexes(state_code, district_code)
        return jsonify({'success': True, 'court_complexes': court_complexes})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/get_courts', methods=['POST'])
def get_courts():
    """Get courts for selected court complex"""
    try:
        state_code = request.json.get('state_code')
        district_code = request.json.get('district_code')
        court_complex_code = request.json.get('court_complex_code')
        courts = scraper.get_courts(state_code, district_code, court_complex_code)
        return jsonify({'success': True, 'courts': courts})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/download_cause_list', methods=['POST'])
def download_cause_list():
    """Download cause list as PDF"""
    try:
        data = request.json
        state_code = data.get('state_code')
        district_code = data.get('district_code')
        court_complex_code = data.get('court_complex_code')
        court_code = data.get('court_code')
        date_str = data.get('date')
        download_all = data.get('download_all', False)
        
        # Validate date
        try:
            selected_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            today = datetime.now().date()
            if selected_date < today:
                return jsonify({'success': False, 'error': 'Cannot download cause list for past dates'})
        except ValueError:
            return jsonify({'success': False, 'error': 'Invalid date format'})
        
        if download_all:
            # Download all courts in the complex
            pdf_path = scraper.download_complex_cause_list(
                state_code, district_code, court_complex_code, date_str
            )
        else:
            # Download specific court
            pdf_path = scraper.download_court_cause_list(
                state_code, district_code, court_complex_code, court_code, date_str
            )
        
        if pdf_path:
            return jsonify({
                'success': True, 
                'message': 'Cause list downloaded successfully',
                'file_path': pdf_path
            })
        else:
            return jsonify({'success': False, 'error': 'Failed to download cause list'})
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/download_file/<filename>')
def download_file(filename):
    """Serve downloaded PDF files"""
    downloads_dir = os.path.join(os.path.dirname(__file__), 'downloads')
    file_path = os.path.join(downloads_dir, filename)
    
    if os.path.exists(file_path):
        return send_file(file_path, as_attachment=True)
    else:
        return jsonify({'success': False, 'error': 'File not found'})

@app.route('/check_case', methods=['POST'])
def check_case():
    """Check if case is listed today or tomorrow"""
    try:
        data = request.json
        cnr = data.get('cnr')
        case_type = data.get('case_type')
        case_number = data.get('case_number')
        case_year = data.get('case_year')
        
        result = scraper.check_case_listing(cnr, case_type, case_number, case_year)
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

if __name__ == '__main__':
    # Create downloads directory if it doesn't exist
    downloads_dir = os.path.join(os.path.dirname(__file__), 'downloads')
    os.makedirs(downloads_dir, exist_ok=True)
    
    app.run(debug=True, host='0.0.0.0', port=5000)
