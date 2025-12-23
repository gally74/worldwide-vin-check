#!/usr/bin/env python3
"""
History Aggregator Module
Merges and organizes vehicle history from multiple sources
"""

from typing import List, Dict, Any
from datetime import datetime
import re

class HistoryAggregator:
    """Aggregates and organizes vehicle history from multiple sources"""
    
    def __init__(self):
        self.history_types = {
            'manufacturing': 'Manufacturing',
            'service': 'Service Record',
            'registration': 'Registration',
            'accident': 'Accident/Damage',
            'theft': 'Theft Report',
            'ownership': 'Ownership Transfer',
            'inspection': 'Inspection',
            'other': 'Other Event'
        }
    
    def aggregate(self, history_list: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Aggregate history from multiple sources, deduplicate, and sort
        """
        if not history_list:
            return []
        
        # Normalize dates and deduplicate
        normalized = []
        seen = set()
        
        for entry in history_list:
            # Normalize date
            normalized_date = self._normalize_date(entry.get('date', ''))
            entry['normalized_date'] = normalized_date
            entry['sort_date'] = self._parse_sort_date(normalized_date)
            
            # Create deduplication key
            dedup_key = (
                entry.get('type', ''),
                normalized_date,
                entry.get('description', '')[:50],
                entry.get('location', '')
            )
            
            if dedup_key not in seen:
                seen.add(dedup_key)
                normalized.append(entry)
        
        # Sort by date (most recent first, then oldest)
        normalized.sort(key=lambda x: (
            x['sort_date'] if x['sort_date'] else datetime.max,
            x.get('description', '')
        ), reverse=True)
        
        # Add display labels
        for entry in normalized:
            entry['type_label'] = self.history_types.get(
                entry.get('type', 'other'),
                'Other Event'
            )
        
        return normalized
    
    def _normalize_date(self, date_str: str) -> str:
        """Normalize date string to YYYY-MM-DD format"""
        if not date_str or date_str == 'Unknown':
            return 'Unknown'
        
        # Try to extract year
        year_match = re.search(r'\b(19|20)\d{2}\b', str(date_str))
        if year_match:
            year = year_match.group()
            # If it's just a year, add month and day
            if len(date_str) == 4 or date_str == year:
                return f"{year}-01-01"
            # Try to parse full date
            try:
                # Common formats
                for fmt in ['%Y-%m-%d', '%d/%m/%Y', '%m/%d/%Y', '%Y-%m-%d %H:%M:%S']:
                    try:
                        dt = datetime.strptime(date_str, fmt)
                        return dt.strftime('%Y-%m-%d')
                    except:
                        continue
            except:
                pass
            return f"{year}-01-01"
        
        return date_str
    
    def _parse_sort_date(self, date_str: str) -> datetime:
        """Parse date string to datetime object for sorting"""
        if not date_str or date_str == 'Unknown':
            return datetime.min
        
        try:
            # Try YYYY-MM-DD format
            if len(date_str) >= 10:
                return datetime.strptime(date_str[:10], '%Y-%m-%d')
            # Try just year
            if len(date_str) == 4:
                return datetime.strptime(date_str, '%Y')
        except:
            pass
        
        return datetime.min
    
    def filter_by_type(self, history: List[Dict[str, Any]], 
                      history_type: str) -> List[Dict[str, Any]]:
        """Filter history by type"""
        if not history_type or history_type == 'all':
            return history
        return [h for h in history if h.get('type') == history_type]
    
    def filter_by_country(self, history: List[Dict[str, Any]], 
                         country: str) -> List[Dict[str, Any]]:
        """Filter history by country"""
        if not country:
            return history
        return [h for h in history if h.get('country', '').lower() == country.lower()]
    
    def get_countries(self, history: List[Dict[str, Any]]) -> List[str]:
        """Get list of unique countries from history"""
        countries = set()
        for entry in history:
            country = entry.get('country', '')
            if country:
                countries.add(country)
        return sorted(list(countries))
    
    def get_timeline_summary(self, history: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Get summary statistics of history"""
        if not history:
            return {
                'total_events': 0,
                'countries': [],
                'date_range': None,
                'event_types': {}
            }
        
        countries = self.get_countries(history)
        event_types = {}
        
        for entry in history:
            event_type = entry.get('type', 'other')
            event_types[event_type] = event_types.get(event_type, 0) + 1
        
        # Get date range
        dates = [h.get('normalized_date', '') for h in history if h.get('normalized_date') != 'Unknown']
        date_range = None
        if dates:
            valid_dates = [d for d in dates if d and d != 'Unknown']
            if valid_dates:
                date_range = {
                    'earliest': min(valid_dates),
                    'latest': max(valid_dates)
                }
        
        return {
            'total_events': len(history),
            'countries': countries,
            'date_range': date_range,
            'event_types': event_types
        }

