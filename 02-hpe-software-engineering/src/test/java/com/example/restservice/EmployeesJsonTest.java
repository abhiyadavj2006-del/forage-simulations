package com.example.restservice;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

class EmployeesJsonTest {

    @Test
    void employeesSerializesUnderEmployeesKey() throws Exception {
        EmployeeManager manager = new EmployeeManager();
        String json = new ObjectMapper().writeValueAsString(manager.getEmployees());
        JsonNode root = new ObjectMapper().readTree(json);
        assertTrue(root.has("Employees"));
        assertEquals(4, root.get("Employees").size());
        assertEquals("E001", root.get("Employees").get(0).get("employee_id").asText());
        assertEquals("Aarav", root.get("Employees").get(0).get("first_name").asText());
    }
}
