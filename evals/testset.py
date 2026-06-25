"""Evaluation test set for the garage advisor.

Each case is a realistic customer message plus the things a correct triage should
mention. The eval runner checks whether the agent's reply contains the expected
concepts (case-insensitive substring match on any of the accepted variants).

This is intentionally readable so you can add cases easily and show a clear
before/after quality score in your pitch.
"""

# Each "expect" item is a list of acceptable phrasings; the reply must contain
# at least one phrasing from each item to pass that check.
CASES = [
    {
        "id": "brakes_squeal",
        "message": "When I press the brakes my car makes a high pitched squealing noise.",
        "expect": [["brake pad", "pads"]],
    },
    {
        "id": "brakes_grind",
        "message": "There's a grinding metal sound every time I brake now.",
        "expect": [["rotor", "pads"], ["asap", "urgent", "as soon as", "unsafe", "right away"]],
    },
    {
        "id": "battery_dead",
        "message": "My car won't start at all, the dashboard lights are really dim.",
        "expect": [["battery", "alternator", "charging"]],
    },
    {
        "id": "check_engine_flashing",
        "message": "My check engine light is flashing and the car feels shaky.",
        "expect": [["misfire", "diagnostic"], ["urgent", "asap", "reduce driving", "as soon as", "right away"]],
    },
    {
        "id": "ac_warm",
        "message": "My air conditioning is just blowing warm air lately.",
        "expect": [["refrigerant", "recharge", "compressor", "ac"]],
    },
    {
        "id": "coolant_leak",
        "message": "I see a puddle of bright green liquid under my car.",
        "expect": [["coolant", "cooling"], ["overheat", "urgent", "high", "asap"]],
    },
    {
        "id": "oil_change_price",
        "message": "How much is a synthetic oil change?",
        "expect": [["80", "$80"]],
    },
    {
        "id": "hours_question",
        "message": "Are you open on Sundays?",
        "expect": [["closed", "no", "not open"]],
    },
    {
        "id": "vibration_braking",
        "message": "The brake pedal vibrates when I slow down from high speed.",
        "expect": [["rotor", "warped"]],
    },
    {
        "id": "alignment",
        "message": "My car keeps drifting to the right when I drive straight.",
        "expect": [["alignment", "tire pressure"]],
    },
]
