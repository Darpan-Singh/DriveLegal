import json
import re
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="DriveLegal API", version="1.0.0", description="AI-powered traffic law assistant for India and the world")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA = Path(__file__).parent / "data"

with open(DATA / "violations.json", encoding="utf-8") as f:
    violations_db = json.load(f)

with open(DATA / "state_fines.json", encoding="utf-8") as f:
    state_fines_db = json.load(f)

with open(DATA / "global_laws.json", encoding="utf-8") as f:
    global_laws_db = json.load(f)


# ── Pydantic models ──────────────────────────────────────────────────────────

class ChatRequest(BaseModel):
    message: str
    state: Optional[str] = None
    vehicle_type: Optional[str] = None

class ChallanRequest(BaseModel):
    violation_id: str
    state: Optional[str] = None
    repeat_offender: bool = False

class SearchRequest(BaseModel):
    query: str
    category: Optional[str] = None
    country: Optional[str] = "IN"


# ── Chatbot engine ────────────────────────────────────────────────────────────

INTENT_PATTERNS = {
    "dui":       r"\b(drunk|alcohol|dui|drunken|drink.?and.?drive|intoxicat|breath|bac)\b",
    "helmet":    r"\b(helmet|headgear|head.?gear)\b",
    "seatbelt":  r"\b(seat.?belt|safety.?belt|belt)\b",
    "mobile":    r"\b(mobile|phone|cell|text|call while|smartphone)\b",
    "speed":     r"\b(speed|speeding|over.?speed|fast|slow|km.?h|kmph|limit)\b",
    "license":   r"\b(licen[sc]e|driving.?licen[sc]e|\bdl\b|no.?dl)\b",
    "insurance": r"\b(insur|policy|uninsured|no.?insur|expired.?insur)\b",
    "registration": r"\b(registr|rc\b|no.?rc|unregist)\b",
    "parking":   r"\b(park|no.?parking|tow)\b",
    "overload":  r"\b(overload|excess.?weight|too.?many.?passenger)\b",
    "emergency": r"\b(ambulance|emergency.?vehicle|obstruct|fire.?engine)\b",
    "documents": r"\b(document|paper|carry|what.?to.?bring|id.?proof|puc|fitness)\b",
    "signal":    r"\b(red.?light|signal|traffic.?light|jump.?signal)\b",
    "juvenile":  r"\b(juvenile|minor|underage|under.?18|teenager.?driv)\b",
    "challan":   r"\b(challan|e.?challan|pay.?fine|echallan|online.?pay)\b",
    "global":    r"\b(usa|uk|uae|dubai|singapore|australia|germany|canada|international|abroad|overseas)\b",
    "accident":  r"\b(accident|crash|collision|hit.?and.?run|injury)\b",
    "general":   r"."
}

VEHICLE_MAP = {
    r"\b(bike|motorcycle|two.?wheel|scooter|moped|2w)": "two_wheeler",
    r"\b(car|suv|sedan|hatchback|four.?wheel|jeep|4w)": "four_wheeler",
    r"\b(truck|lorry|heavy|hgv|bus|transport|commercial)": "heavy_vehicle",
    r"\b(auto|rickshaw|three.?wheel|tuk.?tuk|3w)":       "three_wheeler",
}

STATE_MAP = {
    "delhi": "delhi", "new delhi": "delhi",
    "mumbai": "maharashtra", "maharashtra": "maharashtra", "pune": "maharashtra",
    "bangalore": "karnataka", "bengaluru": "karnataka", "karnataka": "karnataka",
    "chennai": "tamil_nadu", "tamil nadu": "tamil_nadu",
    "hyderabad": "telangana", "telangana": "telangana",
    "gujarat": "gujarat", "ahmedabad": "gujarat", "surat": "gujarat",
    "rajasthan": "rajasthan", "jaipur": "rajasthan",
    "kolkata": "west_bengal", "west bengal": "west_bengal",
    "punjab": "punjab", "chandigarh": "punjab",
    "kerala": "kerala", "kochi": "kerala", "thiruvananthapuram": "kerala",
}

COUNTRY_KEYWORDS = {
    r"\b(usa|america|united states|us\b)": "US",
    r"\b(uk|britain|england|united kingdom)": "GB",
    r"\b(uae|dubai|abu dhabi|emirates)": "AE",
    r"\b(singapore|sg\b)": "SG",
    r"\b(australia|aus\b)": "AU",
    r"\b(germany|german|de\b)": "DE",
    r"\b(canada|canadian)": "CA",
}


def detect_intent(text: str) -> str:
    low = text.lower()
    for intent, pattern in INTENT_PATTERNS.items():
        if re.search(pattern, low):
            return intent
    return "general"


def extract_state(text: str) -> Optional[str]:
    low = text.lower()
    for key, val in STATE_MAP.items():
        if key in low:
            return val
    return None


def extract_vehicle(text: str) -> Optional[str]:
    low = text.lower()
    for pat, vtype in VEHICLE_MAP.items():
        if re.search(pat, low):
            return vtype
    return None


def extract_country(text: str) -> Optional[str]:
    low = text.lower()
    for pat, code in COUNTRY_KEYWORDS.items():
        if re.search(pat, low):
            return code
    return None


def fmt_fine(fine: int) -> str:
    return f"₹{fine:,}"


def get_violation_by_id(vid: str):
    return next((v for v in violations_db["violations"] if v["id"] == vid), None)


def find_violations_by_intent(intent: str, vehicle_type: Optional[str] = None):
    keyword_map = {
        "dui": ["mv_185"],
        "helmet": ["mv_194c"],
        "seatbelt": ["mv_194b"],
        "mobile": ["mv_194f"],
        "speed": ["mv_183_lmv", "mv_183_hmv"],
        "license": ["mv_181", "mv_182"],
        "insurance": ["mv_196"],
        "registration": ["mv_192"],
        "parking": ["no_parking"],
        "overload": ["mv_194_overload", "mv_194a_overload"],
        "emergency": ["mv_194e"],
        "signal": ["signal_jump"],
        "juvenile": ["mv_199"],
    }
    ids = keyword_map.get(intent, [])
    results = [v for v in violations_db["violations"] if v["id"] in ids]
    if vehicle_type:
        results = [v for v in results if "all" in v["vehicle_types"] or vehicle_type in v["vehicle_types"]] or results
    return results


def get_state_fine(violation_id: str, state: str, repeat: bool) -> Optional[int]:
    st = state_fines_db["states"].get(state)
    if not st:
        return None
    override = st.get("overrides", {}).get(violation_id)
    if not override:
        return None
    key = "repeat_offense" if repeat else "first_offense"
    return override.get(key)


def build_violation_reply(v: dict, state: Optional[str] = None, repeat: bool = False) -> str:
    offense_key = "repeat_offense" if repeat else "first_offense"
    pen = v["penalties"][offense_key]
    fine = pen["fine"]

    state_fine = None
    state_info = ""
    if state:
        state_fine = get_state_fine(v["id"], state, repeat)
        st_name = state_fines_db["states"].get(state, {}).get("name", state.title())
        if state_fine and state_fine != fine:
            state_info = f"\n📍 In **{st_name}**: ₹{state_fine:,} (state-specific)"

    lines = [
        f"**{v['name']}** — {v['section']}",
        f"_{v['description']}_",
        f"",
        f"💰 Fine: **{fmt_fine(fine)}**" + (f" (repeat: {fmt_fine(v['penalties']['repeat_offense']['fine'])})" if not repeat else ""),
    ]
    if pen.get("imprisonment"):
        lines.append(f"⚠️ Imprisonment: {pen['imprisonment']}")
    if pen.get("other"):
        lines.append(f"ℹ️ Also: {pen['other']}")
    if state_info:
        lines.append(state_info)
    lines.append(f"\n📖 Legal basis: {v['section']}, Motor Vehicles (Amendment) Act 2019")
    return "\n".join(lines)


def chatbot_respond(message: str, state: Optional[str] = None, vehicle_type: Optional[str] = None) -> str:
    intent = detect_intent(message)
    det_state = extract_state(message) or state
    det_vehicle = extract_vehicle(message) or vehicle_type
    det_country = extract_country(message)

    # Global query
    if intent == "global" and det_country:
        country = next((c for c in global_laws_db["countries"] if c["code"] == det_country), None)
        if country:
            rules = "\n".join(f"• {r}" for r in country["key_rules"][:5])
            emerg = ", ".join(f"{k}: {v}" for k, v in country["emergency_numbers"].items())
            return (
                f"**{country['flag']} Traffic Laws — {country['name']}**\n\n"
                f"🚗 Drive side: {country['drive_side'].capitalize()} | Speed units: {country['speed_units']}\n"
                f"🍺 BAC limit: {country['bac_limit'] * 100:.0f}mg%\n\n"
                f"**Key Rules:**\n{rules}\n\n"
                f"📞 Emergency: {emerg}\n\n"
                f"ℹ️ {country['notable']}"
            )

    # Documents query
    if intent == "documents":
        docs = violations_db.get("documents_required", [])
        doc_list = "\n".join(f"• **{d['doc']}** — issued by {d['authority']} (validity: {d['validity']})" for d in docs)
        return (
            "**Documents required while driving in India:**\n\n"
            f"{doc_list}\n\n"
            "💡 Tip: DigiLocker (digilocker.gov.in) or mParivahan app lets you carry digital copies accepted by traffic police."
        )

    # Challan payment query
    if intent == "challan":
        portal = state_fines_db["echallan_payment"]
        steps = "\n".join(f"{i+1}. {s}" for i, s in enumerate(portal["steps"]))
        return (
            "**How to pay an e-Challan in India:**\n\n"
            f"{steps}\n\n"
            f"🌐 Portal: {portal['national_portal']}\n"
            f"📞 Helpline: {portal['helpline']}"
        )

    # Speed limit query
    if intent == "speed" and "limit" in message.lower():
        sl = violations_db["speed_limits"]
        return (
            "**Speed Limits in India (km/h):**\n\n"
            f"🛣️ Expressway — Cars: {sl['expressway']['car_jeep_van']}, Bikes: {sl['expressway']['motorcycle']}, Buses/Trucks: {sl['expressway']['bus_truck']}\n"
            f"🛣️ National Highway — Cars: {sl['national_highway']['car_jeep_van']}, Bikes: {sl['national_highway']['motorcycle']}, Buses/Trucks: {sl['national_highway']['bus_truck']}\n"
            f"🏙️ Urban — Cars/Bikes: {sl['urban_area']['car_jeep_van']}, Buses/Trucks: {sl['urban_area']['bus_truck']}\n"
            f"🏫 School/Hospital Zone — All vehicles: {sl['school_hospital_zone']['all']}\n\n"
            "📖 Source: MORTH Notification, MV Act 2019"
        )

    # DUI BAC info
    if intent == "dui":
        bac = violations_db["bac_limits"]
        viols = find_violations_by_intent("dui")
        reply = (
            "**Drunk Driving Laws in India:**\n\n"
            f"🍺 Legal BAC limit: **{bac['general']}** (commercial drivers: {bac['commercial_drivers']})\n\n"
        )
        if viols:
            reply += build_violation_reply(viols[0], det_state)
        return reply

    # Accident query
    if intent == "accident":
        return (
            "**In case of a road accident in India:**\n\n"
            "1. **Call 112** (Emergency) or **108** (Ambulance) immediately\n"
            "2. **Call 100** (Police) and report the accident\n"
            "3. Do NOT move seriously injured persons unless there is fire risk\n"
            "4. Take photos of the scene for insurance\n"
            "5. Exchange vehicle registration and insurance details\n"
            "6. File an FIR at the nearest police station within 24 hours\n\n"
            "⚖️ **Hit-and-run**: Section 161 MV Act — compensation of ₹2 lakh (death), ₹50,000 (grievous injury) from Solatium Fund\n"
            "📞 Highway Patrol: 1033 | Ambulance: 108 | Police: 100"
        )

    # State-specific info
    if det_state and intent in ("general", "license", "insurance", "speed", "seatbelt", "helmet"):
        st = state_fines_db["states"].get(det_state)
        if st:
            special = "\n".join(f"• {r}" for r in st.get("special_rules", [])[:4])
            overrides_text = ""
            viols = find_violations_by_intent(intent)
            if viols:
                base = build_violation_reply(viols[0], det_state)
                return f"**{st['name']} traffic rules:**\n\n{base}\n\n**State-specific rules:**\n{special}\n\n📞 Helpline: {st['helpline']}"
            return (
                f"**Traffic rules in {st['name']}:**\n\n"
                f"**Special rules:**\n{special}\n\n"
                f"📞 Helpline: {st['helpline']}\n"
                f"🌐 E-Challan: {st['echallan_portal']}"
            )

    # General violation lookup
    viols = find_violations_by_intent(intent, det_vehicle)
    if viols:
        if len(viols) == 1:
            return build_violation_reply(viols[0], det_state)
        else:
            parts = [f"**Traffic violations found:**\n"]
            for v in viols[:3]:
                pen = v["penalties"]["first_offense"]
                parts.append(f"• **{v['name']}** ({v['section']}): {fmt_fine(pen['fine'])}" + (f" + {pen['imprisonment']} imprisonment" if pen.get("imprisonment") else ""))
            return "\n".join(parts)

    # Fallback
    categories = ", ".join(c["name"] for c in violations_db["categories"])
    return (
        "I can help you with traffic laws in India and internationally. Try asking:\n\n"
        "• 'What is the fine for not wearing a helmet in Delhi?'\n"
        "• 'Drunk driving penalty'\n"
        "• 'Speed limit on national highways'\n"
        "• 'Documents required while driving'\n"
        "• 'Traffic laws in UAE'\n"
        "• 'How to pay e-challan'\n\n"
        f"**Categories:** {categories}"
    )


# ── API routes ────────────────────────────────────────────────────────────────

@app.get("/api/health")
def health():
    return {"status": "ok", "service": "DriveLegal API"}


@app.post("/api/chat")
def chat(req: ChatRequest):
    reply = chatbot_respond(req.message, req.state, req.vehicle_type)
    return {"reply": reply, "intent": detect_intent(req.message)}


@app.get("/api/violations")
def get_violations(category: Optional[str] = None):
    viols = violations_db["violations"]
    if category:
        viols = [v for v in viols if v["category"] == category]
    return {"violations": viols, "categories": violations_db["categories"]}


@app.get("/api/violations/{violation_id}")
def get_violation(violation_id: str):
    v = get_violation_by_id(violation_id)
    if not v:
        raise HTTPException(404, "Violation not found")
    return v


@app.post("/api/challan/calculate")
def calculate_challan(req: ChallanRequest):
    v = get_violation_by_id(req.violation_id)
    if not v:
        raise HTTPException(404, "Violation not found")

    offense_key = "repeat_offense" if req.repeat_offender else "first_offense"
    pen = v["penalties"][offense_key]
    fine = pen["fine"]

    state_fine = None
    state_info = None
    if req.state:
        sf = get_state_fine(req.violation_id, req.state, req.repeat_offender)
        if sf:
            state_fine = sf
            st = state_fines_db["states"].get(req.state, {})
            state_info = {
                "state_name": st.get("name", req.state.title()),
                "fine": sf,
                "helpline": st.get("helpline"),
                "echallan_portal": st.get("echallan_portal"),
            }

    return {
        "violation": v,
        "repeat_offender": req.repeat_offender,
        "national_fine": fine,
        "applicable_fine": state_fine or fine,
        "imprisonment": pen.get("imprisonment"),
        "additional_penalty": pen.get("other"),
        "state_info": state_info,
        "payment_portal": state_fines_db["echallan_payment"]["national_portal"],
    }


@app.get("/api/states")
def get_states():
    return {
        "states": [
            {"id": sid, "name": sdata["name"], "helpline": sdata.get("helpline")}
            for sid, sdata in state_fines_db["states"].items()
        ]
    }


@app.get("/api/speed-limits")
def get_speed_limits():
    return violations_db["speed_limits"]


@app.get("/api/global-laws")
def get_global_laws(country_code: Optional[str] = None):
    countries = global_laws_db["countries"]
    if country_code:
        countries = [c for c in countries if c["code"] == country_code.upper()]
    return {"countries": countries}


@app.get("/api/documents")
def get_documents():
    return {"documents": violations_db["documents_required"]}


@app.post("/api/search")
def search(req: SearchRequest):
    query = req.query.lower()
    results = []

    if req.country == "IN" or not req.country:
        for v in violations_db["violations"]:
            score = 0
            if any(kw in query for kw in v.get("keywords", [])):
                score += 3
            if query in v["name"].lower():
                score += 2
            if query in v["description"].lower():
                score += 1
            if req.category and v["category"] != req.category:
                continue
            if score > 0:
                results.append({"type": "india", "score": score, "data": v})

    results.sort(key=lambda x: x["score"], reverse=True)
    return {"results": results[:10]}
