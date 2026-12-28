
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

from selenium.webdriver.common.by import By

import re

from selenium.webdriver.remote.webelement import WebElement

#=====================================================================================================

class Handler(FileSystemEventHandler):
    def on_created(self, event):
        if not event.is_directory:
            fname = event.src_path
            re.match(r"?P<>()\.?P<ext>()", fname)
            if fname.endswith(["png", "jpg"]):
                pass

'''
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
        self.label = element.find_element(By.CSS_SELECTOR, "div[role='group']").get_attribute('aria-label')
        self.time = element.find_element(By.TAG_NAME, "time").get_attribute('datetime')
        
        temp = title.get_attribute("href")
        assert temp is not None

        self.path = temp
        self.artist = element.find_element(By.CSS_SELECTOR, "span.soundTitle__usernameText").text

        url_info = re.match(r"https://soundcloud.com/(?P<id>[\w-]+(?P<is_album>/sets)?/[\w-]+)", self.path)

        self.type = "album" if  url_info.group("is_album") else "track"
        self.id = url_info.group("id")

    def __str__(self) -> str:
        return f"{self.title} by {self.artist} ({self.path})"
    
    @property
    def fullname(self) -> str:
        return f"{self.title} by {self.artist}"

    def to_json(self):
        data = {
            'id': self.id,
            'title': self.title,
            'artist': self.artist,
            'type': self.type,
            'label': self.label,
            'path': self.path,
            'upload_time': self.time
        }

        return data

    @classmethod
    def from_json(cls, data: dict):
        obj = cls.__new__(cls)
        obj.id = data['id']
        obj.title = data['title']
        obj.artist = data['artist']
        obj.type = data['type']
        obj.label = data['label']
        obj.path = data['path']
        obj.time = data['upload_time']
        return obj