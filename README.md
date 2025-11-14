# 🚀 LlamaIndex Server Enterprise

> **Professional microservice for document indexing** with Google Drive, Google Sheets, and LlamaIndex integration. Optimized for VPS deployment with Dokploy.

---

## 📋 Table of Contents
- [Features](#features)
- [Architecture](#architecture)
- [Quick Start](#quick-start)
- [Google Cloud Setup](#google-cloud-setup)
- [Dokploy Deployment](#dokploy-deployment)
- [Usage](#usage)
- [OpenWebUI Integration](#openwebui-integration)
- [API Documentation](#api-documentation)
- [Scripts](#scripts)
- [Troubleshooting](#troubleshooting)

---

## ✨ Features

### 📁 Multi-Source Document Indexing
- **Google Drive**: Automatic file synchronization from configured folder
- **Google Sheets**: Direct spreadsheet ingestion via API
- **Local Files**: Support for files in `/index` volume
- **Supported Formats**: PDF, DOCX, XLSX, CSV, TXT, Google Sheets

### 🤖 Powered by LlamaIndex
- Advanced vector indexing
- Semantic search capabilities
- Context-aware querying
- Source attribution

### 🔌 RESTful API
- **FastAPI** framework
- OpenAPI documentation
- Type-safe endpoints
- Error handling

### 🐳 Docker-Ready
- Containerized deployment
- Volume persistence
- Health checks
- Auto-restart

---

## 🏗️ Architecture

```
┌──────────────────────────────────────────────────┐
│              LlamaIndex Server                   │
│  ┌──────────────────────────────────────────┐   │
│  │  FastAPI (Port 8000)                     │   │
│  │  ├─ POST /query                          │   │
│  │  ├─ POST /reindex                        │   │
│  │  ├─ GET  /drive-files                    │   │
│  │  └─ GET  /sheet/{id}                     │   │
│  └──────────────────────────────────────────┘   │
│                      │                           │
│         ┌────────────┼────────────┐             │
│         │            │            │             │
│    ┌────▼───┐  ┌────▼───┐  ┌────▼───┐         │
│    │ Google │  │ Google │  │ Local  │         │
│    │ Drive  │  │ Sheets │  │ Files  │         │
│    │  API   │  │  API   │  │/index  │         │
│    └────────┘  └────────┘  └────────┘         │
│                      │                           │
│              ┌───────▼────────┐                 │
│              │ LlamaIndex     │                 │
│              │ VectorStore    │                 │
│              └────────────────┘                 │
└──────────────────────────────────────────────────┘
```

---

## ⚡ Quick Start

### Prerequisites
- Docker & Docker Compose
- Google Cloud Project with APIs enabled
- Service account credentials

### 1. Clone Repository
```bash
git clone <your-repo-url> llamaindex-server-enterprise
cd llamaindex-server-enterprise
```

### 2. Configure Google Credentials
Place your `credentials.json` in the project root:
```bash
cp /path/to/credentials.json ./credentials.json
```

### 3. Set Environment Variables
Create `.env` file:
```bash
FOLDER_ID=your_google_drive_folder_id
SPREADSHEET_IDS=sheet1_id,sheet2_id,sheet3_id
```

### 4. Start the Server
```bash
docker-compose up -d
```

### 5. Verify Installation
```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "index_loaded": true,
  "version": "1.0.0"
}
```

---

## 🔐 Google Cloud Setup

### Step 1: Create Google Cloud Project
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project
3. Note your Project ID

### Step 2: Enable APIs
Enable these APIs in your project:
- **Google Drive API**
- **Google Sheets API**

```bash
gcloud services enable drive.googleapis.com
gcloud services enable sheets.googleapis.com
```

### Step 3: Create Service Account
1. Navigate to **IAM & Admin** → **Service Accounts**
2. Click **Create Service Account**
3. Name: `llamaindex-server`
4. Click **Create and Continue**

### Step 4: Grant Permissions
For the service account, grant:
- **Google Drive**: Viewer role
- **Google Sheets**: Viewer role

### Step 5: Generate Key
1. Click on your service account
2. Go to **Keys** tab
3. Click **Add Key** → **Create New Key**
4. Choose **JSON** format
5. Save as `credentials.json`

### Step 6: Share Drive Folder
1. Open Google Drive
2. Right-click on folder → **Share**
3. Add service account email: `llamaindex-server@your-project.iam.gserviceaccount.com`
4. Give **Viewer** permission
5. Copy folder ID from URL: `https://drive.google.com/drive/folders/YOUR_FOLDER_ID`

### Step 7: Share Google Sheets
Repeat for each spreadsheet:
1. Open sheet → **Share**
2. Add service account email
3. Give **Viewer** permission
4. Copy spreadsheet ID from URL

---

## 🚢 Dokploy Deployment

### Method 1: Docker Image (Recommended)

#### 1. Build and Push to Registry
```bash
# Build image
docker build -t your-registry/llamaindex-server:latest ./llamaindex-server

# Push to registry
docker push your-registry/llamaindex-server:latest
```

#### 2. Create Application in Dokploy
1. Go to Dokploy Dashboard
2. Create new Application
3. **Source Type**: Docker
4. **Docker Image**: `your-registry/llamaindex-server:latest`
5. **Port**: `8000`

#### 3. Configure Environment Variables
```
GOOGLE_APPLICATION_CREDENTIALS=/app/credentials.json
FOLDER_ID=your_drive_folder_id
SPREADSHEET_IDS=sheet1,sheet2,sheet3
```

#### 4. Mount Volumes
- **Volume Name**: `llamaindex_data`
- **Mount Path**: `/index`
- **Credentials**: Upload `credentials.json` to `/app/credentials.json`

#### 5. Configure Domain
- **Host**: `llamaindex.yourdomain.com`
- **HTTPS**: Enabled (Let's Encrypt)
- **Port**: `8000`

### Method 2: GitHub Repository

#### 1. Push to GitHub
```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/yourusername/llamaindex-server-enterprise.git
git push -u origin main
```

#### 2. Connect to Dokploy
1. Create Application in Dokploy
2. **Source Type**: GitHub
3. **Repository**: Select your repo
4. **Branch**: `main`
5. **Build Type**: Dockerfile
6. **Dockerfile Path**: `./llamaindex-server/Dockerfile`
7. **Context Path**: `./llamaindex-server`

#### 3. Configure and Deploy
Same environment variables and volumes as Method 1.

---

## 📖 Usage

### Query Documents
```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is the total revenue in Q4?",
    "top_k": 5
  }'
```

### List Drive Files
```bash
curl http://localhost:8000/drive-files
```

### Get Sheet Data
```bash
curl http://localhost:8000/sheet/YOUR_SPREADSHEET_ID
```

### Trigger Reindex
```bash
curl -X POST http://localhost:8000/reindex
```

### Check Status
```bash
curl http://localhost:8000/status
```

---

## 🔧 OpenWebUI Integration

### Step 1: Import Tool
1. Open OpenWebUI
2. Go to **Tools** → **Import Tool**
3. Upload `openwebui-tools/unified_context_tool.json`

### Step 2: Configure Environment
Add to OpenWebUI environment:
```
LLAMAINDEX_SERVER_URL=http://llamaindex-server:8000
```

### Step 3: Test Integration
Use this prompt in OpenWebUI:
```
Query the documents: "What projects are currently active?"
```

### Step 4: Advanced Usage
See `openwebui-prompts/integration_prompt.txt` for detailed examples.

---

## 📚 API Documentation

### Endpoints

#### `POST /query`
Query the document index.

**Request:**
```json
{
  "query": "your question",
  "top_k": 5
}
```

**Response:**
```json
{
  "answer": "response text",
  "sources": ["file1.pdf", "sheet1"],
  "metadata": {"query": "...", "top_k": 5}
}
```

#### `GET /drive-files`
List files from Google Drive.

**Response:**
```json
{
  "success": true,
  "count": 10,
  "files": [
    {"id": "...", "name": "...", "mimeType": "..."}
  ]
}
```

#### `GET /sheet/{spreadsheet_id}`
Get data from Google Sheet.

**Response:**
```json
{
  "success": true,
  "spreadsheet_id": "...",
  "content": "formatted sheet data"
}
```

#### `POST /reindex`
Rebuild index from all sources.

**Response:**
```json
{
  "success": true,
  "message": "...",
  "documents_indexed": 25,
  "sources": {
    "drive": 10,
    "sheets": 5,
    "local": 10
  }
}
```

---

## 🛠️ Scripts

### test_query.py
Test querying the index:
```bash
python scripts/test_query.py "What is the revenue?"
```

### update_index.py
Trigger reindexing:
```bash
python scripts/update_index.py
```

### sync_drive_local.py
Sync Drive files locally:
```bash
python scripts/sync_drive_local.py
```

### scrape_api_docs.py
Scrape API documentation:
```bash
python scripts/scrape_api_docs.py https://api.example.com/docs api_docs.txt
```

---

## 🔍 Troubleshooting

### Server Not Starting
**Check logs:**
```bash
docker-compose logs -f llamaindex
```

**Common issues:**
- Missing `credentials.json`
- Invalid folder/sheet IDs
- API not enabled in Google Cloud

### No Results from Query
**Solution:**
1. Check if index is built: `curl http://localhost:8000/status`
2. Trigger reindex: `curl -X POST http://localhost:8000/reindex`
3. Verify documents are accessible

### Permission Denied (Google APIs)
**Solution:**
1. Verify service account has access to Drive folder
2. Verify service account has access to sheets
3. Check if APIs are enabled in Google Cloud

### Out of Memory
**Solution:**
Increase Docker memory limit in `docker-compose.yml`:
```yaml
services:
  llamaindex:
    deploy:
      resources:
        limits:
          memory: 4G
```

---

## 📊 Performance Tips

### For Large Document Sets
1. **Chunking**: Adjust `chunk_size` in `server.py`
2. **Batch Processing**: Process files in batches
3. **Resource Limits**: Set appropriate CPU/memory limits

### For Fast Queries
1. **Persistence**: Index is persisted to `/index/storage`
2. **Preloading**: Index loads on startup
3. **Top-K**: Use smaller `top_k` values

---

## 🤝 Contributing

We welcome contributions! Please:
1. Fork the repository
2. Create a feature branch
3. Submit a pull request

---

## 📄 License

MIT License - See LICENSE file for details

---

## 🆘 Support

- **Issues**: Open an issue on GitHub
- **Discussions**: Use GitHub Discussions
- **Email**: support@example.com

---

## 🎯 Roadmap

- [ ] Multi-language support
- [ ] Advanced filtering
- [ ] Real-time indexing
- [ ] Web interface
- [ ] Ollama integration
- [ ] Vector database options (Pinecone, Weaviate)

---

## 🙏 Acknowledgments

- **LlamaIndex**: For the amazing indexing framework
- **FastAPI**: For the excellent web framework
- **Google**: For Drive & Sheets APIs
- **Dokploy**: For deployment platform

---

**Built with ❤️ for Enterprise Document Intelligence**
