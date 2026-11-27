package com.example.restservice;

import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

class EmployeeManagerTest {

    @Test
    void seededListHasFourEmployees() {
        EmployeeManager manager = new EmployeeManager();
        assertEquals(4, manager.getEmployees().getEmployees().size());
        assertEquals("E001", manager.getEmployees().getEmployees().get(0).getEmployee_id());
    }

    @Test
    void addEmployeeGrowsListToFive() {
        EmployeeManager manager = new EmployeeManager();
        manager.addEmployee(new Employee("E005", "Vikram", "Rao", "vikram.rao@hpe.com", "DevOps Engineer"));
        assertEquals(5, manager.getEmployees().getEmployees().size());
        assertEquals("Vikram", manager.getEmployees().getEmployees().get(4).getFirst_name());
    }
}
