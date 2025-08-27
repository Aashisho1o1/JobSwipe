# JobSwipe AI Backend

## Setup

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. Set up environment variables in `.env`:
```
OPENAI_API_KEY=your_openai_api_key_here
ANTHROPIC_API_KEY=your_anthropic_api_key_here
THEIRSTACK_API_KEY=your_theirstack_api_key_here
```

3. Run the server:
```bash
python main.py
```

The API will be available at `http://localhost:8000`

## API Endpoints

- `POST /jobs/from-url` - Extract job from URL
- `GET /jobs` - Get all jobs
- `POST /jobs/{job_id}/action` - Handle job actions (shortlist, dismiss, apply)
- `GET /jobs/shortlisted` - Get shortlisted jobs

## Features

- **URL Job Extraction**: Paste LinkedIn, Indeed, Handshake URLs
- **AI Summarization**: Auto-generates key responsibilities and qualifications
- **Tier 2 Application Assistance**: Prepares application guidance and materials
- **Job Status Tracking**: Manages shortlisted, dismissed, and applied jobs