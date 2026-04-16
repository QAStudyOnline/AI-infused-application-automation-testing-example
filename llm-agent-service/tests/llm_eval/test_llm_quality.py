import pytest
from deepeval import assert_test
from deepeval.metrics import AnswerRelevancyMetric, GEval
from deepeval.test_case import LLMTestCase, LLMTestCaseParams

pytestmark = pytest.mark.llm_eval

COLD_WEATHER_RESPONSE = (
    "Based on the current weather in Kyiv (5°C, slight rain, 18 km/h wind, "
    "humidity 88%), here's what I recommend:\n\n"
    "- A warm waterproof jacket or raincoat to protect against rain and wind\n"
    "- Layer up with a sweater or fleece underneath\n"
    "- Long pants, preferably water-resistant\n"
    "- Closed waterproof shoes or boots\n"
    "- Bring an umbrella\n"
    "- A scarf and warm hat would also help in the cold wind"
)

HOT_WEATHER_RESPONSE = (
    "The weather in Cairo today is very hot (32°C, feels like 35°C) with "
    "clear skies and a high UV index of 9. Here's what to wear:\n\n"
    "- Light, breathable clothing like cotton or linen\n"
    "- Shorts or a light skirt and a t-shirt\n"
    "- Open-toed sandals or breathable shoes\n"
    "- Sunglasses and a wide-brimmed hat for UV protection\n"
    "- Apply sunscreen with at least SPF 30\n"
    "- Stay hydrated and carry a water bottle"
)

WINDY_WEATHER_RESPONSE = (
    "In Amsterdam today it's 10°C with strong winds at 25 km/h and gusts "
    "up to 40 km/h. Here's my recommendation:\n\n"
    "- A windbreaker or wind-resistant outer layer is essential\n"
    "- Layer with a warm sweater underneath\n"
    "- Long pants to keep warm\n"
    "- Closed shoes with good grip\n"
    "- Consider a beanie or hood for wind protection\n"
    "- Avoid umbrellas as they may flip in the wind"
)

GENERIC_CLOTHING_RESPONSE = (
    "For your trip to Barcelona, based on the current weather (22°C, partly "
    "cloudy, light breeze), I'd suggest wearing comfortable casual clothes: "
    "jeans or chinos, a t-shirt with a light cardigan for the evening, and "
    "comfortable walking shoes. The UV index is moderate so sunglasses are "
    "a good idea."
)


def test_cold_weather_clothing_quality():
    metric = GEval(
        name="ColdWeatherClothingQuality",
        criteria=(
            "Given weather data showing cold, rainy conditions (5°C, rain, 18 km/h wind), "
            "determine if the clothing recommendation is appropriate and practical. "
            "It should mention warm layers, waterproof outerwear, and closed shoes or boots."
        ),
        evaluation_params=[LLMTestCaseParams.INPUT, LLMTestCaseParams.ACTUAL_OUTPUT],
        threshold=0.5,
    )
    test_case = LLMTestCase(
        input="What should I wear in Kyiv today? Weather: 5°C, slight rain, 18 km/h wind, 88% humidity.",
        actual_output=COLD_WEATHER_RESPONSE,
    )
    assert_test(test_case, [metric])


def test_hot_weather_clothing_quality():
    metric = GEval(
        name="HotWeatherClothingQuality",
        criteria=(
            "Given weather data showing hot, sunny conditions (32°C, clear sky, UV index 9), "
            "determine if the clothing recommendation is appropriate. "
            "It should mention light clothing, sun protection (sunscreen, hat, sunglasses), "
            "and hydration advice."
        ),
        evaluation_params=[LLMTestCaseParams.INPUT, LLMTestCaseParams.ACTUAL_OUTPUT],
        threshold=0.5,
    )
    test_case = LLMTestCase(
        input="What should I wear in Cairo today? Weather: 32°C, clear sky, UV index 9, low humidity.",
        actual_output=HOT_WEATHER_RESPONSE,
    )
    assert_test(test_case, [metric])


def test_windy_weather_clothing_quality():
    metric = GEval(
        name="WindyWeatherClothingQuality",
        criteria=(
            "Given weather data showing cold and very windy conditions (10°C, 25 km/h wind, "
            "gusts 40 km/h), determine if the recommendation mentions wind protection "
            "such as a windbreaker or wind-resistant jacket."
        ),
        evaluation_params=[LLMTestCaseParams.INPUT, LLMTestCaseParams.ACTUAL_OUTPUT],
        threshold=0.5,
    )
    test_case = LLMTestCase(
        input="What should I wear in Amsterdam today? Weather: 10°C, 25 km/h wind, gusts 40 km/h.",
        actual_output=WINDY_WEATHER_RESPONSE,
    )
    assert_test(test_case, [metric])


def test_answer_relevancy():
    metric = AnswerRelevancyMetric(threshold=0.5)
    test_case = LLMTestCase(
        input="What should I wear for my trip to Barcelona?",
        actual_output=GENERIC_CLOTHING_RESPONSE,
    )
    assert_test(test_case, [metric])
