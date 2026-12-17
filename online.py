from logging import exception
import requests
import wikipedia
import pywhatkit as kit
from email.message import EmailMessage
import smtplib
from decouple import config

EMAIL = config("EMAIL")
PASSWORD = config("EMAIL_PASSWORD")

def find_my_ip():
    ip_address = requests.get('https://api.ipify.org?format=json').json()
    return ip_address['ip']

def search_on_wiki(query):
    results = wikipedia.summary(query, sentences=2)
    return results

def search_on_google(query):
    kit.search(query)

def play_youtube(video):
    kit.playonyt(video)

def send_email(receiver,subject,message):
    try:
        email = EmailMessage()
        email['To'] = receiver
        email['Subject'] = subject
        email['From'] = EMAIL

        email.set_content(message)
        s = smtplib.SMTP("smtp.gmail.com", 587)
        s.starttls()
        s.login(EMAIL, PASSWORD)
        s.send_message(email)
        s.close()
        return True

    except Exception as e:
        print(e)
        return False


def weather_forecast():
    try:
        # Using city name instead of ID, and adding units=metric for Celsius
        url = "https://api.openweathermap.org/data/2.5/weather"
        params = {
            "q": "Bangalore,IN",  # Specify country code for more accuracy
            "appid": config("OPENWEATHER_API_KEY"),
            "units": "metric"  # This will return temperature in Celsius
        }

        response = requests.get(url, params=params)
        response.raise_for_status()  # Raise an exception for bad status codes
        res = response.json()

        weather = res["weather"][0]["main"]
        temp = round(res["main"]["temp"])
        feels_like = round(res["main"]["feels_like"])

        return weather, f"{temp}°C", f"{feels_like}°C"

    except requests.exceptions.RequestException as e:
        print(f"Error making API request: {e}")
        return "Unable to fetch weather", "N/A", "N/A"

    except KeyError as e:
        print(f"Error parsing weather data: {e}")
        print("Full API response:", res)
        return "Unable to parse weather", "N/A", "N/A"


