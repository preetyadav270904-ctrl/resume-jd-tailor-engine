# ResumeMatch 🎯

A FastAPI web app that compares your resume (PDF) with a job description, shows which skills match and which are missing, and rewrites your experience bullets to fit the role. It uses the Groq API for the AI part and comes with a simple browser dashboard.

![Python](https://img.shields.io/badge/Python-3.11-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688)
![Docker](https://img.shields.io/badge/Docker-ready-2496ED)
![License](https://img.shields.io/badge/License-MIT-green)

---

## 📌 About the Project

When applying for jobs, I noticed that resumes often get rejected because they don't use the keywords from the job description, and the bullet points don't show clear impact. I built ResumeMatch to practice building a complete backend project and to solve that problem.

You upload a PDF resume, paste a job description, and get back:

- A **match score** out of 100
- **Matching skills** and **missing skills**
- **Rewritten experience bullets** in the Google X-Y-Z style ("Accomplished X, as measured by Y, by doing Z")
- A few **recruiter-style tips** to improve the resume

---

## ✨ Features

- **PDF upload and parsing**: text is extracted from the PDF using `pdfplumber`, directly in memory (`io.BytesIO`), so no resume file is saved on disk.
- **Structured AI output**: the Groq model is asked for JSON, and the response is validated with Pydantic before it is sent back.
- **Retry logic**: temporary API failures are retried with exponential backoff using `tenacity`.
- **Input checks**: wrong file types, files over 5 MB, and scanned (image-only) PDFs return clear error messages.
- **Request logging**: a small middleware logs the method, path, status code and time taken for every request.
- **Built-in dashboard**: plain HTML, CSS and JavaScript (no frameworks) served by FastAPI itself.
- **Markdown export**: get the analysis as a copy-paste friendly Markdown report.
- **Docker support**: runs as a non-root user with a healthcheck.
- **CI pipeline**: GitHub Actions runs `flake8` and builds the Docker image on every push.

---

## 🛠️ Tech Stack

| Area | Tool | Used for |
| --- | --- | --- |
| Backend | FastAPI `0.111.0` | REST API and auto-generated docs |
| Server | Uvicorn `0.30.1` | Running the app |
| AI | Groq API (`groq 0.9.0`) | LLM inference |
| Validation | Pydantic `2.8.2` | Checking the model's JSON output |
| PDF parsing | pdfplumber `0.11.2` | Extracting text from resumes |
| Retries | Tenacity `9.1.2` | Exponential backoff |
| HTTP client | HTTPX `0.27.0` | Used by the Groq client |
| Frontend | HTML, CSS, Vanilla JS | Simple dashboard |
| DevOps | Docker, Docker Compose, GitHub Actions | Packaging and CI |

---

## 🔄 How It Works

```mermaid
sequenceDiagram
    actor User
    participant API as FastAPI
    participant PDF as PDF Extractor
    participant LLM as Groq LLM
    participant Val as Pydantic

    User->>API: POST /api/v1/tailor (resume.pdf + job description)
    API->>PDF: Read PDF bytes in memory
    PDF-->>API: Plain text resume
    API->>LLM: Prompt with resume text + job description
    LLM-->>API: JSON response
    API->>Val: Validate JSON against schema
    Val-->>API: AnalysisResult
    API-->>User: 200 OK with analysis
```

1. The PDF is read into memory and its text is extracted.
2. The resume text and job description are sent to Groq with a prompt asking for JSON only.
3. The response is validated with Pydantic. If it doesn't match the schema, an error is returned instead of bad data.
4. The result is sent back to the browser or API client.

---

## 📂 Project Structure

```text
resumematch/
├── .github/workflows/ci.yml   # GitHub Actions: lint + Docker build
├── app/
│   ├── main.py                # FastAPI app, routes, middleware
│   ├── config.py              # Settings and environment variables
│   ├── schemas.py             # Pydantic models
│   ├── core/
│   │   ├── extractor.py       # PDF text extraction
│   │   └── analyzer.py        # Groq call, JSON mode, retries
│   └── utils/
│       └── formatter.py       # Markdown report generator
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── app.js
├── samples/
│   ├── sample_resume.pdf
│   └── sample_jd.txt
├── .env.example
├── .dockerignore
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3.11 or higher
- A free Groq API key from [console.groq.com](https://console.groq.com)
- Docker (optional, only for the Docker method)

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/resumematch.git
cd resumematch
```

### 2. Set up environment variables

```bash
cp .env.example .env
```

Open `.env` and add your key:

```env
GROQ_API_KEY=gsk_your_groq_api_key_here
APP_ENV=development
LOG_LEVEL=INFO
PORT=8000
```

> ⚠️ `.env` is listed in `.gitignore`. Never commit your real API key.

### 3a. Run locally

```bash
# macOS / Linux
python3 -m pip install -r requirements.txt
python3 -m uvicorn app.main:app --reload --port 8000
```

```powershell
# Windows (PowerShell)
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

### 3b. Or run with Docker

```bash
docker compose up --build -d     # build and start
docker ps                        # check status and health
docker logs -f resumematch-api   # view logs
docker compose down              # stop
```

### 4. Open the app

| Page | URL |
| --- | --- |
| Dashboard | http://127.0.0.1:8000/ |
| Swagger docs | http://127.0.0.1:8000/docs |
| Health check | http://127.0.0.1:8000/health |

Try it with the files in the `samples/` folder.

---

## 📡 API Endpoints

### `GET /health`

Returns the app status.

```json
{
  "status": "healthy",
  "environment": "development",
  "version": "1.0.0"
}
```

### `POST /api/v1/tailor`

Analyzes a resume against a job description.

**Request** (`multipart/form-data`):

| Field | Type | Details |
| --- | --- | --- |
| `resume` | File (PDF) | Max size 5 MB |
| `job_description` | Text | Minimum 20 characters |

**Example with curl:**

```bash
curl -X POST http://127.0.0.1:8000/api/v1/tailor \
  -F "resume=@samples/sample_resume.pdf" \
  -F "job_description=$(cat samples/sample_jd.txt)"
```

**Response (200 OK):**

```json
{
  "match_score": 84,
  "matching_skills": ["Python", "FastAPI", "REST APIs", "Docker"],
  "missing_skills": ["Kubernetes", "CI/CD Pipelines", "AWS EC2"],
  "tailored_bullets": [
    {
      "original": "Built backend services in Python for web apps.",
      "rewritten": "Built FastAPI microservices in Python and packaged them with Docker, improving deployment consistency across environments.",
      "reasoning": "Adds the tools from the job description and shows the result of the work."
    }
  ],
  "recruiter_notes": [
    "Put your technical skills section near the top.",
    "Add numbers to your project bullets wherever possible."
  ]
}
```

> The values above are only an example. Actual output depends on your resume and the job description.

### `POST /api/v1/tailor/export`

Takes the same input as `/api/v1/tailor` but returns the analysis as a Markdown report.

```json
{
  "markdown": "# Resume Match Analysis Report\n\n**Match Rating:** `84 / 100`\n..."
}
```

### Error responses

| Status | When it happens |
| --- | --- |
| `400` | File is not a PDF |
| `413` | File is larger than 5 MB |
| `422` | PDF has no extractable text (for example a scanned image), or the AI response failed validation |
| `500` | Unexpected server or API error |

---

## 🧠 What I Learned / Design Decisions

**Why parse the PDF in memory instead of saving it to `/tmp`?**
Saving files means I have to delete them later, and a crash could leave someone's resume on the server. Reading the upload into `io.BytesIO` avoids both problems and keeps the code simpler.

**How do I make sure the AI returns usable JSON?**
Two steps. First, I set `response_format={"type": "json_object"}` and mention JSON in the system prompt (Groq needs this). Second, I validate the text with `AnalysisResult.model_validate_json()`. If the model returns something wrong, Pydantic catches it before it reaches the user.

**Why retry with `tenacity`?**
API calls can fail for temporary reasons like rate limits or server errors. Exponential backoff (`multiplier=1.5, min=2, max=10`) gives the service time to recover. Errors caused by a bad request are not retried, since retrying would not help.

**Why run Docker as a non-root user?**
It's a basic security practice: if something in the container is compromised, the process has fewer permissions. The container uses a user called `appuser` (UID 1001).

**Why Groq?**
Its inference is much faster than most providers I tried, which makes the app feel responsive. The model name can be changed in the config, so you can try other models.

---

## ⚠️ Limitations

- Only text-based PDFs are supported. Scanned resumes need OCR, which is not added yet.
- The match score comes from an LLM, so it is a rough guide and not an official ATS score.
- The AI may suggest numbers in rewritten bullets. **Always check that every claim is true for you before using it on a real resume.**
- There is no user login, database or rate limiting yet.

---

## 🔮 Future Improvements

- [ ] OCR support for scanned PDFs
- [ ] DOCX resume support
- [ ] Download the report as PDF
- [ ] Unit tests with `pytest` and a coverage report in CI
- [ ] Rate limiting and user accounts
- [ ] Deploy to a cloud platform (AWS EC2 or similar)

---

## 🤝 Contributing

Suggestions and pull requests are welcome. Please open an issue first if you want to make a big change.

---

## 👩‍💻 Author

**Preet Yadav**

- GitHub: [Preet Yadav](https://github.com/preetyadav270904-ctrl/)
- LinkedIn: [Preet Yadav](https://linkedin.com/in/preetyadav319)

If you found this project useful, consider giving it a ⭐
