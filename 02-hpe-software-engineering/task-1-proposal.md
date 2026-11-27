# HPE Software Engineering — Task 1: Proposal for a RESTful Web Service

## Objective

This proposal outlines the design of a RESTful web service to manage a list of employees, built with Java Spring Boot and hosted on the HPE GreenLake Cloud Platform, which will provide secure private-cloud storage for employee data.

## Technology Choices

Java Spring Boot will be used to build the service because it allows us to create a standalone, production-ready application quickly, with an embedded web server, auto-configuration and built-in support for REST controllers, JSON serialisation and validation. HPE GreenLake will host the data on a private cloud server, keeping sensitive employee information inside HPE's own infrastructure while giving us cloud-style scalability and pay-as-you-go capacity.

## Data Model

Each employee record will contain five fields: first_name, last_name, employee_id (a unique identifier for each employee), email and title. The employee_id will be the primary key, and email addresses will be validated for correct format and uniqueness before a record is saved.

## API Design

The service will expose the following endpoints under /api/employees:

- GET /api/employees — returns the full list of employees.
- POST /api/employees — creates a new employee from a JSON body; returns 201 Created with the new record.
- GET /api/employees/{employee_id} — returns one employee.
- PUT /api/employees/{employee_id} — updates an existing employee's details.
- DELETE /api/employees/{employee_id} — removes an employee; returns 204 No Content.

All requests and responses will use JSON. Standard HTTP status codes will signal success and errors (200 OK, 201 Created, 400 Bad Request for invalid data, 404 Not Found for an unknown employee_id).

## Architecture

The application will follow a layered design: a controller layer handling HTTP requests, a service layer containing the business rules (such as validation and duplicate checks), and a repository layer that persists data to the GreenLake private cloud. This separation keeps the code testable and easy to extend — for example, adding search or pagination later would only touch the service and controller layers.

## Security and Reliability

Access to the API will be restricted to authorised internal users, data will be encrypted in transit and at rest on GreenLake, and input validation will protect against malformed or duplicate records. Unit tests will cover each endpoint so the service can be verified before deployment.
