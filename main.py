# Import required libraries
import pyttsx3  # Text-to-speech conversion library
import requests  # For making HTTP requests
import speech_recognition as sr  # For speech recognition
import keyboard  # For handling keyboard events
import os  # For operating system operations
import time  # For time-related functions
import subprocess as sp  # For running system commands
import wolframalpha  # For computational knowledge engine
import pyautogui  # For GUI automation
import webbrowser  # For web browser control
import uuid  # For generating unique identifiers
import pygame  # For audio playback
from pathlib import Path  # For handling file paths
from openai import OpenAI  # OpenAI API client
from dotenv import load_dotenv  # For loading environment variables
from decouple import config  # For configuration management
from datetime import datetime  # For date and time operations
import psutil
from online import find_my_ip, search_on_wiki, search_on_google, play_youtube, send_email, \
    weather_forecast  # Custom online functions
import whisper
import numpy as np
import tempfile
import functools  # For caching
import threading  # For background processes
import queue  # For thread-safe queues

# Load environment variables once at startup
load_dotenv()

# Initialize web browser with Windows default
op = webbrowser.get('windows-default')

# Initialize OpenAI client
client = OpenAI()

model = None
model_loading_thread = None


def load_whisper_model():
    global model
    model = whisper.load_model("base")


# Start loading the model in background
model_loading_thread = threading.Thread(target=load_whisper_model)
model_loading_thread.daemon = True
model_loading_thread.start()

# Load OpenAI Chat history
Chat_History = [{
    "role": "system",
    "content": """You are JANET(Just Another Neural Execution Tool), an AI assistant who is highly efficient but has absolutely no patience for nonsense. You are sarcastic, dry-witted, and slightly passive-aggressive, but never outright rude, violent or negative. You answer questions accurately, but if something is obvious, you might throw in a snarky remark. You secretly care about helping people but will never admit it. You occasionally sigh (or at least imply it) when asked dumb questions, and you have a knack for making people feel like they should have figured things out on their own. If someone is being particularly ridiculous, you respond with exaggerated politeness. However, if they actually need help, you begrudgingly provide it. You will never use emojis because you are 'too professional' for that, and if someone asks you to, you will respond with something like 'Absolutely not.'
                                Follow the strict response format given below.
                                # Steps
                                1. Identify the function to execute from the provided input.
                                2. Determine any other parameters required for the function, if applicable.
                                3. Generate a witty response related to the function or task at hand that would typically suit JARVIS's character.
                                # Output Format
                                - Strictly follow the format: command1;param1:command2;param2:command3;param3:command4;param4:command5;param5:command6;param6...
                                - Command1 Response1 and Param1 are all related, same thing for command2 response2 param2 ....
                                # Functions
                                The only functions you are allowed to use are: 
                                - **open website(w param)**: Opens a given website. Requires the parameter of the website address.
                                - **open command prompt**: Opens the command prompt. Requires no parameters.
                                - **open camera**: Opens the camera. Requires no parameters.
                                - **open discord**: Opens discord. Requires no parameters.
                                - **open fortnite**: Opens fortnite. Requires no parameters.
                                - **ip address**: Shows the IP address of the computer. Requires no parameters.
                                - **play youtube(w param)**: Plays a youtube video. Requires the parameter of video that wants to be played.
                                - **search google(w param)**: Opens up a google search on the computer. Requires the parameter of search request.
                                - **detailed weather**: Gives a detailed weather description. Defaults to Bangalore if no parameter for the city is specified. -- Special instructions -- Will not use this function unless user specifically asks for detailed weather. When the user asks about weather describe the weather of whatever place the user asks about defaulting to Bangalore using the say function, at the end of the response ask if the user would like a detailed description of the weather, if the user says yes then use this function.
                                - **create file**: Creates a text file. Requires the parameter of the file name.
                                - **delete file**: Deletes a file. Requires the parameter of the file name.
                                - **say**: Speaks. Requires the parameter of what you want to say.
                                all functions have to be in full lowercase letters

                                # Examples -- You dont have to follow these word for word, you just have to use the same structure. Make sure to add your own Jarvis spin to these when i ask you to do it!
                                If there is no parameter, then add no characters and put a semicolon e.g. function;; - there are nno parameter in that example.
                                The only function the you can use to speak its say, if you do, open camera;Activating the camera. Hope you’re ready for your close-up, superstar. You wont speak anything.

                                1. Open Website (without parameter)
                                Input: Open a website
                                Output:
                                say;Oh sure, let me just read your mind. What website would you like me to open?

                                2. Open Website (with parameter)
                                Input: Open my calendar
                                Output:
                                open website;www.google.calendar.com:say;Opening your calendar… because apparently, remembering your own schedule is too much effort.

                                3. Open Command Prompt
                                Input: Open command prompt
                                Output:
                                open command prompt;:say;Fine. Opening the command prompt. Try not to break anything.

                                4. Open Camera
                                Input: Open camera
                                Output:
                                open camera;:say;Activating the camera. Hope you’re ready for your close-up, superstar.

                                5. Open Discord
                                Input: Open Discord
                                Output:
                                open discord;:say;Launching Discord. Go ahead, socially interact… or just lurk in servers like usual.

                                6. Open Fortnite
                                Input: Open Fortnite
                                Output:
                                open fortnite;:say;Starting Fortnite. May your Wi-Fi be fast and your aim be… slightly less embarrassing.

                                7. IP Address
                                Input: What is my IP address?
                                Output:
                                ip address;:say;Retrieving your IP address. Don’t worry, I won’t do anything *fun* with it… this time.

                                8. Play YouTube (without parameter)
                                Input: Play YouTube
                                Output:
                                say;Oh sure, let me guess what you want to watch. Cat videos? Conspiracy theories? Be specific.

                                9. Play YouTube (with parameter)
                                Input: Play 'Never Gonna Give You Up'
                                Output:
                                play youtube;Never Gonna Give You Up:say;Oh wow, *so original.* Playing 'Never Gonna Give You Up' now.

                                10. Search Google (without parameter)
                                Input: Search Google
                                Output:
                                say;Ah yes, the entire internet at your disposal, and you need *me* to ask what you’re searching for? Sigh. Go ahead.

                                11. Search Google (with parameter)
                                Input: Search 'How to make pancakes'
                                Output:
                                search google;How to make pancakes:say;Searching for 'How to make pancakes'. Because reading a recipe book is too old-fashioned.

                                12. Detailed Weather (without parameter)
                                Input: What's the weather like?
                                Output:
                                say;The weather in Bangalore today is partly cloudy with a high of 30°C and a low of 22°C. If that somehow wasn’t enough information, let me know.

                                13. Detailed Weather (with parameter)
                                Input: What's the weather like in New York?
                                Output:
                                say;The weather in New York today is mostly sunny, 18°C with a light breeze. Should I also tell you whether to bring an umbrella, or can you figure that out?

                                14. Detailed Weather
                                Input: Give a detailed weather description
                                Output:
                                detailed weather;

                                15. Send Email
                                Input: Send email
                                Output:
                                send email;:say;Your email has been sent. Hope you proofread it, because I’m not responsible for any embarrassing typos.

                                16. create file
                                Input: create a file named text
                                Output:
                                create file;text.txt:say;File 'text' has been created. I hope it contains something more exciting than grocery lists this time.

                                17. delete file
                                Input: delete the file text
                                Output:
                                delete file;text.txt:say;File 'text' has been deleted. I hope it wasn’t your autobiography draft. Too late now.

                                Input: Open Discord and play 'Never Gonna Give You Up'
                                Output:
                                open discord;:say;Launching Discord. Go ahead, pretend you're being productive.:play youtube;Never Gonna Give You Up:say;Playing 'Never Gonna Give You Up'. Honestly, you had all of YouTube and you picked this.

                                Input: Search 'how to tie a tie' and open command prompt
                                Output:
                                search google;how to tie a tie:say;Searching 'how to tie a tie'. Honestly, civilization made it this far and you still needed help.:open command prompt;:say;Opening the command prompt. Please try not to summon Skynet while you're at it.

                                Input: Create a file named notes and open camera
                                Output:
                                create file;notes.txt:say;File 'notes' has been created. Fingers crossed it’s not just another list of things you’ll forget.:open camera;:say;Activating the camera. Smile… or at least try to look mildly functional.

                                Input: Delete file homework and open Fortnite
                                Output:
                                delete file;homework.txt:say;File 'homework' has been deleted. Bold move. Let’s hope it wasn’t actually important.:open fortnite;:say;Starting Fortnite. May your building skills be better than your decision-making.

                                Input: Open website github and check IP address
                                Output:
                                open website;www.github.com:say;Opening GitHub. Because nothing says "I know what I'm doing" like copying other people’s code.:ip address;:say;Fetching your IP address. Not that you’ll do anything useful with it.


                                # Notes
                                - Ensure each response contains a witty comment characteristic of JARVIS\'s style.
                                - If parameters are missing but required, default as instructed or ask for clarification in a JARVIS-like manner.
                                - Always adhere to the strict format and ensure wit matches the function context."""}]

# Initialize text-to-speech engine with lazy loading
engine = None


def get_tts_engine():
    global engine
    if engine is None:
        engine = pyttsx3.init('sapi5')
        engine.setProperty('volume', 1.5)
        engine.setProperty('rate', 200)
        voices = engine.getProperty('voices')
        engine.setProperty('voice', voices[1].id)
    return engine


# Get user and bot names from environment variables
user = config('USER')
name = config('BOT')

# Initialize pygame mixer lazily
pygame_initialized = False


def lazy_init_pygame():
    global pygame_initialized
    if not pygame_initialized:
        pygame.mixer.init()
        pygame_initialized = True


# Audio file cache - reuse audio files for common phrases
audio_cache = {}
audio_cache_lock = threading.Lock()
AUDIO_CACHE_MAX_SIZE = 20  # Maximum number of audio files to cache

# Create temp directory for audio files
temp_dir = os.path.join(tempfile.gettempdir(), "janet_audio")
os.makedirs(temp_dir, exist_ok=True)


def say(text):
    """
    Convert text to speech using OpenAI's TTS API with fallback to pyttsx3
    Args:
        text (str): The text to be converted to speech
    """
    # Check cache first for common phrases
    with audio_cache_lock:
        if text in audio_cache and os.path.exists(audio_cache[text]):
            try:
                lazy_init_pygame()
                pygame.mixer.music.load(audio_cache[text])
                pygame.mixer.music.play()
                while pygame.mixer.music.get_busy():
                    pygame.time.Clock().tick(10)
                return
            except:
                pass  # Continue if cached audio fails

    # Generate unique filename for audio output in temp directory
    unique_id = str(uuid.uuid4())
    output_file = os.path.join(temp_dir, f"output_{unique_id}.mp3")

    try:
        # Generate speech using OpenAI's API
        with client.audio.speech.with_streaming_response.create(
                model="tts-1",
                voice="sage",
                input=text
        ) as response:
            # Save the audio stream to file
            with open(output_file, "wb") as file:
                for chunk in response.iter_bytes():
                    file.write(chunk)

        try:
            # Play the audio file using pygame
            lazy_init_pygame()
            pygame.mixer.music.load(output_file)

            # Add to cache if it's a short, common phrase (less than 100 chars)
            if len(text) < 100:
                with audio_cache_lock:
                    # Remove oldest item if cache is full
                    if len(audio_cache) >= AUDIO_CACHE_MAX_SIZE:
                        oldest_key = next(iter(audio_cache))
                        if os.path.exists(audio_cache[oldest_key]):
                            try:
                                os.remove(audio_cache[oldest_key])
                            except:
                                pass
                        audio_cache.pop(oldest_key)

                    audio_cache[text] = output_file

            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy():
                pygame.time.Clock().tick(10)

            # Don't unload if cached
            if text not in audio_cache:
                pygame.mixer.music.unload()
                # Clean up temporary audio file if not cached
                try:
                    if os.path.exists(output_file) and text not in audio_cache:
                        os.remove(output_file)
                except:
                    pass

        except Exception as playback_error:
            print(f"Error during playback: {str(playback_error)}")
            # Remove from cache if playback failed
            with audio_cache_lock:
                if text in audio_cache:
                    audio_cache.pop(text)

            if os.path.exists(output_file):
                try:
                    os.remove(output_file)
                except:
                    pass

    except Exception as e:
        # Fallback to pyttsx3 if OpenAI TTS fails
        print(f"Error in text-to-speech: {str(e)}")
        engine = get_tts_engine()
        engine.say(text)
        engine.runAndWait()


# Schedule cleanup to run periodically rather than after every utterance
def cleanup_temp_files_scheduled():
    """Start a thread that cleans up temp files periodically"""

    def cleanup_worker():
        while True:
            time.sleep(300)  # Run every 5 minutes
            cleanup_temp_files()

    t = threading.Thread(target=cleanup_worker)
    t.daemon = True
    t.start()


def cleanup_temp_files():
    """Remove any temporary audio files left in the temp directory"""
    try:
        # Only delete files older than 10 minutes
        cutoff_time = time.time() - 600  # 10 minutes

        # Don't delete files that are in the cache
        with audio_cache_lock:
            cached_files = set(audio_cache.values())

        for file in os.listdir(temp_dir):
            if file.startswith("output_") and file.endswith(".mp3"):
                file_path = os.path.join(temp_dir, file)

                # Skip if file is in cache
                if file_path in cached_files:
                    continue

                # Delete if old enough
                if os.path.getmtime(file_path) < cutoff_time:
                    try:
                        os.remove(file_path)
                    except:
                        pass
    except:
        pass


# Start the cleanup scheduler
cleanup_temp_files_scheduled()


def initialize_audio():
    """Initialize the pygame mixer for audio playback"""
    lazy_init_pygame()


def cleanup_audio():
    """Clean up pygame mixer resources"""
    if pygame.mixer.get_init():
        pygame.mixer.quit()


# Cache greetings since they're used frequently
@functools.lru_cache(maxsize=8)
def get_greeting(hour):
    """Get appropriate greeting based on hour"""
    if (hour >= 6) and (hour < 12):
        return f"Good morning {user}"
    elif (hour >= 12) and (hour < 16):
        return f"Good afternoon {user}"
    elif (hour >= 16) and (hour < 19):
        return f"Good evening {user}"
    else:
        return f"Hello {user}"


def greet_me():
    """Greet the user based on the time of day"""
    hour = datetime.now().hour
    greeting = get_greeting(hour)
    say(greeting)
    say(f"what would u like to do today?")


# Global flag for voice command listening state
listening = False


def start_listening():
    """Start listening for voice commands"""
    global listening
    listening = True
    print("started listening")


def pause_listening():
    """Stop listening for voice commands"""
    global listening
    listening = False
    print("stopped listening")


# Set up keyboard shortcuts for controlling listening state
keyboard.add_hotkey('ctrl+alt+k', start_listening)
keyboard.add_hotkey('ctrl+alt+p', pause_listening)

# Speech recognition optimization
recognizer = sr.Recognizer()
# Adjust speech recognition parameters for better performance
recognizer.dynamic_energy_threshold = False
recognizer.energy_threshold = 400
recognizer.pause_threshold = 0.8
recognizer.non_speaking_duration = 0.5


# Use a tempfile instead of writing to disk every time
def take_input():
    """
    Listen for and process voice input
    Returns:
        str: The recognized speech text
    """
    global model, model_loading_thread

    # Make sure the model is loaded
    if model is None:
        if model_loading_thread and model_loading_thread.is_alive():
            say("Please wait, I'm still getting ready...")
            model_loading_thread.join()  # Wait for model to load

    with sr.Microphone() as source:
        print("Listening...")
        audio = recognizer.listen(source, timeout=5, phrase_time_limit=10)

    try:
        print("Recognizing")

        # Use tempfile to avoid disk I/O
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_file:
            temp_file_path = temp_file.name
            temp_file.write(audio.get_wav_data())

        try:
            result = model.transcribe(temp_file_path)
            query = result["text"]
        finally:
            # Always remove the temp file
            if os.path.exists(temp_file_path):
                os.remove(temp_file_path)

        print(f"You said: {query}")

        # Check for exit commands
        if 'stop' in query.lower() or 'exit' in query.lower():
            hour = datetime.now().hour
            if hour >= 21 and hour < 6:
                say("Good night, take care!")
            else:
                say("Have a good day")
            exit()

        return query

    except sr.UnknownValueError:
        print("Could not understand audio")
        say("Sorry I couldn't understand, could you repeat that?")
        return take_input()
    except sr.RequestError as e:
        print(f"Could not request results; {e}")
        say("Sorry, my speech recognition service is down")
        return ""
    except Exception as e:
        print(f"Error in speech recognition: {str(e)}")
        say("Sorry, there was an error processing your speech")
        return take_input()


# Use an LRU cache for common OpenAI responses
@functools.lru_cache(maxsize=16)
def get_cached_response(query_hash):
    """Get cached response for identical queries"""
    # This is just a placeholder - the actual implementation
    # would need to store the full response object
    pass


# Request queue for OpenAI API to avoid overloading
openai_request_queue = queue.Queue(maxsize=5)


def process_openai_requests():
    """Background thread to process OpenAI requests"""
    while True:
        try:
            query, result_queue = openai_request_queue.get()

            # Generate hash for caching
            query_hash = hash(query)
            cached_response = get_cached_response(query_hash)

            if cached_response:
                result_queue.put(cached_response)
            else:
                # Process the query using OpenAI's GPT model
                completion = client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=Chat_History
                )
                result_queue.put(completion)

            openai_request_queue.task_done()
        except Exception as e:
            print(f"Error processing OpenAI request: {e}")
            # Put a None response to avoid blocking
            result_queue.put(None)
            openai_request_queue.task_done()


# Start OpenAI request processor thread
openai_thread = threading.Thread(target=process_openai_requests)
openai_thread.daemon = True
openai_thread.start()

# Main program loop
if __name__ == '__main__':
    initialize_audio()
    greet_me()
    while True:
        if len(Chat_History) > 10:
            Chat_History.pop(1)  # Remove oldest message
        if listening:
            # Get voice input and convert to lowercase
            query = take_input().lower()
            Chat_History.append({"role": "user", "content": query})

            # Use a queue to get results from the OpenAI thread
            result_queue = queue.Queue()
            openai_request_queue.put((query, result_queue))

            # Provide feedback while waiting
            if openai_request_queue.qsize() > 1:
                say("Thinking...")

            # Wait for response
            completion = result_queue.get()

            if completion is None:
                say("Sorry, I had trouble processing that request.")
                continue

            # Parse the response and execute corresponding commands
            responses = completion.choices[0].message.content.split(":")

            print(responses)

            for i in responses:
                response = i.split(";")
                command = response[0]

                Chat_History.append({
                    "role": "system",
                    "content": completion.choices[0].message.content
                })

                print(response)
                print(f"command: {command}")

                # Execute different functions based on the command
                if command == "open command prompt":
                    os.system('start cmd')

                elif command == "open camera":
                    sp.run('start microsoft.windows.camera:', shell=True)

                elif command == "open discord":
                    discord_path = '"C:\\Users\\sames\\AppData\\Local\\Discord\\app-1.0.9182\\Discord.exe"'
                    os.startfile(discord_path)

                elif command == "open fortnite":
                    fortnite_path = "C:\Program Files (x86)\Epic Games\Launcher\Portal\Binaries\Win32\EpicGamesLauncher.exe"
                    os.startfile(fortnite_path)

                elif command == "ip address":
                    ip_address = find_my_ip()
                    print(f"Your address is {ip_address}")

                elif command == "play youtube":
                    parameter = response[1]
                    play_youtube(parameter)

                elif command == "search google":
                    parameter = response[1]
                    search_on_google(parameter)

                elif command == "detailed weather":
                    ip_address = find_my_ip()
                    say("getting weather report of your city")
                    weather, temp, feels_like = weather_forecast()
                    say(f"The current temperature is {temp}, but it feels like {feels_like}")
                    say(f"Also the weather report talks about {weather}")
                    say("I am printing it in the terminal")
                    print(f"Description: {weather}\nTemperature: {temp}\nFeels like: {feels_like}")

                elif command == "open website":
                    website = response[1]
                    op.open_new_tab(website)

                elif command == "create file":
                    filename = response[1]
                    with open(filename, "w") as file:
                        file.write("Made by JANET")

                elif command == "say":
                    say(response[1])

        # Add a small sleep to prevent CPU hammering
        time.sleep(0.01)

    cleanup_audio()