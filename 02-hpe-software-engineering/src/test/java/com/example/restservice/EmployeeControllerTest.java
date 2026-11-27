package com.example.restservice;

import org.junit.jupiter.api.Test;
import org.springframework.http.ResponseEntity;

import java.util.List;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.Mockito.*;

class EmployeeControllerTest {

    @Test
    void getEmployeesReturnsManagersList() {
        EmployeeManager manager = mock(EmployeeManager.class);
        Employees employees = new Employees(List.of(
                new Employee("E001", "Aarav", "Sharma", "aarav.sharma@hpe.com", "Software Engineer")));
        when(manager.getEmployees()).thenReturn(employees);

        EmployeeController controller = new EmployeeController(manager);
        assertSame(employees, controller.getEmployees());
        verify(manager).getEmployees();
    }

    @Test
    void uploadEmployeeAddsAndReturnsSuccessMessage() {
        EmployeeManager manager = mock(EmployeeManager.class);
        EmployeeController controller = new EmployeeController(manager);
        Employee newEmployee = new Employee("E005", "Vikram", "Rao", "vikram.rao@hpe.com", "DevOps Engineer");

        ResponseEntity<String> response = controller.uploadEmployee(newEmployee);

        assertEquals(200, response.getStatusCode().value());
        assertEquals("Employee Added Successfully", response.getBody());
        verify(manager).addEmployee(newEmployee);
    }

    @Test
    void uploadEmployeePersistsInRealManager() {
        EmployeeManager manager = new EmployeeManager();
        EmployeeController controller = new EmployeeController(manager);
        controller.uploadEmployee(new Employee("E005", "Vikram", "Rao", "vikram.rao@hpe.com", "DevOps Engineer"));
        assertEquals(5, controller.getEmployees().getEmployees().size());
    }
}
