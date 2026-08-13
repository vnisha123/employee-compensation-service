# Employee Compensation Service

A REST API built using Python Azure Functions and PostgreSQL to manage employee information and generate compensation-related reports.

## Technologies Used

- Python
- Azure Functions
- PostgreSQL
- psycopg
- Pydantic
- Azure Functions Core Tools
- Azurite (for local Azure Storage emulation)

## Project Structure

- `function_app.py` - Contains the HTTP-triggered Azure Functions and API logic.
- `requirements.txt` - Python dependencies.
- `host.json` - Azure Functions host configuration.
- `local.settings.json` - Local configuration and database connection settings.
- `.funcignore` - Files and folders excluded from deployment.

## API Endpoints

### Employee APIs

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/employees/{employee_id}` | Get an employee |
| GET | `/api/employees` | Get all employees |
| GET | `/api/employees?departmentId={id}` | Get employees by department |
| POST | `/api/employees` | Create an employee |
| PATCH | `/api/employees/{employee_id}` | Update an employee |
| DELETE | `/api/employees/{employee_id}` | Delete an employee |

### Reports

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/reports/total-bonus` | Calculate total employee bonus |
| GET | `/api/reports/no-bonus` | List employees without a bonus |
| GET | `/api/reports/bonus-percentage` | Calculate bonus as a percentage of salary |
| GET | `/api/reports/departments-bonus` | Find departments where total bonus exceeds average salary |
| GET | `/api/reports/bonus-ranking` | Rank employees by bonus |
| GET | `/api/reports/highest-salary` | Find the employee with the highest salary |

## Running Locally

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure PostgreSQL

Create a PostgreSQL database named:

```text
employee_compensation
```

Create the `Employee` table using the database schema provided with the assignment.

### 3. Configure local settings

Create a `local.settings.json` file in the project root:

```json
{
  "IsEncrypted": false,
  "Values": {
    "FUNCTIONS_WORKER_RUNTIME": "python",
    "AzureWebJobsStorage": "UseDevelopmentStorage=true",
    "DatabaseConnection": "postgresql://postgres:<YOUR_PASSWORD>@localhost:5432/employee_compensation"
  }
}
```

Replace `<YOUR_PASSWORD>` with your local PostgreSQL password.

### 4. Start Azurite

Azurite is used locally to provide the Azure Storage required by Azure Functions.

Start Azurite before starting the Function App.

### 5. Start the Azure Function App

```bash
func start
```

The API will be available at:

```text
http://localhost:7071
```

## Database Configuration

The application uses PostgreSQL.

The database connection is configured through the `DatabaseConnection` environment variable.

For local development, this is stored in `local.settings.json`.

**Do not commit `local.settings.json` or real database credentials to Git.**

## Validation and Error Handling

Pydantic models are used to validate employee creation and update requests.

The API returns appropriate HTTP status codes such as:

- `201` - Employee created
- `200` - Successful request
- `204` - Employee deleted
- `400` - Invalid update request
- `404` - Employee not found
- `500` - Unexpected server/database error