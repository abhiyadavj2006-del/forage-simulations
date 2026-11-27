package com.example.restservice;

import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

class EmployeeTest {

    @Test
    void allArgsConstructorSetsAllFields() {
        Employee e = new Employee("E001", "Aarav", "Sharma", "aarav.sharma@hpe.com", "Software Engineer");
        assertEquals("E001", e.getEmployee_id());
        assertEquals("Aarav", e.getFirst_name());
        assertEquals("Sharma", e.getLast_name());
        assertEquals("aarav.sharma@hpe.com", e.getEmail());
        assertEquals("Software Engineer", e.getTitle());
    }

    @Test
    void settersUpdateFields() {
        Employee e = new Employee();
        e.setEmployee_id("E009");
        e.setFirst_name("Meera");
        e.setLast_name("Kulkarni");
        e.setEmail("meera.kulkarni@hpe.com");
        e.setTitle("Data Analyst");
        assertEquals("E009", e.getEmployee_id());
        assertEquals("Meera", e.getFirst_name());
        assertEquals("Kulkarni", e.getLast_name());
        assertEquals("meera.kulkarni@hpe.com", e.getEmail());
        assertEquals("Data Analyst", e.getTitle());
    }
}
