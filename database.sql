CREATE TABLE Department (
    DepartmentID SERIAL PRIMARY KEY,
    DepartmentName VARCHAR(100) NOT NULL,
    Location VARCHAR(100)
);

CREATE TABLE Employee (
    EmployeeID SERIAL PRIMARY KEY,
    FirstName VARCHAR(50) NOT NULL,
    LastName VARCHAR(50) NOT NULL,
    DepartmentID INT NOT NULL,
    Salary DECIMAL(12,2) NOT NULL,
    Bonus DECIMAL(12,2),
    HireDate DATE,
    FOREIGN KEY (DepartmentID) REFERENCES Department(DepartmentID)
);

INSERT INTO Department (DepartmentName, Location)
VALUES
('Engineering', 'Pune'),
('Finance', 'Mumbai'),
('Human Resources', 'Pune'),
('Marketing', 'Bangalore');

INSERT INTO Employee
    (FirstName, LastName, DepartmentID, Salary, Bonus, HireDate)
VALUES
    ('Shrawani', 'Sharma', 1, 80000.00, 8000.00, '2022-01-10'),
    ('Priyanka', 'Patel', 1, 70000.00, NULL, '2023-03-15'),
    ('Ram', 'Mehta', 2, 90000.00, 5000.00, '2021-07-20'),
    ('Samruddhi', 'Desai', 3, 60000.00, NULL, '2024-02-01'),
    ('Vikram', 'Joshi', 4, 75000.00, 10000.00, '2020-11-05');