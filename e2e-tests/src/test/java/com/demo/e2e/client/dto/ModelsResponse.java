package com.demo.e2e.client.dto;

import com.fasterxml.jackson.annotation.JsonProperty;

import java.util.List;

public record ModelsResponse(
        @JsonProperty("models") List<String> models
) {
}
