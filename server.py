#!/usr/bin/env python3
"""
VIN Check Backend Server - Worldwide Search
Provides API endpoints to lookup vehicle information using multiple VIN decoder APIs
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
import os
from vin_sources import VINLookupManager
from history_aggregator import HistoryAggregator

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Initialize VIN lookup manager with optional API keys from environment
api_keys = {}
if os.getenv('VINDECODERZ_API_KEY'):
    api_keys['vindecoderz'] = os.getenv('VINDECODERZ_API_KEY')

vin_manager = VINLookupManager(api_keys=api_keys if api_keys else None)
history_aggregator = HistoryAggregator()

@app.route('/api/lookup/<vin>', methods=['GET'])
def lookup_vin(vin):
    """
    Lookup vehicle information by VIN number
    Checks multiple VIN decoder APIs worldwide and combines results
    """
    if not vin or len(vin) != 17:
        return jsonify({'error': 'Invalid VIN. Must be 17 characters.'}), 400
    
    vin = vin.upper()
    
    try:
        # Lookup from all sources in parallel
        lookup_results = vin_manager.lookup_parallel(vin)
        
        # Aggregate results
        aggregated = vin_manager.aggregate_results(vin, lookup_results)
        
        # Process and aggregate history
        aggregated_history = history_aggregator.aggregate(aggregated.get('history', []))
        
        # Get additional info from NHTSA if available
        additional_info = {}
        if 'NHTSA' in lookup_results and lookup_results['NHTSA'].get('success'):
            nhtsa_data = lookup_results['NHTSA']['data']
            additional_info = extract_additional_info(nhtsa_data)
        
        # Get history summary
        history_summary = history_aggregator.get_timeline_summary(aggregated_history)
        
        # Build final result
        result = {
            'vin': vin,
            'specs': aggregated.get('specs', {}),
            'history': aggregated_history,
            'history_summary': history_summary,
            'additional': additional_info,
            'sources': aggregated.get('sources', []),
            'regions_searched': list(set([h.get('country', '') for h in aggregated_history if h.get('country')]))
        }
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': f'Error looking up VIN: {str(e)}'}), 500

def extract_additional_info(data):
    """Extract additional useful information from NHTSA data"""
    info = {}
    
    # Safety and compliance info
    if data.get('GVWR'):
        info['GrossVehicleWeightRating'] = data.get('GVWR')
    
    if data.get('TPMS'):
        info['TPMS'] = data.get('TPMS')
    
    if data.get('SeatBeltsAll'):
        info['SeatBelts'] = data.get('SeatBeltsAll')
    
    # Additional specs
    if data.get('WheelBaseType'):
        info['WheelBase'] = data.get('WheelBaseType')
    
    if data.get('OtherEngineInfo'):
        info['EngineInfo'] = data.get('OtherEngineInfo')
    
    # Filter out empty or "Not Provided" values
    info = {k: v for k, v in info.items() if v and v != 'Not Provided' and v != 'Not Applicable'}
    
    return info

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'ok', 'service': 'VIN Check API'})

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    print("Starting VIN Check API server...")
    print("Server running on http://localhost:5000")
    print("API endpoint: http://localhost:5000/api/lookup/<VIN>")
    app.run(debug=True, port=5000)

