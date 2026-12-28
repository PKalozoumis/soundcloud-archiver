from operator import attrgetter
from datetime import datetime, timedelta
from more_itertools import divide

from selenium import webdriver

from multiprocessing import Process, Pool

import yt_dlp

import os
import sys
import re
import subprocess
import json

import argparse

from common import Track
from pathlib import Path

#=====================================================================================================

output_dir = Path("result")

def download_worker(tracks: list[Track]):
    with yt_dlp.YoutubeDL({
        "format": "best",
        "writethumbnail": True,
        "outtmpl": str(output_dir / "%(title)s.%(ext)s")
    }) as ydl:
        ydl.download([track.path for track in tracks])

#=====================================================================================================

def embed_thumbnails():
    img_ext = None
    mus_ext = None

    files = os.listdir(output_dir)
    fo
    files = [f for f in files if re.match(r"(title)\.(jpg|png)$", f)]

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
        f"{output_dir}/{track.title} by {track.artist}.{mus_ext}"
    ]

    subprocess.run(cmd, check=True)

#=====================================================================================================

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-n", "--nprocs", help="Number of parallel processes to use for download", default=1, type=int)
    parser.add_argument("-l", "--limit", help="Number of tracks to download, starting from most recent", default=None, type=int)
    args = parser.parse_args()

    '''

    with open("tracks.json", "r") as f:
        tracks = json.load(f)[:args.limit]

    tracks = [Track.from_json(track) for track in tracks]

    if not os.path.exists("result"):
            os.mkdir("result")

    with Pool(processes=args.nprocs) as pool:
        pool.map(download_worker, divide(args.nprocs, tracks))
    '''
    embed_thumbnail()

    sys.exit()

if __name__ == "__main__":
    main()