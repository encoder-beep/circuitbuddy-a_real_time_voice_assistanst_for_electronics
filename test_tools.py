from tools import lookup_component, resistor_value

assert resistor_value(["brown", "black", "red"])["say"] == \
    "The resistance is 1 kilo-ohm. What is the fourth colour band?"
assert resistor_value(["yellow", "violet", "red", "gold"])["say"] == \
    "The resistance is 4.7 kilo-ohm, plus or minus 5 percent."
assert resistor_value(["brown", "black", "black"])["ohms"] == 10
assert lookup_component("ne 555")["found"]
print("All tests passed")
