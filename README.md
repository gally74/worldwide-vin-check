# VIN Check - Worldwide Vehicle Tracking Tool

A comprehensive web application to track and verify vehicle information using VIN (Vehicle Identification Number) lookups worldwide. This tool helps you gather vehicle specifications, manufacturing details, and comprehensive historical records from multiple international sources that can assist in tracking down potentially cloned or stolen vehicles.

## Features

- **Worldwide VIN Lookup**: Enter a 17-character VIN to retrieve vehicle information from multiple international sources
- **Multiple Data Sources**: 
  - NHTSA (US National Highway Traffic Safety Administration) - Free
  - VINDecoderz (International) - Free tier available
  - Parallel API queries for faster results
- **Comprehensive Vehicle Specifications**: Displays make, model, year, engine, transmission, color, and more
- **Detailed History Timeline**: 
  - Manufacturing records with dates and locations
  - Service history (when available)
  - Registration changes across countries
  - Accident/damage records (when available)
  - Theft reports (when available)
  - Ownership transfers
- **Interactive Timeline Visualization**: Chronological view of all vehicle events
- **Advanced Filtering**: Filter history by event type (manufacturing, service, registration, etc.) and country
- **History Summary**: Quick overview of total events, countries, and date ranges
- **Search History**: Tracks your previous searches locally
- **Enhanced Export**: Download comprehensive reports with full chronological history timeline

## Prerequisites

- Python 3.7 or higher
- pip (Python package manager)

## Installation

1. Clone or download this project

2. Install Python dependencies:
```bash
pip install -r requirements.txt
```

## Running the Application

1. **Start the backend server**:
```bash
python server.py
```
The server will start on `http://localhost:5000`

2. **Open the frontend**:
   - Open `index.html` in your web browser
   - Or use a local web server (e.g., `python -m http.server 8000` and navigate to `http://localhost:8000`)

3. **Use the application**:
   - Enter a 17-character VIN number in the input field (e.g., `WBS8M920805K97085`)
   - Click "Search" to retrieve vehicle information from multiple sources
   - View comprehensive specifications, detailed history timeline, and additional information
   - Use filters to view specific event types or countries
   - Export comprehensive reports with full history timeline

## API Endpoints

- `GET /api/lookup/<VIN>` - Lookup vehicle by VIN number
- `GET /api/health` - Health check endpoint

## Data Sources

Currently integrated:
- **NHTSA VIN Decoder API**: Free, public API providing vehicle specifications and manufacturing information (US-focused but works for many international vehicles)
- **VINDecoderz API**: International VIN decoder with support for vehicles worldwide (free tier available, optional API key for enhanced features)

### Optional API Keys

For enhanced features, you can optionally set API keys as environment variables:

```bash
export VINDECODERZ_API_KEY=your_api_key_here
```

Then start the server:
```bash
python server.py
```

The application will work without API keys using free tiers, but some features may be limited.

## Notes

- VIN numbers must be exactly 17 characters
- All searches query multiple APIs in parallel for faster results
- No data is stored on the server; all processing is done in real-time
- Search history is stored locally in your browser
- History is aggregated from multiple sources and deduplicated automatically
- Results are for informational purposes only
- Some VINs may have limited history depending on available data sources
- International VINs may return more complete results than US-only lookups

## Troubleshooting

**Backend won't start:**
- Make sure Python 3.7+ is installed
- Install dependencies: `pip install -r requirements.txt`
- Check if port 5000 is available

**No results returned:**
- Verify the VIN is correct (17 characters)
- Check your internet connection
- Ensure the backend server is running
- Some VINs may not be in the database

**CORS errors:**
- Make sure you're accessing the HTML file through a web server, not directly (file://)
- The backend includes CORS headers, but browsers may block file:// protocol requests

## License

This tool is provided for informational purposes. Use responsibly and in accordance with applicable laws and regulations.

