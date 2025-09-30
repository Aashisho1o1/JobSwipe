# 🔄 Migration Guide: Zapier → n8n (v2.0 → v3.0)

## Overview
This guide helps you migrate from the Zapier-based JobSwipe (v2.0) to the simplified n8n version (v3.0).

---

## 📋 What Changed?

### ✅ New in v3.0
- **n8n integration** - Free automation (replaces Zapier)
- **Simplified API** - Clean URL → process workflow
- **Dual mode** - Works with or without n8n
- **New endpoint** - `/jobs/process-url`
- **Webhook support** - Receive data from n8n
- **Cost savings** - $240-$3,600/year 💰

### ❌ Removed in v3.0 (Temporarily)
- TikTok-style swipe interface (will return in v4.0)
- `/jobs/from-url` endpoint (replaced by `/jobs/process-url`)
- Zapier-specific MCP integration
- Complex frontend components

### 🔄 Kept from v2.0
- PostgreSQL database
- OpenAI AI analysis
- Google Sheets integration
- Follow-up question system
- All stored job data

---

## 🚀 Migration Steps

### Step 1: Backup Your Data

```bash
# Export current database (if needed)
pg_dump $DATABASE_URL > backup_$(date +%Y%m%d).sql

# Or use Railway CLI
railway run pg_dump > backup.sql
```

### Step 2: Update Code

```bash
cd jobswipe-ai

# Switch to main branch (new version)
git checkout main
git pull origin main

# Verify you have new files
ls backend/
# Should see: n8n_integration.py, simple_main.py
```

### Step 3: Update Dependencies

```bash
cd backend

# Update requirements
pip install -r requirements.txt

# Verify n8n integration
python -c "from n8n_integration import N8nJobProcessor; print('✅ n8n ready')"
```

### Step 4: Update Environment Variables

Add to your `.env`:

```bash
# NEW - n8n Configuration
N8N_WEBHOOK_URL=https://your-n8n-instance.com/webhook/jobswipe-webhook
N8N_API_KEY=your_n8n_api_key_optional

# KEEP - Existing variables
DATABASE_URL=your_database_url
OPENAI_API_KEY=your_openai_key
GOOGLE_SPREADSHEET_ID=your_spreadsheet_id
```

### Step 5: Setup n8n

#### Option A: n8n Cloud (Recommended)
1. Sign up at [n8n.cloud](https://n8n.cloud)
2. Import `n8n-workflow-template.json`
3. Configure credentials (OpenAI, Google Sheets)
4. Get webhook URL
5. Update `.env` with webhook URL

#### Option B: Self-Hosted
```bash
# Using Docker
docker run -d --restart unless-stopped \
  --name n8n \
  -p 5678:5678 \
  -v ~/.n8n:/home/node/.n8n \
  n8nio/n8n

# Access at http://localhost:5678
```

See [N8N_SETUP_GUIDE.md](N8N_SETUP_GUIDE.md) for detailed setup.

### Step 6: Test Migration

```bash
# Start new API
uvicorn simple_main:app --reload --port 8000

# Test health
curl http://localhost:8000/health

# Test job processing (without n8n)
curl -X POST http://localhost:8000/jobs/process-url \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://www.linkedin.com/jobs/view/test",
    "use_automation": false
  }'

# Test with n8n (after setup)
curl -X POST http://localhost:8000/jobs/process-url \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://www.linkedin.com/jobs/view/test",
    "use_automation": true
  }'
```

### Step 7: Update Zapier Workflows

If you have active Zapier workflows:

1. **Pause Zapier workflows** (don't delete yet)
2. **Verify n8n works** for 1-2 days
3. **Cancel Zapier subscription**
4. **Celebrate savings!** 🎉

---

## 🔀 API Endpoint Changes

### Old (v2.0) → New (v3.0)

| Old Endpoint | New Endpoint | Notes |
|--------------|--------------|-------|
| `POST /jobs/from-url` | `POST /jobs/process-url` | New payload format |
| `GET /mcp/dashboard` | `GET /stats` | Simplified stats |
| `POST /mcp/sync-sheets` | n8n workflow | Now handled by n8n |
| `POST /mcp/process-url` | `POST /jobs/process-url` | Merged endpoint |

### Payload Changes

**Old (v2.0)**:
```json
{
  "url": "https://job-url.com"
}
```

**New (v3.0)**:
```json
{
  "url": "https://job-url.com",
  "use_automation": true
}
```

---

## 💾 Database Migration

**Good news:** No database changes needed! Your existing data is compatible.

If you want to add new fields:

```sql
-- Optional: Add source tracking
ALTER TABLE jobs ADD COLUMN IF NOT EXISTS source TEXT DEFAULT 'unknown';

-- Optional: Add n8n workflow tracking
CREATE TABLE IF NOT EXISTS n8n_workflows (
    id SERIAL PRIMARY KEY,
    workflow_id TEXT UNIQUE,
    job_url TEXT,
    status TEXT,
    started_at TIMESTAMP DEFAULT NOW(),
    completed_at TIMESTAMP
);
```

---

## 🧪 Testing Checklist

- [ ] Backend starts without errors
- [ ] `/health` endpoint returns healthy status
- [ ] Can process job URL with `use_automation: false`
- [ ] n8n workflow imports successfully
- [ ] n8n webhook receives data
- [ ] Job saves to database
- [ ] Google Sheets sync works (if configured)
- [ ] Old jobs still accessible via `/jobs`

---

## 🐛 Troubleshooting

### "n8n webhook not receiving data"
**Solution**: 
- Verify `N8N_WEBHOOK_URL` in `.env`
- Check n8n workflow is active
- Test webhook with curl:
  ```bash
  curl -X POST $N8N_WEBHOOK_URL \
    -H "Content-Type: application/json" \
    -d '{"job_url": "https://test.com", "source": "test"}'
  ```

### "Old endpoint not working"
**Solution**: Update client code to use new endpoints:
```python
# OLD
response = requests.post("/jobs/from-url", json={"url": url})

# NEW
response = requests.post("/jobs/process-url", 
    json={"url": url, "use_automation": True})
```

### "Database connection failed"
**Solution**: Verify `DATABASE_URL` unchanged in `.env`

### "Missing n8n credentials"
**Solution**: 
- n8n is optional! Set `use_automation: false` to use local processing
- Or setup n8n following [N8N_SETUP_GUIDE.md](N8N_SETUP_GUIDE.md)

---

## 🔄 Rollback Plan

If something goes wrong:

```bash
# Switch back to old version
git checkout old-Zapier

# Restart old API
uvicorn main:app --reload --port 8000

# Re-enable Zapier workflows
```

Your data is safe - nothing is deleted during migration.

---

## 📊 Cost Comparison

### Before (Zapier)
- **Monthly**: $20-$300
- **Annual**: $240-$3,600
- **Tasks**: 750-50k/month
- **Workflows**: 20-Unlimited

### After (n8n)
- **Monthly**: $0-$20
- **Annual**: $0-$240
- **Tasks**: Unlimited
- **Workflows**: Unlimited

### Savings
**$240-$3,600 per year!** 💰

---

## 🎯 Next Steps After Migration

1. **Monitor for 1 week** - Ensure everything works
2. **Cancel Zapier** - Get refund if on annual plan
3. **Setup scheduled syncing** - Add cron trigger in n8n
4. **Customize workflow** - Add screenshots, notifications
5. **Share your experience** - Help others migrate!

---

## 📚 Additional Resources

- [N8N Setup Guide](N8N_SETUP_GUIDE.md) - Detailed n8n configuration
- [Simplified README](README_SIMPLE.md) - New architecture docs
- [n8n Documentation](https://docs.n8n.io) - Official n8n docs
- [GitHub Issues](https://github.com/Aashisho1o1/JobSwipe/issues) - Get help

---

## ✅ Migration Complete Checklist

- [ ] Code updated to v3.0
- [ ] Dependencies installed
- [ ] Environment variables configured
- [ ] n8n setup complete
- [ ] First job processed successfully
- [ ] Old data accessible
- [ ] Zapier workflows paused
- [ ] Team notified of changes
- [ ] Monitoring in place
- [ ] Zapier subscription canceled 🎉

---

**Questions?** Open an issue on GitHub or check the n8n community forum.

**Happy migrating!** 🚀
