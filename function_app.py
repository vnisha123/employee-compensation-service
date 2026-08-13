import azure.functions as func
import json
import logging
import os
import psycopg
from datetime import date
from pydantic import BaseModel, ValidationError

app = func.FunctionApp()

class EmployeeCreate(BaseModel):
    firstName: str
    lastName: str
    departmentId: int
    salary: float
    bonus: float | None = None
    hireDate: date


class EmployeeUpdate(BaseModel):
    firstName: str | None = None
    lastName: str | None = None
    departmentId: int | None = None
    salary: float | None = None
    bonus: float | None = None
    hireDate: date | None = None

@app.route(route="hello", methods=["GET"])
def hello(req: func.HttpRequest) -> func.HttpResponse:
    return func.HttpResponse("Hello from Azure Functions!")


@app.route(route="employees", methods=["POST"])
def create_employee(req: func.HttpRequest) -> func.HttpResponse:
    try:
        data = req.get_json()
        employee = EmployeeCreate(**data)

        first_name = employee.firstName
        last_name = employee.lastName
        department_id = employee.departmentId
        salary = employee.salary
        bonus = employee.bonus
        hire_date = employee.hireDate

        connection_string = os.environ["DatabaseConnection"]

        with psycopg.connect(connection_string) as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO Employee
                    (FirstName, LastName, DepartmentID, Salary, Bonus, HireDate)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    RETURNING EmployeeID
                    """,
                    (
                        first_name,
                        last_name,
                        department_id,
                        salary,
                        bonus,
                        hire_date,
                    ),
                )

                employee_id = cursor.fetchone()[0]

        return func.HttpResponse(
            json.dumps({
                "message": "Employee created successfully",
                "employeeId": employee_id
            }),
            status_code=201,
            mimetype="application/json",
        )

    except ValidationError as e:
        return func.HttpResponse(
            json.dumps({
                "error": "Invalid employee data",
                "details": e.errors()
            }),
            status_code=400,
            mimetype="application/json",
        )

    except Exception:
        logging.exception("Error creating employee")
        return func.HttpResponse(
            "Unable to create employee.",
            status_code=500,
        )
    

@app.route(route="employees/{employee_id}", methods=["GET"])
def get_employee(req: func.HttpRequest) -> func.HttpResponse:
    try:
        employee_id = req.route_params.get("employee_id")

        connection_string = os.environ["DatabaseConnection"]

        with psycopg.connect(connection_string) as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT
                        EmployeeID,
                        FirstName,
                        LastName,
                        DepartmentID,
                        Salary,
                        Bonus,
                        HireDate
                    FROM Employee
                    WHERE EmployeeID = %s
                    """,
                    (employee_id,),
                )

                row = cursor.fetchone()

        if row is None:
            return func.HttpResponse(
                json.dumps({
                    "error": "Employee not found"
                }),
                status_code=404,
                mimetype="application/json",
            )

        employee = {
            "employeeId": row[0],
            "firstName": row[1],
            "lastName": row[2],
            "departmentId": row[3],
            "salary": float(row[4]),
            "bonus": float(row[5]) if row[5] is not None else None,
            "hireDate": row[6].isoformat(),
        }

        return func.HttpResponse(
            json.dumps(employee),
            status_code=200,
            mimetype="application/json",
        )

    except Exception:
        logging.exception("Error retrieving employee")
        return func.HttpResponse(
            "Unable to retrieve employee.",
            status_code=500,
        )


@app.route(route="employees", methods=["GET"])
def list_employees(req: func.HttpRequest) -> func.HttpResponse:
    try:
        department_id = req.params.get("departmentId")

        connection_string = os.environ["DatabaseConnection"]

        with psycopg.connect(connection_string) as conn:
            with conn.cursor() as cursor:

                if department_id is not None:
                    cursor.execute(
                        """
                        SELECT
                            EmployeeID,
                            FirstName,
                            LastName,
                            DepartmentID,
                            Salary,
                            Bonus,
                            HireDate
                        FROM Employee
                        WHERE DepartmentID = %s
                        ORDER BY EmployeeID
                        """,
                        (department_id,),
                    )
                else:
                    cursor.execute(
                        """
                        SELECT
                            EmployeeID,
                            FirstName,
                            LastName,
                            DepartmentID,
                            Salary,
                            Bonus,
                            HireDate
                        FROM Employee
                        ORDER BY EmployeeID
                        """
                    )

                rows = cursor.fetchall()

        employees = []

        for row in rows:
            employees.append({
                "employeeId": row[0],
                "firstName": row[1],
                "lastName": row[2],
                "departmentId": row[3],
                "salary": float(row[4]),
                "bonus": float(row[5]) if row[5] is not None else None,
                "hireDate": row[6].isoformat(),
            })

        return func.HttpResponse(
            json.dumps(employees),
            status_code=200,
            mimetype="application/json",
        )

    except Exception:
        logging.exception("Error retrieving employees")
        return func.HttpResponse(
            "Unable to retrieve employees.",
            status_code=500,
        )

@app.route(route="employees/{employee_id}", methods=["PATCH"])
def update_employee(req: func.HttpRequest) -> func.HttpResponse:
    try:
        employee_id = req.route_params.get("employee_id")

        data = req.get_json()
        employee = EmployeeUpdate(**data)

        updates = employee.model_dump(exclude_unset=True)

        if not updates:
            return func.HttpResponse(
                json.dumps({"error": "No fields provided for update."}),
                status_code=400,
                mimetype="application/json",
            )

        set_clauses = []
        values = []

        field_mapping = {
            "firstName": "FirstName",
            "lastName": "LastName",
            "departmentId": "DepartmentID",
            "salary": "Salary",
            "bonus": "Bonus",
            "hireDate": "HireDate",
        }

        for field, value in updates.items():
            set_clauses.append(f"{field_mapping[field]} = %s")
            values.append(value)

        values.append(employee_id)

        query = f"""
            UPDATE Employee
            SET {", ".join(set_clauses)}
            WHERE EmployeeID = %s
        """

        connection_string = os.environ["DatabaseConnection"]

        with psycopg.connect(connection_string) as conn:
            with conn.cursor() as cursor:
                cursor.execute(query, values)

                if cursor.rowcount == 0:
                    return func.HttpResponse(
                        json.dumps({"error": "Employee not found."}),
                        status_code=404,
                        mimetype="application/json",
                    )

        return func.HttpResponse(
            json.dumps({
                "message": "Employee updated successfully",
                "employeeId": int(employee_id),
            }),
            status_code=200,
            mimetype="application/json",
        )

    except ValidationError as e:
        return func.HttpResponse(
            json.dumps({
                "error": "Invalid employee data",
                "details": e.errors()
            }),
            status_code=400,
            mimetype="application/json",
        )

    except Exception:
        logging.exception("Error updating employee")
        return func.HttpResponse(
            "Unable to update employee.",
            status_code=500,
        )


@app.route(route="employees/{employee_id}", methods=["DELETE"])
def delete_employee(req: func.HttpRequest) -> func.HttpResponse:
    try:
        employee_id = req.route_params.get("employee_id")

        connection_string = os.environ["DatabaseConnection"]

        with psycopg.connect(connection_string) as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    DELETE FROM Employee
                    WHERE EmployeeID = %s
                    """,
                    (employee_id,),
                )

                if cursor.rowcount == 0:
                    return func.HttpResponse(
                        json.dumps({"error": "Employee not found."}),
                        status_code=404,
                        mimetype="application/json",
                    )

        return func.HttpResponse(status_code=204)

    except Exception:
        logging.exception("Error deleting employee")
        return func.HttpResponse(
            "Unable to delete employee.",
            status_code=500,
        )
    


##################

@app.route(route="reports/total-bonus", methods=["GET"])
def total_bonus(req: func.HttpRequest) -> func.HttpResponse:
    try:
        connection_string = os.environ["DatabaseConnection"]

        with psycopg.connect(connection_string) as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT COALESCE(SUM(Bonus), 0)
                    FROM Employee
                    """
                )

                total_bonus = cursor.fetchone()[0]

        return func.HttpResponse(
            json.dumps({
                "totalBonus": float(total_bonus)
            }),
            status_code=200,
            mimetype="application/json",
        )

    except Exception:
        logging.exception("Error calculating total bonus")
        return func.HttpResponse(
            "Unable to calculate total bonus.",
            status_code=500,
        )


@app.route(route="reports/no-bonus", methods=["GET"])
def employees_without_bonus(req: func.HttpRequest) -> func.HttpResponse:
    try:
        connection_string = os.environ["DatabaseConnection"]

        with psycopg.connect(connection_string) as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT
                        EmployeeID,
                        FirstName,
                        LastName,
                        DepartmentID,
                        Salary,
                        HireDate
                    FROM Employee
                    WHERE Bonus IS NULL
                    ORDER BY EmployeeID
                    """
                )

                rows = cursor.fetchall()

        employees = []

        for row in rows:
            employees.append({
                "employeeId": row[0],
                "firstName": row[1],
                "lastName": row[2],
                "departmentId": row[3],
                "salary": float(row[4]),
                "hireDate": row[5].isoformat(),
            })

        return func.HttpResponse(
            json.dumps(employees),
            status_code=200,
            mimetype="application/json",
        )

    except Exception:
        logging.exception("Error retrieving employees without bonus")
        return func.HttpResponse(
            "Unable to retrieve employees without bonus.",
            status_code=500,
        )


@app.route(route="reports/bonus-percentage", methods=["GET"])
def bonus_percentage(req: func.HttpRequest) -> func.HttpResponse:
    try:
        connection_string = os.environ["DatabaseConnection"]

        with psycopg.connect(connection_string) as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT
                        EmployeeID,
                        FirstName,
                        LastName,
                        Salary,
                        Bonus,
                        ROUND((Bonus / Salary) * 100, 2) AS BonusPercentage
                    FROM Employee
                    WHERE Bonus IS NOT NULL
                    ORDER BY EmployeeID
                    """
                )

                rows = cursor.fetchall()

        employees = []

        for row in rows:
            employees.append({
                "employeeId": row[0],
                "firstName": row[1],
                "lastName": row[2],
                "salary": float(row[3]),
                "bonus": float(row[4]),
                "bonusPercentage": float(row[5]),
            })

        return func.HttpResponse(
            json.dumps(employees),
            status_code=200,
            mimetype="application/json",
        )

    except Exception:
        logging.exception("Error calculating bonus percentage")
        return func.HttpResponse(
            "Unable to calculate bonus percentage.",
            status_code=500,
        )


@app.route(route="reports/departments-bonus", methods=["GET"])
def departments_bonus(req: func.HttpRequest) -> func.HttpResponse:
    try:
        connection_string = os.environ["DatabaseConnection"]

        with psycopg.connect(connection_string) as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT
                        DepartmentID,
                        SUM(COALESCE(Bonus, 0)) AS TotalBonus,
                        AVG(Salary) AS AverageSalary
                    FROM Employee
                    GROUP BY DepartmentID
                    HAVING SUM(COALESCE(Bonus, 0)) > AVG(Salary)
                    ORDER BY DepartmentID
                    """
                )

                rows = cursor.fetchall()

        departments = []

        for row in rows:
            departments.append({
                "departmentId": row[0],
                "totalBonus": float(row[1]),
                "averageSalary": float(row[2]),
            })

        return func.HttpResponse(
            json.dumps(departments),
            status_code=200,
            mimetype="application/json",
        )

    except Exception:
        logging.exception("Error finding departments by bonus")
        return func.HttpResponse(
            "Unable to calculate department bonus report.",
            status_code=500,
        )


@app.route(route="reports/bonus-ranking", methods=["GET"])
def bonus_ranking(req: func.HttpRequest) -> func.HttpResponse:
    try:
        connection_string = os.environ["DatabaseConnection"]

        with psycopg.connect(connection_string) as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT
                        EmployeeID,
                        FirstName,
                        LastName,
                        Salary,
                        Bonus
                    FROM Employee
                    ORDER BY Bonus DESC NULLS LAST, EmployeeID
                    """
                )

                rows = cursor.fetchall()

        employees = []

        for position, row in enumerate(rows, start=1):
            employees.append({
                "rank": position,
                "employeeId": row[0],
                "firstName": row[1],
                "lastName": row[2],
                "salary": float(row[3]),
                "bonus": float(row[4]) if row[4] is not None else None,
            })

        return func.HttpResponse(
            json.dumps(employees),
            status_code=200,
            mimetype="application/json",
        )

    except Exception:
        logging.exception("Error ranking employees by bonus")
        return func.HttpResponse(
            "Unable to calculate bonus ranking.",
            status_code=500,
        )


@app.route(route="reports/highest-salary", methods=["GET"])
def highest_salary_report(req: func.HttpRequest) -> func.HttpResponse:
    try:
        connection_string = os.environ["DatabaseConnection"]

        with psycopg.connect(connection_string) as conn:
            with conn.cursor() as cursor:

                # Employee with the highest base salary
                cursor.execute(
                    """
                    SELECT
                        EmployeeID,
                        FirstName,
                        LastName,
                        Salary
                    FROM Employee
                    ORDER BY Salary DESC, EmployeeID
                    LIMIT 1
                    """
                )

                highest_salary_employee = cursor.fetchone()

                # Employee with the highest total compensation
                cursor.execute(
                    """
                    SELECT
                        EmployeeID
                    FROM Employee
                    ORDER BY (Salary + COALESCE(Bonus, 0)) DESC, EmployeeID
                    LIMIT 1
                    """
                )

                highest_compensation_employee = cursor.fetchone()

        if highest_salary_employee is None:
            return func.HttpResponse(
                json.dumps({"error": "No employees found."}),
                status_code=404,
                mimetype="application/json",
            )

        same_employee = (
            highest_salary_employee[0] == highest_compensation_employee[0]
        )

        result = {
            "highestSalaryEmployee": {
                "employeeId": highest_salary_employee[0],
                "firstName": highest_salary_employee[1],
                "lastName": highest_salary_employee[2],
                "salary": float(highest_salary_employee[3]),
            },
            "alsoHighestTotalCompensation": same_employee,
        }

        return func.HttpResponse(
            json.dumps(result),
            status_code=200,
            mimetype="application/json",
        )

    except Exception:
        logging.exception("Error calculating highest salary report")
        return func.HttpResponse(
            "Unable to calculate highest salary report.",
            status_code=500,
        )