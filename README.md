# ☁ Soundcloud Archiver
This project is about extracting your liked Soundcloud tracks into a JSON file, then downloading these tracks using yt-dlp, with embedded thumbnails and metadata. 

# Features

- Input your username and download all your favorite tracks. No login credentials are necessary, as these pages are public

- Various metadata is tracked, like the track name, upload date, uploader and artist. The scraper also distinguishes between liked tracks and liked albums

- Thumbnails are automatically embedded into the downloaded tracks

- The web scraper loads Soundcloud's dynamic list of tracks through simulated scrolling. At each point, it captures any newly revealed tracks through appropriate relative CSS selectors

- You can stop the web scraper as soon as it finds a given track, through command-line arguments

- If you stop the downloader, it will skip already downloaded tracks the next time you run it

- Optionally use cookies for higher quality downloads

# Setup

First, clone this repository and enter the directory:
```shell
git clone https://github.com/PKalozoumis/soundcloud-archiver.git

cd soundcloud-archiver
```


### Required installs
The following packages must be installed:
```shell
sudo apt install ffmpeg
```

### Python 
This project uses uv for Python dependencies. It is highly recommended that you install it first by following the [official instructions](https://docs.astral.sh/uv/getting-started/installation/#__tabbed_1_1).

Once installed, create the virtual environment. This will download Python 3.12, if you don't have it already, and install all the required packages:
```shell
uv sync
```

Remember to activate the environment:
```shell
source .venv/bin/activate
```

### Using cookies (optional)
You can use the scripts without any cookies. The `get-likes.py` script simply accesses your Likes page, which is public and doesn't need cookies for anything. The download script can also download tracks freely, but is subject to rate limiting. Soundcloud imposes a limit of "600 requests every 10 minutes", so if you're downloading hundreds of songs, you may have to do it in batches. Cookies may help mitigate this slightly. They also allow access to higher-quality formats (without it you will often get a warning like `Original download format is only available for registered users.`

To use cookies, you can [use ffmpeg to extract them from your browser](https://github.com/yt-dlp/yt-dlp/wiki/FAQ#how-do-i-pass-cookies-to-yt-dlp). ffmpeg expects cookies in the Netscape format, and can be obtained through the following command:

```
yt-dlp --cookies-from-browser brave --cookies cookies.txt
```

> [!TIP]
> This command may not work on Windows. For this reason, yt-dlp recommends that you use the [Get cookies.txt LOCALLY](https://chromewebstore.google.com/detail/get-cookiestxt-locally/cclelndahbckbenkjhflpdbgdldlbecc) browser plugin, although I personally chose to avoid it.

After you get the file, simply place it in the base of this repository. Be really careful with it, **as you most certainly do not want this file to leak!**

# How to Run

### Generating a list
To get a list of all your liked tracks, simply run the following:
```shell
python get-likes.py <your-soundcloud-username>
```

This will generate a JSON file named `<your-soundcloud-username>_tracks.json`.

By default, the scraper runs headless. You can make the Selenium browser visible like so:
```shell
python get-likes.py <your-soundcloud-username> --head
``` 

You can also stop the scraping process at any point, either by limiting the max number of tracks or by providing a track ID to stop at:
```shell
#Stop after the first 10 tracks
python get-likes.py <your-soundcloud-username> --limit 10

#Stop when you encounter track with ID artist/my-theme
python get-likes.py <your-soundcloud-username> --stop artist/my-theme
```

### Downloading

To download the tracks in your list, run the following:
```shell
python download.py <your-soundcloud-username>
```

This will store the downloaded tracks under `result/<your-soundcloud-username>`

By default, it uses only one process. Using more processes is faster, but also a faster way to get rate-limited:
```shell
#Use 4 processes
python download.py <your-soundcloud-username> -n 4
```

To download only the most recent tracks on the list:
```shell
#Only download 10 tracks
python download.py <your-soundcloud-username> --limit 10
```

To use the `cookies.txt` file from earlier:
```shell
python download.py <your-soundcloud-username> --cookies
```

To delete all your tracks:
```shell
python download.py <your-soundcloud-username> --clear
```

# Plans for the future
I would like to store this information in a database and have a REST API that checks for new tracks and gives you the JSON data needed to download them, effectively syncing your local database with your SoundCloud account. This would rely on the crawler's ability to stop after a specified track is encountered. I have no idea what the purpose of this is, it just sounds cool (something something self-hosting).