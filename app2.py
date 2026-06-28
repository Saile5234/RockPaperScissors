import streamlit as st
from streamlit_webrtc import webrtc_streamer
import av
import cv2

import threading
import queue

# Class to hold data that's shared between the main app and the webrtc_streamer
# You can't use regular variables OR session states to transfer between the two
# since they're on separate threads, so a thread-safe object is needed
# Currently only player_choice is shared
class SharedData:
    def __init__(self):
        self.lock = threading.Lock()

        # The player's move; defaults to an empty string
        self.img_shape = "null"

# shared = SharedData()

if "shared_data" not in st.session_state:
    st.session_state.shared_data = SharedData()

shared_data = st.session_state.shared_data

# img_shape_queue = queue.Queue()

# from dataclasses import dataclass

# @dataclass
# class ImageData:
#     image_shape: str = ""

# image_data = ImageData()
# image_data_lock = threading.Lock()

def process_frame(img):
    # Get the current frame
    frame = img.to_ndarray(format="bgr24")

    # print(frame.shape)

    # with shared.lock:
    #     shared.img_shape = frame.shape
    #     print(shared.img_shape)

    with shared_data.lock:
        shared_data.img_shape = frame.shape

    # try:
    #     img_shape_queue.put_nowait(frame.shape)
    # except queue.Full:
    #     pass

    # with image_data_lock:
    #     image_data.image_shape = frame.shape

    return av.VideoFrame.from_ndarray(frame, format="bgr24")

webrtc_streamer(key="camera", video_frame_callback=process_frame)

if st.button("Get image shape"):
    # with shared.lock:
    #     st.toast(f'Image shape: {shared.img_shape}')

    img_shape = ""
    with shared_data.lock:
        img_shape = shared_data.img_shape

    # while not img_shape_queue.empty():
    #     img_shape = img_shape_queue.get_nowait()

    # while True:
    #     try:
    #         img_shape = img_shape_queue.get_nowait()
    #     except:

    # with image_data_lock:
    #     img_shape = image_data.image_shape

    st.toast(f'Image shape: {img_shape}')