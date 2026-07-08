from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement
from selenium.common.exceptions import NoSuchWindowException, InvalidSessionIdException
import time
from dataclasses import dataclass, fields, field
from operator import attrgetter
from datetime import datetime, timedelta
import argparse
import yt_dlp

from more_itertools import divide
from multiprocessing import Process, Pool
from concurrent.futures import ProcessPoolExecutor

import os
import re
import subprocess


from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

#=====================================================================================================

parser = argparse.ArgumentParser()
parser.add_argument("username", type=str)
args = parser.parse_args()

options = Options()
driver = webdriver.Chrome(options=options)

track_dict = {}

#=====================================================================================================

'''
class Handler(FileSystemEventHandler):
    def on_created(self, event):
        if not event.is_directory:
            fname = event.src_path
            re.match(r"?P<>()\.?P<ext>()", fname)
            if fname.endswith(["png", "jpg"]):


observer = Observer()
observer.schedule(Handler(), path=".", recursive=False)
observer.start()
'''

#=====================================================================================================

class Track:
    title: str
    artist: str
    path: str
    sound_ext: str
    thumb_ext: str
    

    def __init__(self, element: WebElement):
        title = element.find_element(By.CSS_SELECTOR, ".soundTitle__title")
        self.title = title.find_element(By.CSS_SELECTOR, "span").text

        temp = title.get_attribute("href")
        assert temp is not None
        self.path = temp

        self.artist = element.find_element(By.CSS_SELECTOR, "span.soundTitle__usernameText").text

    def __str__(self) -> str:
        return f"{self.title} by {self.artist} ({self.path})"
    
    @property
    def fullname(self) -> str:
        return f"{self.title} by {self.artist}"
    
#=====================================================================================================

def download(tracks: list[Track]):
    with yt_dlp.YoutubeDL({
        "format": "best",
        "writethumbnail": True,
        "outtmpl": "%(title)s.%(ext)s"
    }) as ydl:
        ydl.download([track.path for track in tracks])

#=====================================================================================================

try:
    driver.get(f"https://soundcloud.com/{args.username}/likes")

    driver.execute_script("window.scrollBy(0, 9999);")

    tracks: list[Track] = []
    while len(tracks) == 0:
        tracks += [Track(elem) for elem in driver.find_elements(By.CLASS_NAME, "soundList__item")]


    #Download tracks
    
    '''
    for track in tracks:
        print(track)
        downloader.download([track.path])
    '''
    with ProcessPoolExecutor(max_workers=6) as ex:
        ex.map(download, divide(6, tracks))


    os.mkdir("final")

    #Embed thumbnails
    for track in tracks:
        img_ext = None
        mus_ext = None

        for ext in ["jpg", "png"]:
            if os.path.isfile(f"{track.title}.{ext}"):
                img_ext = ext
                break

        for ext in ["m4a", "mp3"]:
            if os.path.isfile(f"{track.title}.{ext}"):
                mus_ext = ext
                break

        cmd = [
            "ffmpeg",
            "-i", f"{track.title}.{mus_ext}",
            "-i", f"{track.title}.{img_ext}",
            "-map", "0:a",
            "-map", "1:v",
            "-c", "copy",
            "-disposition:v:0", "attached_pic",
            "-id3v2_version", "3",
            "-metadata", f"title={track.title}",
            "-metadata", f"artist={track.artist}",
            f"final/{track.title} by {track.artist}.{mus_ext}"
        ]

        subprocess.run(cmd, check=True)


    while True:
        try:
            driver.current_window_handle
        except (NoSuchWindowException, InvalidSessionIdException) as e:
            raise NoSuchWindowException
        time.sleep(1)

except NoSuchWindowException:
    print("Closed window")
except KeyboardInterrupt:
    print("Interrupted by user")
