# ⚡ Quick Start Guide

Get LlamaIndex Server Enterprise running in **5 minutes**!

---

## 🎯 Prerequisites (2 minutes)

1. **Google Cloud Account** → [console.cloud.google.com](https://console.cloud.google.com)
2. **Dokploy VPS** → `https://dokploy.qub3.uk`
3. **GitHub Account** (optional)

---

## 🚀 Step-by-Step (3 minutes)

### 1. Get Google Credentials (1 min)
```bash
1. Create project in Google Cloud
2. Enable "Google Drive API" & "Google Sheets API"
3. Create Service Account → Download JSON key
4. Share Drive folder with service account email
5. Copy Folder ID from Drive URL
```

### 2. Push to GitHub (1 min)
```bash
cd llamaindex-server-enterprise
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/YOUR_USERNAME/llamaindex-server-enterprise.git
git push -u origin main
```

### 3. Deploy on Dokploy (1 min)
```
1. Dokploy → Create Application
2. Source: GitHub (select repo)
3. Branch: main
4. Build: Dockerfile
5. Path: ./llamaindex-server/Dockerfile
6. Context: ./llamaindex-server
```

### 4. Configure (30 seconds)
```env
Environment Variables:
GOOGLE_APPLICATION_CREDENTIALS=/app/credentials.json
FOLDER_ID=your_folder_id
SPREADSHEET_IDS=sheet1,sheet2

Volumes:
/index → llamaindex_data

Domains:
llamaindex.yourdomain.com → Port 8000 → HTTPS ✓
```

### 5. Deploy & Test (30 seconds)
```bash
# Click "Deploy" in Dokploy

# Wait 2-5 minutes, then test:
curl https://llamaindex.yourdomain.com/health

# Trigger initial index:
curl -X POST https://llamaindex.yourdomain.com/reindex
```

---

## ✅ Done!

Your server is ready at: `https://llamaindex.yourdomain.com`

### Next Steps:
- **Query documents**: `POST /query`
- **List files**: `GET /drive-files`
- **Integrate OpenWebUI**: Import `openwebui-tools/unified_context_tool.json`

---

## 📖 Need More Help?

- **Full Guide**: See [README.md](README.md)
- **Deployment**: See [DEPLOYMENT.md](DEPLOYMENT.md)
- **Troubleshooting**: See [README.md#troubleshooting](README.md#troubleshooting)

---

**🎉 You're all set! Start indexing your documents now!**
