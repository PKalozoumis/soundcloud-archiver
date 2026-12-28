
from more_itertools import divide
from multiprocessing import Pool
from functools import partial

import yt_dlp

import os
import json

import argparse

from common import Track
from pathlib import Path
import shutil
from rich.console import Console
from rich.prompt import Confirm
import glob

console = Console()

args = None

#=====================================================================================================

def download_worker(output_dir, tracks: list[Track], *, use_cookies: bool = False):
    with yt_dlp.YoutubeDL({
        "format": "best",
        "writethumbnail": True,
        "outtmpl": str(output_dir / "%(title)s.%(ext)s"),
        "quiet": True,
        'cookiefile': 'cookies.txt' if use_cookies else None,
        "postprocessors": [
            {
                "key": "FFmpegMetadata",
                "add_metadata": True,
            },
            {
                "key": "EmbedThumbnail",
            }
        ],
    }) as ydl:
        for track in tracks:
            try:
                info = ydl.extract_info(track.path, download=False)
                info["title"] = f"{track.index}.{track.title}"
                info["artist"] = track.artist
                ydl.process_info(info)
                console.print(f"[green]Downloading track [cyan]{track.label}\n")
            except yt_dlp.utils.DownloadError:
                console.print(f"[red]Skipping track [cyan]{track.label}\n")


#=====================================================================================================

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("username", type=str)
    parser.add_argument("-n", "--nprocs", help="Number of parallel processes to use for download", default=1, type=int)
    parser.add_argument("-l", "--limit", help="Number of tracks to download, starting from most recent", default=None, type=int)
    parser.add_argument("-c", "--clear", help="Clear old tracks", action="store_true", default=False)
    parser.add_argument("--cookies", help="Use external cookies.txt file for Soundcloud", action="store_true", default=False)
    args = parser.parse_args()

    if args.clear:
        console.print("\n[red]WARNING[/red]: You ran the script with the -c,--clear option. This will [red]delete[/red] all your tracks.")
        if not Confirm.ask("\n[yellow]Are you sure you want to proceed?", default=False):
            console.print("\n[yellow]Aborted.[/yellow]")
            raise SystemExit(0)

        if not Confirm.ask("\n[red]Are you ABSOLUTELY sure[/red] you want to proceed???", default=False):
            console.print("\n[yellow]Aborted.[/yellow]")
            raise SystemExit(0)

    with open(f"{args.username}_tracks.json", "r") as f:
        tracks = json.load(f)[:args.limit]

    #Get tracks
    #------------------------------------------------------------------------------------------
    tracks = [Track.from_json(track) for track in tracks]

    #Filter out albums
    tracks = [track for track in tracks if track.type == "track"]

    #Give each track a number
    #Older tracks have smaller numbers, so that new tracks can be added to the archive later, while maintaining order
    for i, track in enumerate(tracks):
        track.index = len(tracks) - i

    console.print("Skipped tracks")
    console.print([track.label for track in tracks if len(glob.glob(f"./result/{args.username}/{track.index}.*")) == 1])
    
    #Keep files that either need to be downloaded
    #...or have been downloaded partially, before being merged into one file
    if not args.clear:
        tracks = [track for track in tracks if len(glob.glob(f"./result/{args.username}/{track.index}.*")) != 1]

    #Directories
    #------------------------------------------------------------------------------------------
    if args.clear:
        shutil.rmtree(f"result/{args.username}")

    if not os.path.exists("result"):
        os.mkdir("result")

    if not os.path.exists(f"result/{args.username}"):
        os.mkdir(f"result/{args.username}")

    #Work
    with Pool(processes=args.nprocs) as pool:
        pool.map(partial(download_worker, Path("result")/args.username, use_cookies=args.cookies), divide(args.nprocs, tracks))

if __name__ == "__main__":
    main()