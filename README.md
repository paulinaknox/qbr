# QBR - Quarterly Business Review Slides Generator

Generate professional Google Slides presentations for Quarterly Business Reviews.

## Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up Google Cloud credentials:**
   - Go to [Google Cloud Console](https://console.cloud.google.com/)
   - Create a project and enable the Google Slides API and Google Drive API
   - Create OAuth 2.0 credentials (Desktop application)
   - Download the credentials file as `credentials.json` into the project root

3. **Run the generator:**
   ```bash
   # Generate with sample data
   python -m qbr.main

   # Generate from a JSON data file
   python -m qbr.main --data path/to/qbr_data.json
   ```

## Data Format

See `sample_data.json` for the expected input format. Key sections:

- **Company info** - name, quarter, year
- **Executive summary** - high-level overview
- **Financial metrics** - revenue, costs, margins
- **KPIs** - key performance indicators with targets and actuals
- **Highlights & challenges** - notable wins and issues
- **Goals** - next quarter objectives

## Project Structure

```
qbr/
├── auth.py          # Google API authentication
├── models.py        # QBR data models
├── slides.py        # Slide generation logic
├── main.py          # CLI entry point
sample_data.json     # Example QBR data
```
