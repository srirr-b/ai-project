import eel  
import cv2
import numpy as np
import pyttsx3
import speech_recognition as sr
import webbrowser as web
import pyjokes
import wikipedia
import datetime
import os
import subprocess
import calendar
from google import genai
from google.genai import types
from dotenv import load_dotenv
import time


 # 'web' folder must contain your index.html
edge_path = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
web.register('edge', None, web.BackgroundBrowser(edge_path))
eel.init('web')


# Text-to-speech engine
engine = pyttsx3.init()
engine.setProperty('rate', 160)

def textospeech(command):
    engine.say(command)
    engine.runAndWait()
    


path = "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe"

web.register('chrome', None, web.BackgroundBrowser(path))


@eel.expose  
def detect_objects():
    yolo = cv2.dnn.readNet(
        "D:\\Sriraj.Lingamarla_old\\Desktop\\A.I(project)\\yolov3env\\Scripts\\yolov3.weights",
        "D:\\Sriraj.Lingamarla_old\\Desktop\\A.I(project)\\yolov3env\\Scripts\\yolov3.cfg"
    )
    with open("D:\\Sriraj.Lingamarla_old\\Desktop\\A.I(project)\\yolov3env\\Scripts\\coco.names") as f:
        classes = f.read().splitlines()

    cap = cv2.VideoCapture(0)
    last_spoken = ""
    last_spoken_time = 0

    while True:
        ret, frame = cap.read()
        height, width, _ = frame.shape

        blob = cv2.dnn.blobFromImage(frame, 1/255, (320, 320), (0, 0, 0), swapRB=True, crop=False)
        yolo.setInput(blob)
        outputs = yolo.forward(yolo.getUnconnectedOutLayersNames())

        boxes = []
        confidences = []
        class_ids = []

        for output in outputs:
            for detection in output:
                scores = detection[5:]
                class_id = np.argmax(scores)
                confidence = scores[class_id]
                if confidence > 0.5:
                    center_x = int(detection[0] * width)
                    center_y = int(detection[1] * height)
                    w = int(detection[2] * width)
                    h = int(detection[3] * height)
                    x = int(center_x - w / 2)
                    y = int(center_y - h / 2)
                    boxes.append([x, y, w, h])
                    confidences.append(float(confidence))
                    class_ids.append(class_id)

        indexes = cv2.dnn.NMSBoxes(boxes, confidences, 0.5, 0.4)
        current_objects = []

        for i in range(len(boxes)):
            if i in indexes:
                x, y, w, h = boxes[i]
                label = str(classes[class_ids[i]])
                confidence = str(round(confidences[i], 2))
                color = (0, 255, 0)
                cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
                cv2.putText(frame, f'{label} {confidence}', (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
                current_objects.append(label)

        if current_objects:
            main_object = current_objects[0]
            if main_object != last_spoken or time.time() - last_spoken_time > 5:
                textospeech(f"I see a {main_object}")
                last_spoken = main_object
                last_spoken_time = time.time()

        cv2.imshow("YOLOv3 Real-Time Detection", frame)
        if cv2.waitKey(1) == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

# ============== VOICE ASSISTANT ==============

@eel.expose  
def start_voice_assistant():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        r.adjust_for_ambient_noise(source)
        textospeech('hello')

        while True:
            try:
                print('Say anything...')
                ans = r.listen(source, timeout=6)
                text = r.recognize_google(ans)
                print(text)
                textospeech(text)

                command = text.lower()

                if 'youtube' in command or 'open' in command:
                    query = command.replace("open", "").replace("youtube", "")
                    textospeech('opening youtube')
                    web.get('chrome').open(f"https://www.youtube.com/search?q={query.strip()}")

                elif 'google' in command or 'search' in command:
                    query = command.replace("search", "").replace("google", "")
                    textospeech("Searching on Google")
                    web.get('chrome').open(f"https://www.google.com/search?q={query.strip()}")

                elif 'jokes' in command:
                    joke = pyjokes.get_joke()
                    textospeech(joke)

                elif 'open wikipedia' in command:
                    textospeech('opening wikipedia')
                    web.get('chrome').open(f'https://www.wikipedia.org')

                elif "time" in command:
                    time_now = datetime.datetime.now().strftime("%H:%M")
                    hour = int(datetime.datetime.now().strftime("%H"))

                    if hour < 12:
                        textospeech(f"Good morning, the time is {time_now}")
                    elif 12 <= hour <= 18:
                        textospeech(f"Good afternoon, the time is {time_now}")
                    else:
                        textospeech(f"Good evening, the time is {time_now}")

                elif 'calculator' in command:
                    textospeech('Opening calculator')
                    subprocess.run(['start', 'calculator:'], shell=True)

                elif 'photos' in command:
                    textospeech('opening gallery')
                    subprocess.run(['start', 'ms-photos:'], shell=True)

                elif 'camera' in command:
                    textospeech('opening camera')
                    subprocess.run(['start', 'microsoft.windows.camera:'], shell=True)

                elif 'today' in command and 'date' in command :
                    now = datetime.datetime.now()
                    date = datetime.datetime.today()
                    weekday = calendar.day_name[date.weekday()]
                    monthNum = now.month
                    dayNum = now.day

                    month_names = ['January', 'February', 'March', 'April', 'May', 'June',
                                   'July', 'August', 'September', 'October', 'November', 'December']

                    ordinalNumbers = ['1st', '2nd', '3rd', '4th', '5th', '6th', '7th', '8th', '9th', '10th',
                                      '11th', '12th', '13th', '14th', '15th', '16th', '17th', '18th', '19th', '20th',
                                      '21st', '22nd', '23rd', '24th', '25th', '26th', '27th', '28th', '29th', '30th', '31st']

                    spoken_date = f"Today is {weekday}, {month_names[monthNum - 1]} the {ordinalNumbers[dayNum - 1]}."
                    print(spoken_date)
                    textospeech(spoken_date)

                elif 'detect objects' in command or 'start detection' in command:
                    textospeech('Starting object detection')
                    detect_objects()

                elif command in ['exit', 'quit', 'thanks']:
                    textospeech('Thank you!')
                    break

                else:
                    textospeech('Let me try to answer that.')

                    def generate(command: str):
                        load_dotenv()
                        client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))
                        model = "gemini-2.0-flash"
                        chat_history = [
                            types.Content(role="user", parts=[types.Part.from_text(text="hi")]),
                            types.Content(role="user", parts=[types.Part.from_text(text=command)])
                        ]

                        generate_content_config = types.GenerateContentConfig(
                            temperature=0,
                            response_mime_type="text/plain",
                            system_instruction=[types.Part.from_text(
                                text="""You are an AI assistant. Please greet the user and respond with helpful, friendly, and humorous answers."""
                            )],
                        )

                        response_text = ""
                        for chunk in client.models.generate_content_stream(
                            model=model,
                            contents=chat_history,
                            config=generate_content_config,
                        ):
                            print(f"AI: {chunk.text.strip()}")
                            response_text += chunk.text.strip()

                        return response_text

                    response = generate(command)
                    textospeech(response)

            except Exception as ex:
                print('Error:', ex)
                textospeech("Sorry, I didn't catch that. Please try again.")

    textospeech('Thank you. Hope you are satisfied!')


eel.start('first.html', size=(800, 600))  # Replace index.html if your file has a different name
