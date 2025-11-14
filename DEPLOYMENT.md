# 🚀 Deployment Guide - Dokploy

Complete guide for deploying LlamaIndex Server Enterprise on Dokploy VPS.

---

## 📋 Pre-Deployment Checklist

- [ ] Google Cloud Project created
- [ ] Drive & Sheets APIs enabled
- [ ] Service account created with JSON key
- [ ] Drive folder shared with service account
- [ ] Sheets shared with service account
- [ ] Folder ID and Sheet IDs collected
- [ ] Dokploy instance running
- [ ] GitHub repository ready (if using GitHub method)

---

## 🎯 Deployment Method 1: Direct Docker Image (Recommended)

### Step 1: Prepare credentials.json
```bash
# On your local machine
cp /path/to/your/credentials.json ./credentials.json
```

### Step 2: Create Application in Dokploy
1. Login to Dokploy: `https://dokploy.qub3.uk`
2. Navigate to your project (`GPT` → `production`)
3. Click **"Create Application"**
4. Enter application details:
   - **Name**: `llamaindex-server`
   - **App Name**: `llamaindex-enterprise`
   - **Description**: `Document indexing microservice`

### Step 3: Configure Source
1. **Source Type**: Select **"Docker"**
2. **Docker Image**: `mintplexlabs/anythingllm:latest` (or your custom image)
3. **Registry**: Leave empty for Docker Hub

### Step 4: Environment Variables
Click **"Environment"** tab and add:
```env
GOOGLE_APPLICATION_CREDENTIALS=/app/credentials.json
FOLDER_ID=your_actual_folder_id
SPREADSHEET_IDS=sheet1_id,sheet2_id,sheet3_id
```

### Step 5: Volumes
Click **"Mounts"** tab:
1. **Add Volume**:
   - Name: `llamaindex_data`
   - Mount Path: `/index`
   - Type: Volume

2. **Add File Mount**:
   - Upload `credentials.json`
   - Mount Path: `/app/credentials.json`
   - Read Only: Yes

### Step 6: Port Configuration
1. Container Port: `8000`
2. Protocol: HTTP

### Step 7: Domain Setup
1. Click **"Domains"** tab
2. **Add Domain**:
   - Host: `llamaindex.qub3.uk`
   - HTTPS: ✅ Enabled
   - Certificate: Let's Encrypt
   - Port: `8000`

### Step 8: Health Check
1. Click **"Advanced"** tab
2. **Health Check Path**: `/health`
3. **Health Check Interval**: 30s

### Step 9: Deploy
1. Click **"Deploy"** button
2. Wait for deployment to complete (~2-5 minutes)
3. Check logs for any errors

### Step 10: Verify
```bash
curl https://llamaindex.qub3.uk/health
```

Expected response:
```json
{
  "status": "healthy",
  "index_loaded": false,
  "version": "1.0.0"
}
```

### Step 11: Initial Reindex
```bash
curl -X POST https://llamaindex.qub3.uk/reindex
```

---

## 🎯 Deployment Method 2: GitHub Repository

### Step 1: Push to GitHub
```bash
# Initialize Git (if not already)
cd llamaindex-server-enterprise
git init

# Add all files
git add .

# Commit
git commit -m "Initial commit: LlamaIndex Server Enterprise"

# Add remote
git remote add origin https://github.com/YOUR_USERNAME/llamaindex-server-enterprise.git

# Push
git push -u origin main
```

### Step 2: Create Application in Dokploy
1. Login to Dokploy
2. Navigate to project
3. Click **"Create Application"**
4. Enter name: `llamaindex-server`

### Step 3: Configure GitHub Source
1. **Source Type**: GitHub
2. **Repository**: Select your repository
3. **Branch**: `main`
4. **Build Type**: Dockerfile
5. **Dockerfile Path**: `./llamaindex-server/Dockerfile`
6. **Docker Context**: `./llamaindex-server`

### Step 4-11: Same as Method 1
Follow steps 4-11 from Method 1 above.

---

## 🔧 Post-Deployment Configuration

### Test Endpoints

#### 1. Health Check
```bash
curl https://llamaindex.qub3.uk/health
```

#### 2. Status
```bash
curl https://llamaindex.qub3.uk/status
```

#### 3. List Drive Files
```bash
curl https://llamaindex.qub3.uk/drive-files
```

#### 4. Query (after reindex)
```bash
curl -X POST https://llamaindex.qub3.uk/query \
  -H "Content-Type: application/json" \
  -d '{"query": "test question", "top_k": 3}'
```

---

## 🔗 Integration with AnythingLLM

### Step 1: Configure Environment
In AnythingLLM application, add environment variable:
```env
LLAMAINDEX_API_URL=http://llamaindex-server:8000
```

### Step 2: Network Configuration
Ensure both services are on same Docker network in Dokploy.

### Step 3: Test Connection
From AnythingLLM container:
```bash
curl http://llamaindex-server:8000/health
```

---

## 🔗 Integration with OpenWebUI

### Option A: Direct API Integration

#### 1. Create Custom Tool
1. Go to OpenWebUI → **Tools**
2. Click **"Import Tool"**
3. Upload `openwebui-tools/unified_context_tool.json`

#### 2. Configure Environment
In OpenWebUI settings:
```env
LLAMAINDEX_SERVER_URL=http://llamaindex-server:8000
```

#### 3. Test Tool
In chat:
```
Query the documents: "What is in the Q4 report?"
```

### Option B: Network-Level Integration

#### 1. Configure Docker Network
Both services must be on same network:
```yaml
networks:
  - dokploy_network
```

#### 2. Use Internal Hostname
```
http://llamaindex-server:8000
```

---

## 📊 Monitoring

### View Logs
```bash
# In Dokploy UI
Dashboard → Applications → llamaindex-server → Logs

# Or via Docker
docker logs -f llamaindex-server --tail=100
```

### Monitor Resource Usage
```bash
docker stats llamaindex-server
```

### Check Index Size
```bash
docker exec llamaindex-server du -sh /index/storage
```

---

## 🔄 Updating

### Update Docker Image
1. Go to Dokploy
2. Select application
3. Click **"Redeploy"**
4. Confirm

### Update from GitHub
1. Push changes to GitHub
2. In Dokploy, click **"Deploy"**
3. Automatic rebuild triggers

### Manual Update
```bash
# Pull latest code
git pull origin main

# Rebuild
docker-compose build --no-cache

# Restart
docker-compose up -d
```

---

## 🛡️ Security Best Practices

### 1. Credentials
- Never commit `credentials.json`
- Rotate service account keys every 90 days
- Use Dokploy secrets for sensitive data

### 2. Network
- Use internal Docker network
- Don't expose port 8000 publicly (use reverse proxy)
- Enable HTTPS with Let's Encrypt

### 3. Access Control
- Restrict service account permissions
- Use IAM conditions in Google Cloud
- Implement rate limiting

### 4. Monitoring
- Set up alerts for errors
- Monitor API usage
- Track resource consumption

---

## 🐛 Troubleshooting

### Issue: Application won't start

**Check logs:**
```bash
docker logs llamaindex-server
```

**Common causes:**
- Missing `credentials.json`
- Invalid JSON in credentials
- Wrong folder/sheet IDs

**Solution:**
1. Verify credentials file exists
2. Validate JSON format
3. Check environment variables

---

### Issue: Permission denied errors

**Symptoms:**
```
403 Insufficient Permission
```

**Solution:**
1. Verify service account email
2. Check folder/sheet sharing
3. Verify API is enabled

---

### Issue: Out of memory

**Symptoms:**
```
Killed
Container restart loop
```

**Solution:**
1. Increase memory limit in Dokploy:
   - Go to Advanced settings
   - Set Memory Limit: `2048` (2GB)
   
2. Or optimize chunk size in code

---

### Issue: Slow queries

**Symptoms:**
- Queries take >10 seconds
- Timeout errors

**Solution:**
1. Reduce `top_k` parameter
2. Increase resources
3. Optimize index (reduce chunk size)

---

### Issue: Index not building

**Check:**
```bash
curl https://llamaindex.qub3.uk/status
```

**If `index_loaded: false`:**
```bash
# Manually trigger
curl -X POST https://llamaindex.qub3.uk/reindex

# Check logs
docker logs llamaindex-server
```

---

## 📈 Scaling

### Horizontal Scaling
1. In Dokploy, increase replicas
2. Configure load balancer
3. Use shared volume or S3

### Vertical Scaling
1. Increase CPU/Memory limits
2. Use larger VPS instance
3. Optimize code

---

## 🔐 Backup & Recovery

### Backup Index
```bash
# Create backup
docker exec llamaindex-server tar -czf /index/backup.tar.gz /index/storage

# Download backup
docker cp llamaindex-server:/index/backup.tar.gz ./backup.tar.gz
```

### Restore Index
```bash
# Upload backup
docker cp ./backup.tar.gz llamaindex-server:/index/

# Extract
docker exec llamaindex-server tar -xzf /index/backup.tar.gz -C /index/
```

### Automated Backups
Create cron job in Dokploy or use backup service.

---

## 📞 Support

### Deployment Issues
- Check Dokploy logs
- Review Docker logs  
- Verify network connectivity

### Application Issues
- Check `/health` endpoint
- Review server logs
- Test Google API access

### Need Help?
1. Check main README.md
2. Review troubleshooting section
3. Open GitHub issue
4. Contact support team

---

## ✅ Deployment Verification Checklist

After deployment, verify:

- [ ] `/health` returns healthy
- [ ] `/status` shows correct config
- [ ] `/drive-files` lists files
- [ ] `/query` works (after reindex)
- [ ] HTTPS certificate valid
- [ ] Domain resolves correctly
- [ ] Logs show no errors
- [ ] Resources within limits
- [ ] Backups configured

---

## 🎯 Next Steps

After successful deployment:

1. **Configure OpenWebUI integration**
2. **Set up monitoring alerts**
3. **Configure automated backups**
4. **Document API usage for team**
5. **Set up CI/CD pipeline**

---

**Happy Deploying! 🚀**
