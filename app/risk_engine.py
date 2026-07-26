from app.models import ZoneStatus
import time

# মেমোরিতে ডিবাউন্স ট্র্যাকার (জোন আইডি অনুযায়ী)
debounce_tracker = {}

def normalize_sensor(value, min_val, max_val):
    if value <= min_val:
        return 0.0
    if value >= max_val:
        return 1.0
    return (value - min_val) / (max_val - min_val)

def calculate_risk_score(fire, gas, water, pir):
    # ১. নরমালাইজেশন (ধরি গ্যাস ০-৫০০ পিপিএম, পানি ০-১০ সেমি)
    gas_norm = normalize_sensor(gas, 0, 500)
    water_norm = normalize_sensor(water, 0, 10)
    
    fire_signal = 1 if fire == 1 else 0
    occupancy = 1.0 if pir == 1 else 0.0

    # ২. ওয়েটেড সাম (যুক্তি: আগুন দ্রুত ছড়ায়, তাই বেশি ওয়েট)
    w_fire = 40
    w_gas = 25
    w_water = 20
    w_occ = 15
    
    risk = (w_fire * fire_signal) + (w_gas * gas_norm) + (w_water * water_norm) + (w_occ * occupancy)
    return round(risk, 2)

def get_state_from_score(score):
    if score < 30:
        return ZoneStatus.SAFE
    elif 30 <= score < 65:
        return ZoneStatus.WARNING
    else:
        return ZoneStatus.CRITICAL

def apply_debounce(zone_id, current_value, threshold=5):
    """
    কনসেকিউটিভ কয়বার HIGH আসলে সেটাকে রিয়েল ধরা হবে।
    এখানে ফায়ার সেন্সরের জন্য ব্যবহার করছি।
    """
    if zone_id not in debounce_tracker:
        debounce_tracker[zone_id] = {"count": 0}
    
    if current_value == 1:
        debounce_tracker[zone_id]["count"] += 1
    else:
        debounce_tracker[zone_id]["count"] = 0
    
    if debounce_tracker[zone_id]["count"] >= threshold:
        debounce_tracker[zone_id]["count"] = 0  # রিসেট
        return True
    return False