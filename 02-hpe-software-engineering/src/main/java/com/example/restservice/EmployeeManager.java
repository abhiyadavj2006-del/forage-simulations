package com.example.restservice;

import java.util.ArrayList;
import java.util.List;

import org.springframework.stereotype.Component;

@Component
public class EmployeeManager {
    private final Employees employees;

    public EmployeeManager() {
        List<Employee> list = new ArrayList<>();
        list.add(new Employee("E001", "Aarav", "Sharma", "aarav.sharma@hpe.com", "Software Engineer"));
        list.add(new Employee("E002", "Priya", "Nair", "priya.nair@hpe.com", "Senior Software Engineer"));
        list.add(new Employee("E003", "Rohan", "Mehta", "rohan.mehta@hpe.com", "Engineering Manager"));
        list.add(new Employee("E004", "Sneha", "Iyer", "sneha.iyer@hpe.com", "QA Engineer"));
        this.employees = new Employees(list);
    }

    public Employees getEmployees() {
        return employees;
    }

    public void addEmployee(Employee employee) {
        employees.getEmployees().add(employee);
    }
}
