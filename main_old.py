from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import NoSuchWindowException, InvalidSessionIdException
import time
from dataclasses import dataclass, fields, field
from operator import attrgetter
from datetime import datetime, timedelta
import argparse

parser = argparse.ArgumentParser()
parser.add_argument("session", nargs="?", type=str, default=None)
args = parser.parse_args()

print(args)

#======================================================================================================

@dataclass
class Cookie:
    name: str
    value: str|int
    domain: str
    path: str
    secure: bool
    httpOnly: bool
    expires: int #This strictly has to be a number. It's also named 'expires', despite the exported cookies using 'expiry'
    sameSite: str | None

    def to_json(self) -> dict[str, str|int]:
        return {f.name: getattr(self, f.name) for f in fields(self)}

options = Options()
driver = webdriver.Chrome(options=options)

#======================================================================================================

cookies = [
    Cookie(
        "_soundcloud_session",
        args.session,
        "api-auth.soundcloud.com",
        "/",
        True,
        True,
        int((datetime.now() + timedelta(days=1)).timestamp()),
        "Lax"
    ) 
]


'''
Cookie(
    "connect_session",
    "1",
    ".soundcloud.com",
    "/",
    True,
    False,
    1776025426,
    "Lax"
)
'''
#======================================================================================================

def load_cookies():
    # https://stackoverflow.com/questions/63220248/how-to-preload-cookies-before-first-request-with-python3-selenium-chrome-webdri
    
    driver.execute_cdp_cmd('Network.enable', {})

    for cookie in cookies:
        driver.execute_cdp_cmd('Network.setCookie', cookie.to_json())

    driver.execute_cdp_cmd('Network.disable', {})

#=====================================================================================

try:
    load_cookies()
    driver.get("https://soundcloud.com/you/likes")

    html = driver.page_source

    with open("dista.mhtml", "w") as f:
        f.write(html)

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
