#!/bin/bash
# usage: ./make-pictures.sh <sculta binary>   (the picture does not depend on the build)
cd "$(dirname "$0")" && "$1" render --scene --camera camera.json --out gap.png picture-gap.sculta > /dev/null
