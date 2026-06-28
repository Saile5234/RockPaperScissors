import streamlit as st
from streamlit_webrtc import webrtc_streamer
import av

from ultralytics import YOLO
import random

import threading

# Get our model
model = YOLO("model.pt")

# The scores for the player and computer
if not "player_score" in st.session_state:
    st.session_state.player_score = 0

if not "computer_score" in st.session_state:
    st.session_state.computer_score = 0

# Class to hold data that's shared between the main app and the webrtc_streamer
# You can't use regular variables OR session states to transfer between the two
# since they're on separate threads, so a thread-safe object is needed
# Currently only player_choice is shared
class SharedData:
    def __init__(self):
        self.lock = threading.Lock()

        # The player's move; defaults to an empty string
        self.player_choice = ""

if "shared_data" not in st.session_state:
    st.session_state.shared_data = SharedData()

# Get a reference to the SharedData object so that the webrtc_streamer thread
# can access it
shared_data = st.session_state.shared_data

# Stores logged events (ie. moves made) so that they can be displayed
class EventLog:
    def __init__(self):
        self.messages = []
    
    def add(self, message):
        self.messages.append(message)

    def clear(self):
        self.messages.clear()

    def get_log(self):
        return "\n".join(self.messages)
    
if "log" not in st.session_state:
    st.session_state.log = EventLog()

keyBeatsValue = {
    "Rock":"Scissors",
    "Paper":"Rock",
    "Scissors":"Paper"
}

st.set_page_config(layout="wide") 

st.title('Rock Paper Scissors')

# Get a frame from the webrtc_streamer and feed it into the model
def process_frame(img):
    # reset player choice
    player_choice = ""

    # Get the current frame
    frame = img.to_ndarray(format="bgr24")

    result = model.predict(frame,verbose=False)
    annotated_frame = result[0].plot()

    for box in result[0].boxes:
        classID = int(box.cls[0])
        player_choice = model.names[classID]
        break

    with shared_data.lock:
        shared_data.player_choice = player_choice
        print("player choice is",shared_data.player_choice)

    return av.VideoFrame.from_ndarray(annotated_frame, format="bgr24")

# Tutorial popup
@st.dialog("Tutorial")
def open_tutorial_popup(name):
    st.markdown("""
    1. Click the red START button to start your webcam. After a moment, you should see your webcam feed on the left
    2. Make a gesture (rock, paper, or scissors). The video feed will show you the currently detected gesture.
    3. Click on "Capture Image" to capture the current frame. The computer will then make its move, and the result will be shown.
    4. Repeat until either player wins 2/3 rounds
    """)

# Popup that appears when someone wins
@st.dialog("Game Over")
def open_game_over_popup(outcome):
    st.write(f"Game Over. {outcome}")
    st.write(f"Press OK to reset the app.")

    # Reset app state (NOT touching the shared_data since it's still needed)
    if st.button("Ok"):
        st.session_state.player_score = 0
        st.session_state.computer_score = 0
        st.session_state.log.clear()
        st.rerun()

# Display camera feed and other elements side by side
left, right = st.columns(2)

with left:
    webrtc_streamer(key="camera", video_frame_callback=process_frame, media_stream_constraints={"video":True, "audio":False})

with right:
    if st.button("How to play?", use_container_width=True):
        open_tutorial_popup("Tutorial")

    if st.button("Capture Image", shortcut="F", use_container_width=True):
        player_choice = ""

        with shared_data.lock:
            player_choice = shared_data.player_choice
        
        print("player choice is now",player_choice)

        # If we detected a move
        if player_choice != "":
            # Computer chooses randomly from the possible moves
            computer_choice = model.names[random.randint(0,len(model.names)-1)]

            logText = f"You chose {player_choice} and Computer chose {computer_choice}. "

            # If the player's move beats the computer's move
            if keyBeatsValue[player_choice] == computer_choice:
                print("Player wins!")
                logText += "You win! 🎉"

                st.session_state.player_score += 1
            elif keyBeatsValue[computer_choice] == player_choice: # If the computer's move beats the player's move
                print("Computer wins!")
                logText += "Computer wins! 🖥️"

                st.session_state.computer_score += 1
            else: # If neither move beats the other
                print("Tie!")
                logText += "Tie!"

            st.session_state.log.add(logText)
        else:
            st.session_state.log.add("No gesture detected, try again.")

        # If either player has won 2/3 rounds, declare them the winner
        if st.session_state.player_score >= 2:
            open_game_over_popup("You win!")
            st.balloons()
        elif st.session_state.computer_score >= 2:
            open_game_over_popup("Computer wins!")

    # Display player score and computer score side by side
    col1, col2 = st.columns(2)

    with col1:
        st.metric(label="Your Score",value=st.session_state.player_score)

    with col2:
        st.metric(label="Computer Score", value=st.session_state.computer_score)
    
    # Display event log
    st.text_area("Log", value=st.session_state.log.get_log(), height=250, disabled=True)