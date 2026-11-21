#!/bin/bash
yt-dlp --cookies-from-browser firefox --flat-playlist --dump-json https://www.youtube.com/playlist\?list\=WL > /home/eddie/watch_later.json
/bin/python /home/eddie/Documents/software_builds/yt-playlist-time/wl_json_decode.py > ~/General\ Notes/Watch\ Later\ List\ Sorted\ By\ Length.md
