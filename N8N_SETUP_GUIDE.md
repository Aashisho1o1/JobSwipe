# 🔧 n8n Setup Guide for JobSwipe AI

## Why n8n Over Zapier?
- **FREE & Open Source** (vs Zapier's $20-$300/month)
- **Self-hosted** or cloud (you control your data)
- **Unlimited workflows** (Zapier limits to 100 tasks/month on free tier)
- **More powerful** with code nodes, databases, APIs

---

## 🚀 Quick Start

### Option 1: n8n Cloud (Easiest)
1. Sign up at [n8n.cloud](https://n8n.cloud) (Free tier available)
2. Create a new workflow
3. Follow the workflow setup below

### Option 2: Self-Hosted (Free Forever)
```bash
# Using Docker (recommended)
docker run -it --rm \
  --name n8n \
  -p 5678:5678 \
  -v ~/.n8n:/home/node/.n8n \
  n8nio/n8n

# Or using npm
npm install n8n -g
n8n start
```

Access n8n at: `http://localhost:5678`

---

## 📋 n8n Workflow for JobSwipe

### Workflow Overview
```
Webhook Trigger → Scrape Job Page → AI Analysis → Save to DB → Send Response
```

### Step-by-Step Workflow Setup

#### 1️⃣ **Webhook Trigger Node**
- **Node**: Webhook
- **Path**: `/jobswipe-webhook`
- **Method**: POST
- **Response Mode**: Return when execution ends

**Expected Input**:
```json
{
  "job_url": "https://www.linkedin.com/jobs/view/123456",
  "timestamp": "2024-01-01T00:00:00Z",
  "metadata": {},
  "source": "jobswipe_api"
}
```

#### 2️⃣ **HTTP Request Node - Scrape Job Page**
- **Node**: HTTP Request
- **Method**: GET
- **URL**: `{{ $json.job_url }}`
- **Headers**:
  ```json
  {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
  }
  ```
- **Response Format**: String

#### 3️⃣ **HTML Extract Node**
- **Node**: HTML Extract
- **Source Data**: HTML String
- **JSON Output**:
  ```json
  {
    "title": "h1",
    "company": ".company-name",
    "description": ".job-description",
    "location": ".job-location"
  }
  ```

#### 4️⃣ **OpenAI Node - AI Analysis**
- **Node**: OpenAI
- **Resource**: Text
- **Operation**: Message
- **Model**: gpt-3.5-turbo
- **Prompt**:
  ```
  Extract and summarize this job posting:
  
  Title: {{ $json.title }}
  Company: {{ $json.company }}
  Description: {{ $json.description }}
  
  Return JSON with:
  {
    "responsibilities": ["resp1", "resp2", "resp3"],
    "qualifications": ["qual1", "qual2", "qual3"],
    "follow_up_questions": ["q1", "q2", "q3"]
  }
  ```

#### 5️⃣ **Code Node - Format Data**
- **Node**: Code
- **Language**: JavaScript
- **Code**:
  ```javascript
  // Format the data for JobSwipe API
  const jobUrl = $input.first().json.job_url;
  const htmlData = $('HTTP Request').first().json;
  const aiAnalysis = JSON.parse($('OpenAI').first().json.text);
  
  return [{
    json: {
      job_url: jobUrl,
      job_data: {
        title: htmlData.title,
        company: htmlData.company,
        location: htmlData.location,
        description: htmlData.description,
        responsibilities: aiAnalysis.responsibilities,
        qualifications: aiAnalysis.qualifications,
      },
      follow_up_questions: aiAnalysis.follow_up_questions,
      screenshot_url: null,
      html_content: htmlData.description,
      processed_at: new Date().toISOString()
    }
  }];
  ```

#### 6️⃣ **HTTP Request Node - Send to JobSwipe API**
- **Node**: HTTP Request
- **Method**: POST
- **URL**: `http://your-api-url.com/webhooks/n8n-job-processed`
- **Body Content Type**: JSON
- **Body**:
  ```json
  {{ $json }}
  ```

#### 7️⃣ **Google Sheets Node (Optional)**
- **Node**: Google Sheets
- **Operation**: Append
- **Document**: Your job tracking spreadsheet
- **Sheet**: Job Applications
- **Data**:
  ```json
  {
    "Job Title": "{{ $json.job_data.title }}",
    "Company": "{{ $json.job_data.company }}",
    "URL": "{{ $json.job_url }}",
    "Date Added": "{{ $json.processed_at }}",
    "Status": "Pending Review"
  }
  ```

---

## 🔐 Environment Variables

Add these to your `.env` file:

```bash
# n8n Configuration
N8N_WEBHOOK_URL=https://your-n8n-instance.com/webhook/jobswipe-webhook
N8N_API_KEY=your_n8n_api_key_here

# OpenAI (for AI analysis in n8n)
OPENAI_API_KEY=your_openai_key

# Google Sheets (optional)
GOOGLE_SPREADSHEET_ID=your_spreadsheet_id
```

---

## 🧪 Testing Your Workflow

### 1. Test with curl
```bash
curl -X POST https://your-n8n-instance.com/webhook/jobswipe-webhook \
  -H "Content-Type: application/json" \
  -d '{
    "job_url": "https://www.linkedin.com/jobs/view/123456",
    "timestamp": "2024-01-01T00:00:00Z",
    "source": "test"
  }'
```

### 2. Test from JobSwipe API
```python
POST http://localhost:8000/jobs/process-url
{
  "url": "https://www.linkedin.com/jobs/view/123456",
  "use_automation": true
}
```

---

## 📊 Advanced n8n Features

### Schedule Workflow (Auto-sync from Google Sheets)
1. Add **Cron Node** at the start
   - Schedule: `0 */4 * * *` (every 4 hours)
2. Add **Google Sheets Node** to read pending jobs
3. Add **Loop Over Items** node
4. Connect to existing workflow

### Screenshot Capture
1. Add **Puppeteer Node** after HTTP Request
   - URL: `{{ $json.job_url }}`
   - Action: Screenshot
   - Output: Binary

### Email Notifications
1. Add **Send Email Node** at the end
   - To: Your email
   - Subject: `New Job Added: {{ $json.job_data.title }}`
   - Body: Job details

---

## 🔄 Migration from Zapier

### Zapier → n8n Mapping
| Zapier | n8n Equivalent |
|--------|----------------|
| Trigger | Webhook / Schedule |
| Web Parser | HTML Extract |
| Code by Zapier | Code Node (JS/Python) |
| Google Sheets | Google Sheets Node |
| Email | Send Email Node |
| Webhooks | HTTP Request |

### Export Zapier Workflows
1. Download Zapier workflow as JSON
2. Convert to n8n format (use n8n's import tool)
3. Adjust node configurations

---

## 💰 Cost Comparison

| Feature | Zapier | n8n Cloud | n8n Self-Hosted |
|---------|--------|-----------|-----------------|
| Monthly Cost | $20-$300 | $0-$20 | $0 |
| Tasks/Month | 750-50k | Unlimited | Unlimited |
| Workflows | 20-Unlimited | Unlimited | Unlimited |
| Data Retention | 30 days | Unlimited | Unlimited |
| Custom Code | Limited | Full JS/Python | Full JS/Python |

**Savings**: ~$240-$3,600/year by switching to n8n! 💰

---

## 🐛 Troubleshooting

### Webhook not receiving data
- Check n8n webhook URL is correct
- Verify webhook is activated in n8n
- Check firewall/CORS settings

### AI analysis failing
- Verify OpenAI API key is valid
- Check API rate limits
- Review prompt formatting

### Database save failing
- Confirm JobSwipe API is running
- Verify webhook endpoint URL
- Check API authentication

---

## 📚 Resources

- [n8n Documentation](https://docs.n8n.io)
- [n8n Community Forum](https://community.n8n.io)
- [n8n Templates](https://n8n.io/workflows)
- [JobSwipe GitHub](https://github.com/Aashisho1o1/JobSwipe)

---

## 🎯 Next Steps

1. ✅ Set up n8n (cloud or self-hosted)
2. ✅ Import the JobSwipe workflow
3. ✅ Configure environment variables
4. ✅ Test with a sample job URL
5. ✅ Connect to Google Sheets (optional)
6. ✅ Set up scheduled syncing
7. 🚀 Process jobs automatically!

**Questions?** Open an issue on GitHub or check the n8n community forum.
