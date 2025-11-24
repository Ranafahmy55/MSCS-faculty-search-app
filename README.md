# Faculty Search App

This web application scrapes faculty information from the UIC MSCS website and makes it searchable through a clean, user-friendly Flask interface. It automatically extracts each faculty member’s name, email, office hours, and teaching schedule, storing the data in a structured JSON file for fast lookups.

## Features

### Live Web Scraping & Structured Data
- Scrapes the official UIC MSCS faculty website  
- Extracts name, email, office hours, and detailed teaching schedule items  
- Parses days of the week (M, T, W, R, F) and start/end times  
- Saves all data in `Faculty_info.json` as structured objects

### Email Search
- Users enter part of an email address  
- Displays matching faculty members along with:  
  - Name  
  - Email  
  - Office hours  

### Time + Day Search
- Users enter a time (e.g., `10`, `5:30`)  
- Select a day of the week and AM/PM  
- App converts 12-hour time to 24-hour format  
- Returns faculty teaching at that day and time, showing:  
  - Name  
  - Course  
  - Start and end time  
  - Email  

### Error Handling
- Clear error messages for invalid or incomplete inputs  
- Friendly “No results” messages instead of raw errors  

## Tech Stack
- **Python** (BeautifulSoup, urllib3, Flask)  
- **HTML/CSS** (Jinja templates, custom styling)  
- **JSON** (structured faculty dataset)  
- **html5lib** for parsing complex HTML  
- **Virtual environment** recommended for local runs

## Project Structure

\`\`\`text
Faculty-search-app/
│
├── app.py
├── Faculty_info.json          # auto-generated on startup
├── requirements.txt
│
├── templates/
│   ├── Final.html
│   ├── emails.html
│   ├── error.html
│   ├── teaching.html
│   └── more_info.html
│
└── static/
    └── css/
        └── style.css
\`\`\`

## How to Run

1. (Optional) Create and activate a virtual environment  

2. Install dependencies:

\`\`\`bash
pip install -r requirements.txt
\`\`\`

3. Run the app:

\`\`\`bash
python app.py
\`\`\`

4. Open the URL shown in the terminal (e.g., `http://127.0.0.1:81`) in your browser.
