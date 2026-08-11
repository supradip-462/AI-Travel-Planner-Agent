import requests
import smtplib
from email.message import EmailMessage
from typing import Tuple, Optional

def geocode_place_osm(place: str) -> Optional[Tuple[float, float]]:
    url = "https://nominatim.openstreetmap.org/search"
    params = {"q": place, "format": "json", "limit": 1}
    r = requests.get(url, params=params, headers={"User-Agent": "AI-Travel-Planner/1.0"})
    if r.ok and r.json():
        data = r.json()[0]
        return float(data["lat"]), float(data["lon"])
    return None

def get_weather_open_meteo(lat: float, lon: float, start: str, end: str) -> dict:
    url = "https://api.open-meteo.com/v1/forecast"
    params = {"latitude": lat, "longitude": lon, "start_date": start, "end_date": end, "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum", "timezone": "auto"}
    r = requests.get(url, params=params)
    return r.json() if r.ok else {}

def convert_currency(amount: float, from_cc: str, to_cc: str) -> Optional[float]:
    url = f"https://api.frankfurter.app/latest"
    params = {"amount": amount, "from": from_cc, "to": to_cc}
    r = requests.get(url, params=params)
    if r.ok:
        data = r.json()
        rates = data.get("rates", {})
        return list(rates.values())[0] if rates else None
    return None

def send_email_smtp(smtp_host: str, smtp_port: int, username: str, password: str, to: str, subject: str, body: str) -> bool:
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = username
    msg["To"] = to
    msg.set_content(body)
    try:
        with smtplib.SMTP(smtp_host, smtp_port) as s:
            s.starttls()
            s.login(username, password)
            s.send_message(msg)
        return True
    except Exception:
        return False
