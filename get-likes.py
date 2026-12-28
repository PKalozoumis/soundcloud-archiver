from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By

from selenium.common.exceptions import NoSuchWindowException, InvalidSessionIdException

import argparse

import time
import json
from rich.console import Console
from rich.table import Table
from common import Track

console = Console()
    
#=====================================================================================================

#Helps us find a music track with a specific URL
#Used for knowing where to continue from after scrolling
def item_of_id(id):
    return f".soundList__item:has(.soundTitle__title[href=\"/{id}\"])"

#Helps us find a music track with a specific URL
#Used for knowing where to stop, if args.stop has a value
def stop_id(id):
    return f".soundList__item .soundTitle__title[href=\"/{id}\"]"

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("username", type=str)
    groups = parser.add_mutually_exclusive_group()
    groups.add_argument("-l", "--limit", help="Number of tracks to archive, starting from most recent", type=int, default=None)
    groups.add_argument("-s", "--stop", help="ID of the last track to stop at, not including it", type=str, default=None)
    parser.add_argument("-d", "--head", help="Show Selenium window", action="store_true", default=False)
    args = parser.parse_args()

    options = webdriver.ChromeOptions()
    if not args.head:
        options.add_argument("--headless=new")

    driver = webdriver.Chrome(options=options)

    try:
        driver.get(f"https://soundcloud.com/{args.username}/likes")
        time.sleep(2)

        #Accept everything that will happen from now on
        driver.find_element(By.CSS_SELECTOR, "button#onetrust-accept-btn-handler").click()
        time.sleep(1)

        #t1 = time.time()

        tracks: list[Track] = []
        prev_y = None
        prev_id = None
        round_num = 0
        while True:
            footer = driver.find_element(By.CSS_SELECTOR, "div.l-footer")
            delta_y = footer.rect['y']

            if not prev_y:
                prev_y = delta_y
            elif prev_y == delta_y:
                break

            webdriver.ActionChains(driver)\
                .scroll_by_amount(0, delta_y)\
                .perform()

            #Determines the upper bound
            if args.stop and driver.find_elements(By.CSS_SELECTOR, f".soundTitle__title[href=\"/{args.stop}\"]"):
                base_item_selector = f".soundList__item:has(~ {stop_id(args.stop)})"
            else:
                base_item_selector =  ".soundList__item"

            #Determines the lower bound
            if not prev_id:
                full_item_selector = base_item_selector
            else:
                full_item_selector = f"{item_of_id(prev_id)} ~ {base_item_selector}"

            new_tracks = [Track(elem) for elem in driver.find_elements(By.CSS_SELECTOR, full_item_selector)]
            tracks += new_tracks
            prev_id = tracks[-1].id

            #Limit tracks
            #-------------------------------------------------------------------------------------------
            if args.limit and len(tracks) > args.limit:
                new_tracks = new_tracks[:-(len(tracks)-args.limit)]
                tracks = tracks[:args.limit]

            #Pretty printing
            #-------------------------------------------------------------------------------------------
            console.print(f"Adding {len(new_tracks)} new tracks. Total: {len(tracks)}")
            table = Table()
            table.add_column("Label")
            table.add_column("URL")
            for i, track in enumerate(new_tracks):
                table.add_row(f"[cyan]{len(tracks) - len(new_tracks) + i + 1:02}.[/cyan]{track.label}", track.path)
            console.print(table)

            #print(f"Scrolling ({delta_y})...")
            prev_y = delta_y
            round_num += 1

            if len(tracks) == args.limit:
                break

        #print(f"Total time: {round(time.time() - t1)}s")

    except NoSuchWindowException:
        print("Closed window")
    except KeyboardInterrupt:
        print("Interrupted by user")

    print("Exporting...")
    with open(f"{args.username}_tracks.json", "w") as f:
        json.dump([track.to_json() for track in tracks], f, indent="\t")


if __name__ == "__main__":
    main()
