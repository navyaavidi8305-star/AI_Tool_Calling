# AI Tool Calling Platform

An interactive tool-calling application that allows users to manually execute different tools, search the web, and retrieve information directly from a Supabase database through a user-friendly interface.

## Overview

The AI Tool Calling Platform is designed to demonstrate how different tools can be integrated into a single application.

Users can select and execute tools manually through an interactive Streamlit dashboard. The application connects to a FastAPI backend, which handles requests and communicates with external services and the database.

The platform currently supports:
- Web Search using Tavily.
- Database queries using Supabase.
- Restaurant search based on location and user-selected filters.
- Dynamic database table exploration.
- Search history and execution results.

**Important:** Tools are selected and executed manually by the user. The application does not autonomously select tools.

## Features

### 1. Interactive Dashboard
- Simple and user-friendly interface.
- Separate Web Search and Database Tool options.
- Popup dialogs for tool execution.

### 2. Web Search Tool
- Search the internet using Tavily.
- Enter custom search queries.
- Retrieve relevant search results.
- View result descriptions and website links.

### 3. Database Tool
- Connect to a Supabase PostgreSQL database.
- Search restaurants using a location or address.
- Convert location names into geographical coordinates.
- Filter restaurants by:
  - Search radius.
  - Minimum rating.
  - Minimum review count.
- Display matching restaurant information.

### 4. Dynamic Database Explorer
- Retrieve table names directly from Supabase.
- Display database tables dynamically.
- Hover over a table name to view its columns and data types.
- Avoid hardcoding table names and column information in the frontend.

### 5. Search History
- Track previously executed tool operations.
- View search queries and their results.

## Technology Stack

**Frontend**
- Python
- Streamlit
- HTML
- CSS

**Backend**
- Python
- FastAPI
- Uvicorn

**Database**
- Supabase
- PostgreSQL
- PostGIS

**External Services**
- Tavily Search API
- OpenStreetMap Nominatim Geocoding Service

## Project Structure

```text
Tool_Calling/
│
├── frontend/
│   ├── app.py
│   └── requirements.txt
│
├── backend/
│   ├── main.py
│   ├── requirements.txt
│   │
│   ├── tools/
│   │   └── web_search_tool.py
│   │
│   └── database/
│       └── supabase_client.py
│
└── .env
```

## Application Workflow

```text
              User
                |
                v
       Streamlit Frontend
                |
         Select a Tool
                |
        +-------+-------+
        |               |
        v               v
    Web Search      Database Tool
        |               |
        v               v
    FastAPI          FastAPI
        |               |
        v               v
   Tavily API       Supabase
        |               |
        v               v
  Search Results   Database Results
        |               |
        +-------+-------+
                |
                v
        Display Results
```

## Installation and Setup

### Prerequisites

Install the following:
- Python 3.10 or above
- pip
- Git
- Supabase account
- Tavily API key

### 1. Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd Tool_Calling
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

### 3. Install Backend Dependencies

```powershell
cd backend
pip install -r requirements.txt
```

### 4. Install Frontend Dependencies

Open another terminal:

```powershell
cd frontend
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file in the project root directory.

```env
BACKEND_URL=http://127.0.0.1:8000

SUPABASE_URL=your_supabase_project_url
SUPABASE_KEY=your_supabase_key

TAVILY_API_KEY=your_tavily_api_key
```

Replace the placeholders with your own credentials.

**Security:** Never upload your `.env` file or expose API keys in GitHub.

### 6. Start the Backend

```powershell
cd backend
python -m uvicorn main:app --reload --port 8000
```

Backend URL:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

### 7. Start the Frontend

Open another terminal:

```powershell
cd frontend
streamlit run app.py
```

The application will open in your browser.

## Database Configuration

The application uses Supabase PostgreSQL to store and retrieve restaurant information.

The restaurant table contains fields such as:

| Column | Description |
|---|---|
| id | Unique restaurant identifier |
| name | Restaurant name |
| cuisine | Cuisine category |
| rating | Customer rating |
| review_count | Number of reviews |
| price_range | Restaurant price range |
| location | Geographical location |

PostGIS is used for geographical queries and distance-based restaurant searches.

The application also retrieves database table and column metadata dynamically through a database schema function.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Backend welcome endpoint |
| GET | `/api/health` | Check backend health |
| POST | `/api/web-search` | Execute web search |
| POST | `/api/geocode` | Convert location into coordinates |
| POST | `/api/database-call` | Retrieve nearby restaurants |
| GET | `/api/database-schema` | Retrieve database tables and columns |

## Future Enhancements

- Support additional database tools.
- Add more external API integrations.
- Introduce advanced database filtering.
- Add authentication and user management.
- Improve search history management.
- Support additional geographical search features.
- Add visual analytics and interactive reports.

## Learning Outcomes

This project demonstrates practical implementation of:

- Manual tool execution.
- REST API integration.
- Frontend and backend communication.
- Database connectivity.
- Dynamic database schema retrieval.
- Geospatial queries using PostGIS.
- External API integration.
- Environment variable management.


## 🚀 Live Deployment

### Frontend Application
[AI Tool Calling – Live App](https://aitoolcallin-55hp4fgstn9c6q75ycfpfy.streamlit.app/)

### Backend API
[AI Tool Calling – Render](https://ai-tool-calling-1.onrender.com)

### API Documentation
[Swagger UI](https://ai-tool-calling-1.onrender.com/docs)

### Health Check
[Backend Health Check](https://ai-tool-calling-1.onrender.com/api/health)


## License

This project is developed for educational and learning purposes.

---

**Developed by Avidi Venkata Narasamma**