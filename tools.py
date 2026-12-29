"""Deterministic electronics tools. No LLM maths happens here."""
from decimal import Decimal

DIGITS = dict(black=0, brown=1, red=2, orange=3, yellow=4, green=5,
              blue=6, violet=7, grey=8, white=9)
MULT = {c: Decimal(10) ** n for c, n in DIGITS.items()}
MULT.update(gold=Decimal("0.1"), silver=Decimal("0.01"))
TOL = dict(brown="1", red="2", green="0.5", blue="0.25", violet="0.1",
           grey="0.05", gold="5", silver="10")
ALIAS = dict(gray="grey", purple="violet", golden="gold")

def spoken_ohms(value: Decimal) -> str:
    for size, unit in ((10**9, "giga-ohm"), (10**6, "mega-ohm"), (10**3, "kilo-ohm")):
        if value >= size:
            value, name = value / size, unit
            break
    else:
        name = "ohm"
    text = f"{value:f}"
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return f"{text} {name}" + ("s" if name == "ohm" and text != "1" else "")

def resistor_value(bands: list[str]) -> dict:
    b = [ALIAS.get(x.strip().lower(), x.strip().lower()) for x in bands]
    if len(b) not in (3, 4):
        return {"say": "I can read three or four bands. Please say them in order."}
    if b[0] not in DIGITS or b[0] == "black" or b[1] not in DIGITS or b[2] not in MULT \
            or (len(b) == 4 and b[3] not in TOL):
        return {"say": "Those colours don't make a valid code. Please repeat them in order."}
    value = (DIGITS[b[0]] * 10 + DIGITS[b[1]]) * MULT[b[2]]
    say = f"The resistance is {spoken_ohms(value)}"
    if len(b) == 3:
        say += ". What is the fourth colour band?"
    else:
        say += f", plus or minus {TOL[b[3]]} percent."
    return {"ohms": float(value), "tolerance_percent": float(TOL[b[3]]) if len(b) == 4 else 20.0,
            "say": say}

COMPONENTS = {
    "NE555": {"type": "timer IC", "supply": "4.5 to 16 volts", "max_output": "200 milliamps",
              "pins": "1 ground, 2 trigger, 3 output, 4 reset, 5 control, 6 threshold, 7 discharge, 8 VCC"},
    "LM358": {"type": "dual op-amp", "supply": "3 to 32 volts",
              "pins": "1 output A, 2 inverting A, 3 non-inverting A, 4 ground, 5 non-inverting B, 6 inverting B, 7 output B, 8 VCC"},
    "2N2222": {"type": "NPN transistor", "max_vce": "30 volts (40 for the A version)", "max_ic": "800 milliamps",
               "pins": "metal can: 1 emitter, 2 base, 3 collector. Plastic versions vary, check the datasheet"},
    "BC547": {"type": "NPN transistor", "max_vce": "45 volts", "max_ic": "100 milliamps",
              "pins": "flat face toward you, legs down: collector, base, emitter"},
    "7805": {"type": "5 volt linear regulator", "max_output": "about 1 amp with heat sinking",
             "pins": "1 input, 2 ground, 3 output"},
    "LM317": {"type": "adjustable regulator", "output": "1.25 to 37 volts", "max_output": "1.5 amps",
              "pins": "1 adjust, 2 output, 3 input"},
}
ALIASES = {"555": "NE555", "358": "LM358", "2N2222A": "2N2222", "LM7805": "7805", "317": "LM317"}

def lookup_component(part_number: str) -> dict:
    key = "".join(c for c in part_number.upper() if c.isalnum())
    key = ALIASES.get(key, key)
    if key not in COMPONENTS:
        return {"found": False, "say": "That part isn't in my database yet."}
    return {"found": True, "part": key, **COMPONENTS[key]}
