# NextAI Career Backend

A comprehensive FastAPI backend for NextAICareer with AI-powered resume parsing, job clustering, and intelligent job matching.

## Features

### Core Functionality
- **User Authentication**: JWT-based authentication with secure user management
- **Resume Processing**: 
  - PDF/DOCX file upload and parsing
  - Google Gemini AI integration for structured data extraction
  - Automatic resume embedding generation
- **Job Management**: 
  - Automated job scraping using JobSpy library with scheduled updates
  - AI-powered job clustering using K-means algorithm
  - Intelligent job-resume matching with scoring
- **Smart Recommendations**: 
  - Resume-job compatibility scoring
  - Weighted scoring across experience, skills, education, projects, and certifications
  - Match type classification (Good/Strong/Perfect Match)

### AI/ML Components
- **Resume Parsing**: Google Gemini AI for extracting structured data from resumes
- **Embedding Generation**: Sentence transformers for creating semantic embeddings
- **Job Clustering**: K-means clustering to group similar jobs (1000 clusters)
- **Scoring Algorithm**: Multi-dimensional scoring with configurable weights
- **Automated Job Scraping**: JobSpy library for multi-platform job collection

### Database Schema
- **Users & Profiles**: Complete user management with detailed profiles
- **Companies & Jobs**: Rich job data with company information
- **Resumes**: File storage with parsed data and embeddings
- **Clusters & Scores**: ML-powered job clustering and user scoring
- **Applications & Saved Jobs**: User interaction tracking

## Quick Start

### 1. Prerequisites
- Python 3.8+
- PostgreSQL database
- Google Gemini API key

### 2. Installation

```bash
# Clone the repository
git clone <your-repo-url>
cd nextai-career-backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create uploads directory
mkdir uploads models
```

### 3. Environment Configuration

```bash
# Copy environment template
cp .env.example .env

# Edit .env with your configuration
nano .env
```

Required environment variables:
```env
DATABASE_URL=postgresql://user:password@localhost:5432/nextai_career
GEMINI_API_KEY=your-gemini-api-key
SECRET_KEY=your-super-secret-jwt-key
```

### 4. Database Setup

```bash
# Create database tables and initial data
python app/admin_commands.py full_setup
```

### 5. Run the Application

```bash
# Start the FastAPI server
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

The API will be available at `http://localhost:8000`

API Documentation: `http://localhost:8000/docs`

## API Endpoints

### Authentication
- `POST /api/auth/register` - User registration
- `POST /api/auth/login` - User login
- `GET /api/auth/me` - Get current user info

### Resume Management
- `POST /api/resumes/upload` - Upload and parse resume
- `GET /api/resumes/` - Get user's resumes
- `GET /api/resumes/{id}/parsed-data` - Get parsed resume data
- `PUT /api/resumes/{id}/set-primary` - Set primary resume
- `DELETE /api/resumes/{id}` - Delete resume

### Job Search & Management
- `GET /api/jobs/search` - Search jobs with filters and scoring
- `GET /api/jobs/recommended` - Get top recommended jobs
- `GET /api/jobs/{id}` - Get job details with user score
- `POST /api/jobs/apply` - Apply to a job
- `POST /api/jobs/save` - Save job for later

### User Profile
- `GET /api/users/profile` - Get user profile
- `PUT /api/users/profile` - Update user profile
- `GET /api/users/scores` - Get user's job scores
- `GET /api/users/dashboard-stats` - Get dashboard statistics

### Companies
- `GET /api/companies/` - List companies
- `GET /api/companies/{id}` - Get company details
- `GET /api/companies/{id}/jobs` - Get company jobs

## Admin Commands

Use the admin commands for system management:

```bash
# Complete system setup (first time)
python app/admin_commands.py full_setup

# Individual commands
python app/admin_commands.py create_tables      # Create DB tables
python app/admin_commands.py setup_data        # Add sample data
python app/admin_commands.py scrape_jobs       # Scrape jobs using JobSpy
python app/admin_commands.py init_clustering   # Initialize job clustering
python app/admin_commands.py recalculate_clusters  # Recalculate clusters
python app/admin_commands.py system_stats      # Show system statistics
```

## Scheduled Tasks

The system includes automated background tasks:

- **Hourly**: Job scraping using JobSpy library
- **Every 6 hours**: Job cluster recalculation
- **Daily**: Cleanup of old/inactive jobs

## ML/AI Pipeline

### 1. Resume Processing
```
PDF/DOCX Upload → Text Extraction → Gemini AI Parsing → Structured Data
                                                     ↓
                                            Section Embeddings Generation
```

### 2. Job Clustering
```
Job Descriptions → Embeddings → K-means Clustering → 1000 Clusters
                                                   ↓
                                            Cluster Centroids & Statistics
```

### 3. Scoring Algorithm
```
Resume Embeddings + Job Cluster Centroids → Section Similarities
                                          ↓
                        Weighted Final Score → Match Type Classification
```

**Scoring Weights** (configurable):
- Experience: 30%
- Skills: 25%
- Education: 20%
- Projects: 15%
- Certifications: 10%

## Architecture

### Core Services
- **ResumeParser**: Gemini AI integration for resume parsing
- **EmbeddingService**: Sentence transformer embeddings
- **ScoringService**: Job-resume compatibility scoring
- **ClusteringService**: K-means job clustering
- **JobSpyScraper**: Multi-platform job data collection using JobSpy library

### Database Models
- **User/UserProfile**: User management and detailed profiles
- **Resume**: File storage with embeddings and parsed data
- **Job/Company**: Rich job data with company information
- **JobCluster**: ML cluster data with centroids
- **UserScore**: Individual and cluster-based scoring

### Background Processing
- **APScheduler**: Automated task scheduling
- **JobSpy Integration**: Multi-platform job scraping (LinkedIn, Indeed, Glassdoor, etc.)
- **Database Optimization**: Efficient data storage and retrieval

## Job Scraping with JobSpy

### Supported Platforms
The JobSpy library enables scraping from multiple job boards:
- LinkedIn
- Indeed
- Glassdoor
- ZipRecruiter
- SimplyHired
- And more...

### Configuration
Configure job scraping parameters in your environment:

```env
# Job scraping settings
SCRAPE_INTERVAL_HOURS=1
MAX_JOBS_PER_SCRAPE=100
JOB_SEARCH_TERMS=software engineer,data scientist,product manager
JOB_LOCATIONS=United States,Remote
```

### Usage Example
```python
# JobSpy scraper configuration
from python_jobspy import scrape_jobs

jobs = scrape_jobs(
    site_name=["indeed", "linkedin", "glassdoor"],
    search_term="software engineer",
    location="San Francisco, CA",
    results_wanted=50,
    hours_old=72,
    country_indeed='USA'
)
```

## Configuration

### Scoring Weights
Adjust the importance of different resume sections:

```env
EXPERIENCE_WEIGHT=0.3
SKILLS_WEIGHT=0.25
EDUCATION_WEIGHT=0.2
PROJECTS_WEIGHT=0.15
CERTIFICATIONS_WEIGHT=0.1
```

### Clustering Parameters
```env
NUM_CLUSTERS=1000
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
```

### File Upload
```env
MAX_FILE_SIZE=10485760  # 10MB
UPLOAD_DIR=uploads
```

## Deployment

### Production Considerations
1. **Security**: Change default SECRET_KEY and use environment variables
2. **Database**: Use production PostgreSQL with connection pooling
3. **File Storage**: Consider cloud storage (AWS S3, Google Cloud Storage)
4. **Monitoring**: Add logging, metrics, and health checks
5. **Scaling**: Use container orchestration (Docker, Kubernetes)
6. **Rate Limiting**: Implement rate limiting for job scraping to avoid blocking

### Docker Deployment
```dockerfile
FROM python:3.9

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## Dependencies

### Core Dependencies
```txt
fastapi>=0.104.0
uvicorn[standard]>=0.24.0
sqlalchemy>=2.0.0
psycopg2-binary>=2.9.0
python-multipart>=0.0.6
python-jose[cryptography]>=3.3.0
passlib[bcrypt]>=1.7.4
python-jobspy>=1.1.0
google-generativeai>=0.3.0
sentence-transformers>=2.2.0
scikit-learn>=1.3.0
apscheduler>=3.10.0
pandas>=2.0.0
numpy>=1.24.0
```

## Monitoring & Maintenance

### System Health
- Check `/health` endpoint for basic health status
- Monitor database connections and query performance
- Track job scraping success rates and platform availability
- Monitor clustering model performance

### Regular Maintenance
- Run cluster recalculation weekly for better accuracy
- Clean up old resume files and inactive jobs
- Monitor and optimize database performance
- Update ML models and embeddings as needed
- Monitor JobSpy library updates for new features

### Logging & Debugging
- Job scraping logs with success/failure rates
- AI parsing accuracy metrics
- Database query performance monitoring
- User activity and engagement tracking

## Troubleshooting

### Common Issues
1. **JobSpy Scraping Errors**: Check internet connection and platform availability
2. **Gemini AI Timeouts**: Verify API key and quota limits
3. **Database Connection Issues**: Ensure PostgreSQL is running and credentials are correct
4. **Clustering Performance**: Consider reducing number of clusters for smaller datasets

### Performance Optimization
- Use database indexes for frequently queried fields
- Implement caching for expensive operations
- Optimize embedding generation and storage
- Monitor and tune job scraping frequency

## Contributing

1. Fork the repository
2. Create a feature branch
3. Implement changes with tests
4. Submit a pull request

## License

This project is licensed under the MIT License.