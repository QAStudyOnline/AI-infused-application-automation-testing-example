package com.demo.e2e.client.dto;

import com.fasterxml.jackson.annotation.JsonProperty;

public record ErrorResponse(
        @JsonProperty("detail") String detail
) {
}
