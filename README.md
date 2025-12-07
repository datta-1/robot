# Robot Management API

A comprehensive REST API for managing robots, their status, and activity logs. Built with FastAPI, SQLAlchemy, and includes authentication, database support, and Docker containerization.

## 🚀 Features

### Core Features
- ✅ **Robot Registration API** - Create robots with ID, name, type, and status
- ✅ **Robot Status Update API** - Update battery %, location, mode (idle/charging/active), and error states
- ✅ **Robot Retrieval APIs** - Get all robots or specific robot details
- ✅ **Robot Logs API** - Create and retrieve activity logs and errors
- ✅ **Error Handling** - Proper HTTP status codes and JSON error messages

### Bonus Features Implemented
- 🔐 **JWT Authentication** - Secure API with token-based authentication
- 💾 **SQLite Database** - Persistent data storage (supports MySQL/PostgreSQL)
- 🐳 **Docker Support** - Complete containerization with Dockerfile and docker-compose
- 📝 **Auto-generated API Documentation** - Interactive Swagger UI and ReDoc

## 📁 Project Structure

```
robot-management-api/
├── app/
│   ├── __init__.py          # Package initialization
│   ├── main.py              # FastAPI application and endpoints
│   ├── models.py            # SQLAlchemy database models
│   ├── schemas.py           # Pydantic schemas for validation
│   ├── database.py          # Database configuration
│   ├── crud.py              # Database operations (Create, Read, Update, Delete)
│   └── auth.py              # Authentication and JWT handling
├── Dockerfile               # Docker container configuration
├── docker-compose.yml       # Docker Compose orchestration
├── requirements.txt         # Python dependencies
├── .env.example            # Environment variables template
├── .gitignore              # Git ignore rules
└── README.md               # This file
```

## 🛠️ Installation & Setup

### Option 1: Using Docker (Recommended)

1. **Clone or navigate to the project directory**
   ```bash
   cd robot-management-api
   ```

2. **Build and run with Docker Compose**
   ```bash
   docker-compose up --build
   ```

3. **Access the API**
   - API: http://localhost:8000
   - Interactive Docs: http://localhost:8000/docs
   - Alternative Docs: http://localhost:8000/redoc

### Option 2: Local Development

1. **Create a virtual environment**
   ```bash
   python -m venv venv
   
   # Windows
   .\venv\Scripts\activate
   
   # Linux/Mac
   source venv/bin/activate
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables (optional)**
   ```bash
   cp .env.example .env
   # Edit .env file with your configuration
   ```

4. **Run the application**
   ```bash
   uvicorn app.main:app --reload
   ```

5. **Access the API**
   - API: http://localhost:8000
   - Interactive Docs: http://localhost:8000/docs

## 📖 API Documentation

### Authentication

#### Register a New User
```http
POST /auth/register
Content-Type: application/json

{
  "username": "admin",
  "password": "secure_password"
}
```

#### Login
```http
POST /auth/login
Content-Type: application/json

{
  "username": "admin",
  "password": "secure_password"
}

Response:
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**Note:** Include the token in subsequent requests:
```http
Authorization: Bearer <your_access_token>
```

### Robot Management

#### Create a Robot
```http
POST /robots
Authorization: Bearer <token>
Content-Type: application/json

{
  "robot_id": "ROBOT-001",
  "name": "Warehouse Bot Alpha",
  "type": "warehouse",
  "status": "online"
}
```

#### Get All Robots
```http
GET /robots
Authorization: Bearer <token>

Query Parameters:
- skip: int (default: 0) - Pagination offset
- limit: int (default: 100) - Maximum results
```

#### Get Specific Robot
```http
GET /robots/{robot_id}
Authorization: Bearer <token>

Example: GET /robots/ROBOT-001
```

#### Update Robot Status
```http
PUT /robots/{robot_id}/status
Authorization: Bearer <token>
Content-Type: application/json

{
  "battery_percent": 75.5,
  "location": "Warehouse Section A",
  "mode": "active",
  "error_state": null,
  "status": "online"
}

Note: All fields are optional - only send what needs updating
```

**Robot Modes:**
- `idle` - Robot is standing by
- `charging` - Robot is charging battery
- `active` - Robot is performing tasks

#### Delete a Robot
```http
DELETE /robots/{robot_id}
Authorization: Bearer <token>
```

### Robot Logs

#### Create a Log Entry
```http
POST /robots/{robot_id}/logs
Authorization: Bearer <token>
Content-Type: application/json

{
  "robot_id": "ROBOT-001",
  "log_type": "activity",
  "message": "Started package delivery task"
}
```

**Log Types:**
- `info` - General information
- `warning` - Warning messages
- `error` - Error messages
- `status_update` - Status change logs
- `activity` - Activity logs

#### Get Logs for a Robot
```http
GET /robots/{robot_id}/logs
Authorization: Bearer <token>

Query Parameters:
- skip: int (default: 0)
- limit: int (default: 100)
- log_type: string (optional) - Filter by log type
```

#### Get All Logs
```http
GET /logs
Authorization: Bearer <token>

Query Parameters:
- skip: int (default: 0)
- limit: int (default: 100)
- log_type: string (optional) - Filter by log type
```

### Vision Results (Placeholder)
```http
GET /vision/results
Authorization: Bearer <token>

Returns: Placeholder for future vision system integration
```

## 🧪 Testing the API

### Using the Interactive Swagger UI

1. Navigate to http://localhost:8000/docs
2. Click "Authorize" button and enter your token
3. Try out the endpoints directly in the browser

### Using cURL

```bash
# Register a user
curl -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'

# Login
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'

# Create a robot (use token from login)
curl -X POST "http://localhost:8000/robots" \
  -H "Authorization: Bearer <your_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "robot_id": "ROBOT-001",
    "name": "Warehouse Bot",
    "type": "warehouse",
    "status": "online"
  }'

# Get all robots
curl -X GET "http://localhost:8000/robots" \
  -H "Authorization: Bearer <your_token>"

# Update robot status
curl -X PUT "http://localhost:8000/robots/ROBOT-001/status" \
  -H "Authorization: Bearer <your_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "battery_percent": 85,
    "location": "Zone A",
    "mode": "active"
  }'

# Create a log
curl -X POST "http://localhost:8000/robots/ROBOT-001/logs" \
  -H "Authorization: Bearer <your_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "robot_id": "ROBOT-001",
    "log_type": "activity",
    "message": "Task completed successfully"
  }'
```

### Using PowerShell (Windows)

```powershell
# Register a user
Invoke-RestMethod -Uri "http://localhost:8000/auth/register" `
  -Method Post `
  -ContentType "application/json" `
  -Body '{"username":"admin","password":"admin123"}'

# Login
$response = Invoke-RestMethod -Uri "http://localhost:8000/auth/login" `
  -Method Post `
  -ContentType "application/json" `
  -Body '{"username":"admin","password":"admin123"}'

$token = $response.access_token

# Create a robot
Invoke-RestMethod -Uri "http://localhost:8000/robots" `
  -Method Post `
  -Headers @{Authorization="Bearer $token"} `
  -ContentType "application/json" `
  -Body '{"robot_id":"ROBOT-001","name":"Warehouse Bot","type":"warehouse","status":"online"}'

# Get all robots
Invoke-RestMethod -Uri "http://localhost:8000/robots" `
  -Headers @{Authorization="Bearer $token"}
```

## 🔒 Security

- **JWT Authentication**: All endpoints (except auth) require valid JWT token
- **Password Hashing**: Passwords are hashed using bcrypt
- **Environment Variables**: Sensitive data stored in environment variables
- **Input Validation**: Pydantic schemas validate all input data

**Production Security Checklist:**
- [ ] Change `SECRET_KEY` in `.env` to a strong random value
- [ ] Use HTTPS in production
- [ ] Configure CORS appropriately
- [ ] Use a production database (PostgreSQL/MySQL)
- [ ] Enable rate limiting
- [ ] Set up proper logging and monitoring

## 🗄️ Database

### Default: SQLite
- Database file: `robot_management.db`
- No additional setup required
- Suitable for development and testing

### Switching to PostgreSQL
Update `DATABASE_URL` in `.env`:
```
DATABASE_URL=postgresql://user:password@localhost/robot_db
```

Install PostgreSQL driver:
```bash
pip install psycopg2-binary
```

### Switching to MySQL
Update `DATABASE_URL` in `.env`:
```
DATABASE_URL=mysql://user:password@localhost/robot_db
```

Install MySQL driver:
```bash
pip install pymysql
```

## 🔧 Configuration

Environment variables (`.env` file):

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | Database connection string | `sqlite:///./robot_management.db` |
| `SECRET_KEY` | JWT secret key | `your-secret-key-change-this-in-production` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token expiration time | `60` |

## 📊 Response Codes

| Code | Description |
|------|-------------|
| `200` | OK - Request succeeded |
| `201` | Created - Resource created successfully |
| `204` | No Content - Resource deleted successfully |
| `400` | Bad Request - Invalid input data |
| `401` | Unauthorized - Invalid or missing token |
| `404` | Not Found - Resource not found |
| `500` | Internal Server Error - Server error |

## 🐛 Troubleshooting

### Database locked error (SQLite)
- Make sure only one instance is running
- Restart the application

### Authentication errors
- Ensure you're including the Bearer token in headers
- Check if token has expired (default: 60 minutes)
- Re-login to get a new token

### Port already in use
```bash
# Change port in docker-compose.yml or run command:
uvicorn app.main:app --port 8001
```

## 📝 Development

### Adding New Endpoints
1. Define Pydantic schema in `schemas.py`
2. Create database model in `models.py` (if needed)
3. Add CRUD operations in `crud.py`
4. Implement endpoint in `main.py`

### Database Migrations
For production, consider using Alembic:
```bash
pip install alembic
alembic init alembic
alembic revision --autogenerate -m "Initial migration"
alembic upgrade head
```

## 📄 License

This project is provided as-is for LUKK Automation Solutions Pte Ltd.

## 👥 Author

Developed for LUKK Automation Solutions Pte Ltd  
Contact: info@lukkautomation.com

---

**Note:** This is a demonstration project showcasing REST API development with modern Python frameworks and best practices.
