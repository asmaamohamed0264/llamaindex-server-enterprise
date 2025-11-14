# LlamaIndex Server

FastAPI microservice for document indexing with Google Drive & Sheets integration.

## 📁 Files

- **`server.py`**: Main FastAPI application
- **`requirements.txt`**: Python dependencies
- **`Dockerfile`**: Container configuration
- **`credentials.json`**: Google service account key (not included in repo)

## 🚀 Local Development

### Setup Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Run Server
```bash
uvicorn server:app --reload --host 0.0.0.0 --port 8000
```

### Access API Docs
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🐳 Docker Build

```bash
docker build -t llamaindex-server:latest .
docker run -p 8000:8000 \
  -v llamaindex_data:/index \
  -v ./credentials.json:/app/credentials.json \
  -e FOLDER_ID=your_folder_id \
  -e SPREADSHEET_IDS=sheet1,sheet2 \
  llamaindex-server:latest
```

## 🔧 Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `GOOGLE_APPLICATION_CREDENTIALS` | Path to credentials.json | Yes |
| `FOLDER_ID` | Google Drive folder ID | No |
| `SPREADSHEET_IDS` | Comma-separated sheet IDs | No |

## 📊 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| GET | `/status` | Server status |
| POST | `/query` | Query documents |
| POST | `/reindex` | Rebuild index |
| GET | `/drive-files` | List Drive files |
| GET | `/sheet/{id}` | Get sheet data |

## 🧪 Testing

```bash
# Health check
curl http://localhost:8000/health

# Query
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "test", "top_k": 5}'

# Reindex
curl -X POST http://localhost:8000/reindex
```

## 📝 Code Structure

```python
server.py
├── Google API Setup
│   ├── get_drive_service()
│   └── get_sheets_service()
├── Document Parsers
│   ├── parse_pdf()
│   ├── parse_docx()
│   ├── parse_xlsx()
│   ├── parse_csv()
│   └── parse_txt()
├── Google Drive Functions
│   ├── list_drive_files()
│   ├── download_drive_file()
│   └── process_drive_folder()
├── Google Sheets Functions
│   ├── fetch_sheet_data()
│   └── process_sheets()
├── Index Management
│   ├── build_index()
│   ├── load_index()
│   └── reindex_all()
└── FastAPI Endpoints
    ├── /health
    ├── /status
    ├── /query
    ├── /reindex
    ├── /drive-files
    └── /sheet/{id}
```

## 🔐 Security Notes

- Never commit `credentials.json` to git
- Use environment variables for sensitive data
- Rotate service account keys regularly
- Restrict service account permissions to minimum required

## 🐛 Debugging

Enable debug logging:
```python
logging.basicConfig(level=logging.DEBUG)
```

Check logs:
```bash
docker logs -f llamaindex-server
```

## 📦 Dependencies

- **FastAPI**: Web framework
- **LlamaIndex**: Document indexing
- **Google APIs**: Drive & Sheets
- **Pandas**: Data processing
- **PDFMiner**: PDF parsing
- **python-docx**: DOCX parsing

## 🔄 Updates

To update dependencies:
```bash
pip install --upgrade -r requirements.txt
pip freeze > requirements.txt
```

## 🚨 Common Issues

### Import Error
```bash
pip install --force-reinstall llama-index
```

### Memory Error
Increase Docker memory or reduce chunk_size in server.py

### API Rate Limit
Implement rate limiting or use exponential backoff

## 🎯 Performance

- **Cold start**: ~10-15 seconds
- **Query time**: ~1-3 seconds
- **Reindex**: ~1 minute per 100 documents
- **Memory**: ~1-2GB base + ~100MB per 1000 docs

## 📖 Further Reading

- [LlamaIndex Docs](https://docs.llamaindex.ai/)
- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [Google Drive API](https://developers.google.com/drive)
- [Google Sheets API](https://developers.google.com/sheets)
