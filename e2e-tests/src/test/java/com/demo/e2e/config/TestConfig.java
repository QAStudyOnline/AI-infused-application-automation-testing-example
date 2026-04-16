package com.demo.e2e.config;

import io.cucumber.spring.CucumberContextConfiguration;
import org.springframework.boot.test.context.SpringBootTest;

@CucumberContextConfiguration
@SpringBootTest(classes = TestApplicationConfig.class,
        webEnvironment = SpringBootTest.WebEnvironment.NONE)
public class TestConfig {
}
