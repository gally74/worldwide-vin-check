#!/usr/bin/env python3
"""
VIN Lookup Sources Module
Handles multiple VIN decoder API integrations for worldwide vehicle searches
"""

import requests
import json
from datetime import datetime
from typing import Dict, List, Optional, Any
import concurrent.futures
import time

# API Endpoints
NHTSA_BASE_URL = "https://vpic.nhtsa.dot.gov/api/vehicles/decodevinvaluesextended"
VINDECODERZ_BASE_URL = "https://vindecoderz.com/api/v2"

class VINSource:
    """Base class for VIN lookup sources"""
    
    def __init__(self, name: str):
        self.name = name
        self.timeout = 10
    
    def lookup(self, vin: str) -> Dict[str, Any]:
        """Perform VIN lookup - to be implemented by subclasses"""
        raise NotImplementedError
    
    def is_available(self) -> bool:
        """Check if source is available"""
        return True

class NHTSASource(VINSource):
    """NHTSA VIN Decoder (US-focused, free)"""
    
    def __init__(self):
        super().__init__("NHTSA")
    
    def lookup(self, vin: str) -> Dict[str, Any]:
        """Fetch data from NHTSA VIN decoder API"""
        try:
            url = f"{NHTSA_BASE_URL}/{vin}?format=json"
            response = requests.get(url, timeout=self.timeout)
            response.raise_for_status()
            data = response.json()
            
            if data.get('Results') and len(data['Results']) > 0:
                return {
                    'success': True,
                    'data': data['Results'][0],
                    'source': self.name
                }
            else:
                return {
                    'success': False,
                    'error': 'No data returned from NHTSA API',
                    'source': self.name
                }
                
        except requests.RequestException as e:
            return {
                'success': False,
                'error': f"NHTSA API request failed: {str(e)}",
                'source': self.name
            }
    
    def extract_specs(self, data: Dict) -> Dict[str, Any]:
        """Extract vehicle specifications from NHTSA data"""
        specs = {}
        
        field_mapping = {
            'Make': 'make',
            'Model': 'model',
            'ModelYear': 'year',
            'ManufacturerName': 'manufacturer',
            'PlantCountry': 'plant',
            'BodyClass': 'bodyClass',
            'EngineConfiguration': 'engine',
            'DisplacementL': 'displacement',
            'FuelTypePrimary': 'fuelType',
            'DriveType': 'driveType',
            'TransmissionStyle': 'transmission',
            'VIN': 'vin'
        }
        
        for nhtsa_key, our_key in field_mapping.items():
            value = data.get(nhtsa_key, '')
            if value and value != 'Not Applicable' and value != 'Not Provided':
                specs[our_key] = value
        
        # Try to get color
        color_fields = ['ExteriorColor', 'ExteriorSecondaryColor', 'BaseColor']
        for field in color_fields:
            if data.get(field) and data.get(field) not in ['Not Applicable', 'Not Provided']:
                specs['color'] = data.get(field)
                break
        
        return specs
    
    def extract_history(self, data: Dict) -> List[Dict[str, Any]]:
        """Extract historical information from NHTSA data"""
        history = []
        
        if data.get('ModelYear'):
            history.append({
                'date': f"{data.get('ModelYear')}-01-01",
                'type': 'manufacturing',
                'description': f"Model Year {data.get('ModelYear')}",
                'location': data.get('PlantCity', ''),
                'country': data.get('PlantCountry', ''),
                'source': self.name,
                'details': {
                    'model_year': data.get('ModelYear'),
                    'plant_country': data.get('PlantCountry'),
                    'plant_city': data.get('PlantCity')
                }
            })
        
        if data.get('PlantCountry'):
            history.append({
                'date': data.get('ModelYear', 'Unknown'),
                'type': 'manufacturing',
                'description': f"Manufactured in {data.get('PlantCountry')}",
                'location': data.get('PlantCity', data.get('PlantCountry', '')),
                'country': data.get('PlantCountry', ''),
                'source': self.name,
                'details': {
                    'manufacturer': data.get('ManufacturerName', ''),
                    'plant': data.get('PlantCity', '')
                }
            })
        
        return history

class VINDecoderzSource(VINSource):
    """VINDecoderz API (International, may require API key)"""
    
    def __init__(self, api_key: Optional[str] = None):
        super().__init__("VINDecoderz")
        self.api_key = api_key
    
    def lookup(self, vin: str) -> Dict[str, Any]:
        """Fetch data from VINDecoderz API"""
        try:
            # Try free endpoint first (no API key required for basic lookup)
            url = f"https://vindecoderz.com/api/v2/{vin}"
            headers = {}
            if self.api_key:
                headers['X-API-Key'] = self.api_key
            
            response = requests.get(url, headers=headers, timeout=self.timeout)
            response.raise_for_status()
            data = response.json()
            
            if data.get('success') or data.get('specification'):
                return {
                    'success': True,
                    'data': data,
                    'source': self.name
                }
            else:
                return {
                    'success': False,
                    'error': 'No data returned from VINDecoderz API',
                    'source': self.name
                }
                
        except requests.RequestException as e:
            # Silently fail - this is an optional source
            return {
                'success': False,
                'error': f"VINDecoderz API unavailable: {str(e)}",
                'source': self.name
            }
    
    def extract_specs(self, data: Dict) -> Dict[str, Any]:
        """Extract vehicle specifications from VINDecoderz data"""
        specs = {}
        
        spec_data = data.get('specification', {}) or data.get('data', {})
        
        field_mapping = {
            'make': 'make',
            'model': 'model',
            'year': 'year',
            'manufacturer': 'manufacturer',
            'body_type': 'bodyClass',
            'engine': 'engine',
            'displacement': 'displacement',
            'fuel_type': 'fuelType',
            'drive_type': 'driveType',
            'transmission': 'transmission',
            'color': 'color'
        }
        
        for api_key, our_key in field_mapping.items():
            value = spec_data.get(api_key) or spec_data.get(api_key.title())
            if value and value not in ['N/A', 'Not Available', '']:
                specs[our_key] = str(value)
        
        return specs
    
    def extract_history(self, data: Dict) -> List[Dict[str, Any]]:
        """Extract historical information from VINDecoderz data"""
        history = []
        
        spec_data = data.get('specification', {}) or data.get('data', {})
        
        if spec_data.get('year'):
            history.append({
                'date': f"{spec_data.get('year')}-01-01",
                'type': 'manufacturing',
                'description': f"Model Year {spec_data.get('year')}",
                'location': spec_data.get('manufactured_in', ''),
                'country': spec_data.get('manufactured_in', ''),
                'source': self.name,
                'details': {
                    'model_year': spec_data.get('year'),
                    'manufacturer': spec_data.get('manufacturer', '')
                }
            })
        
        # Check for history records if available
        history_data = data.get('history', []) or data.get('records', [])
        for record in history_data:
            history.append({
                'date': record.get('date', ''),
                'type': record.get('type', 'service'),
                'description': record.get('description', record.get('event', '')),
                'location': record.get('location', ''),
                'country': record.get('country', ''),
                'source': self.name,
                'details': record
            })
        
        return history

class VINLookupManager:
    """Manages multiple VIN lookup sources"""
    
    def __init__(self, api_keys: Optional[Dict[str, str]] = None):
        self.sources = [
            NHTSASource(),
            VINDecoderzSource(api_key=api_keys.get('vindecoderz') if api_keys else None)
        ]
        self.api_keys = api_keys or {}
    
    def lookup_parallel(self, vin: str) -> Dict[str, Any]:
        """Lookup VIN from all sources in parallel"""
        results = {}
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=len(self.sources)) as executor:
            future_to_source = {
                executor.submit(source.lookup, vin): source 
                for source in self.sources
            }
            
            for future in concurrent.futures.as_completed(future_to_source):
                source = future_to_source[future]
                try:
                    result = future.result()
                    results[source.name] = result
                except Exception as e:
                    results[source.name] = {
                        'success': False,
                        'error': str(e),
                        'source': source.name
                    }
        
        return results
    
    def aggregate_results(self, vin: str, lookup_results: Dict[str, Any]) -> Dict[str, Any]:
        """Aggregate results from multiple sources"""
        all_specs = {}
        all_history = []
        sources_used = []
        
        for source_name, result in lookup_results.items():
            if not result.get('success'):
                continue
            
            sources_used.append(source_name)
            source_obj = next((s for s in self.sources if s.name == source_name), None)
            
            if not source_obj:
                continue
            
            data = result.get('data', {})
            
            # Extract specs
            if hasattr(source_obj, 'extract_specs'):
                specs = source_obj.extract_specs(data)
                # Merge specs (later sources override earlier ones)
                all_specs.update(specs)
            
            # Extract history
            if hasattr(source_obj, 'extract_history'):
                history = source_obj.extract_history(data)
                all_history.extend(history)
        
        return {
            'vin': vin,
            'specs': all_specs,
            'history': all_history,
            'sources': sources_used
        }

