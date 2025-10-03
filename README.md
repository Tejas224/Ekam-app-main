# nlp-query-engine

## Overview
The NLP Query Engine is a system designed to facilitate natural language queries against a database and document ingestion for processing. It leverages FastAPI for the backend and React for the frontend, providing a seamless interface for users to interact with their data.

## Project Structure
```
nlp-query-engine/
├── backend/
│   ├── app/
│   │   ├── main.py                # Entry point for the FastAPI application
│   │   ├── db.py                  # Database connection logic
│   │   ├── models.py               # SQLAlchemy models (to be defined)
│   │   └── services/
│   │       ├── schema_discovery.py # Analyzes database schema and maps queries
│   │       ├── document_processor.py # Handles document ingestion and processing
│   │       ├── query_engine.py     # Processes user queries and generates SQL
│   │       └── cache.py            # Implements in-memory caching for query results
│   └── requirements.txt            # Python dependencies for the backend
├── frontend/
│   ├── package.json                # Configuration for the React application
│   ├── public/
│   │   └── index.html              # Main HTML file for the React app
│   └── src/
│       ├── App.js                  # Main component of the React application
│       └── components/
│           ├── DatabaseConnector.js # Component for connecting to the database
│           ├── DocumentUploader.js  # Component for uploading documents
│           ├── QueryPanel.js        # Component for submitting queries
│           └── ResultsView.js       # Component for displaying query results
├── docker-compose.yml               # Docker configuration for PostgreSQL
└── README.md                        # Project documentation
```

## Prerequisites
- Python 3.8+ (3.10 recommended)
- Node 16+ and npm/yarn
- Docker & docker-compose (optional, used for PostgreSQL)

## Setup Instructions
1. **Clone the repository**:
   ```
   git clone <repository-url>
   cd nlp-query-engine
   ```

2. **Backend Setup**:
   - Navigate to the backend directory:
     ```
     cd backend/app
     ```
   - Create and activate a Python virtual environment:
     ```
     python -m venv .venv
     source .venv/bin/activate   # mac/linux
     .venv\Scripts\activate      # windows
     ```
   - Install the required Python packages:
     ```
     pip install -r requirements.txt
     ```

3. **Frontend Setup**:
   - Navigate to the frontend directory:
     ```
     cd ../frontend
     ```
   - Install the required Node packages:
     ```
     npm install
     ```

4. **Docker Setup (optional)**:
   - Start PostgreSQL using Docker:
     ```
     docker-compose up -d
     ```

5. **Run the Backend**:
   - Start the FastAPI application:
     ```
     uvicorn main:app --reload --port 8000
     ```

6. **Run the Frontend**:
   - Start the React application:
     ```
     npm start
     ```

## Usage
- Connect to the database using the provided connection string.
- Upload documents for processing.
- Execute natural language queries against the database and uploaded documents.

## Notes for Improvements
- Consider integrating a more sophisticated natural language to SQL mapping using LLMs.
- Enhance document processing with more advanced chunking techniques.
- Implement security measures such as authentication and role-based access control.

## Troubleshooting
- If you encounter issues with FAISS installation, try:
  ```
  pip install faiss-cpu
  ```
- For slow initial runs of sentence-transformers, allow time for model downloads.

## Contributions
Contributions are welcome! Please submit a pull request or open an issue for any enhancements or bug fixes.# Ekam-app-task
