#!/bin/sh
set -eu
live=csc418-api
tag="csc418-api:$GIT_COMMIT"
probe="$live-probe-$BUILD_NUMBER"
docker run -d --name "$probe" -p 127.0.0.1::8000 "$tag"
trap 'docker rm -f "$probe" >/dev/null 2>&1 || true' EXIT
endpoint=$(docker port "$probe" 8000/tcp)
python3 ci/check.py "http://$endpoint"
old=$(docker ps -aq --filter "name=^/${live}$")
backup="$live-previous-$BUILD_NUMBER"
if [ -n "$old" ]; then
    docker rename "$live" "$backup"
    docker stop "$backup"
fi
if docker run -d --restart unless-stopped --name "$live" -p 8000:8000 "$tag" &&
    python3 ci/check.py http://127.0.0.1:8000; then
    if [ -n "$old" ]; then docker rm "$backup"; fi
else
    docker rm -f "$live" || true
    if [ -n "$old" ]; then docker rename "$backup" "$live"; docker start "$live"; fi
    exit 1
fi
