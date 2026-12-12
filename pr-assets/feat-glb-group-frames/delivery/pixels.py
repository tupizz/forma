"""Compare original and raised floor renders, leaving all images untouched."""
from pathlib import Path
import json
import statistics
from PIL import Image, ImageChops, ImageStat

folder = Path(__file__).resolve().parent


def difference(variant, suffix):
    images = [Image.open(folder / (s + suffix + ".png")).convert("RGB")
              for s in ("kit24", "received-corridor-" + variant)]
    assert images[0].size == images[1].size == (900, 720)
    diff = ImageChops.difference(*images)
    over = ImageChops.lighter(*diff.split()[:2])
    over = ImageChops.lighter(over, diff.getchannel("B"))
    region = (220, 370, 550, 570)
    return {"mae_rgb_255": statistics.mean(ImageStat.Stat(diff).mean),
            "pixels_above_10_in_any_channel": sum(over.histogram()[11:]),
            "region": region,
            "region_mae_rgb_255": statistics.mean(ImageStat.Stat(diff.crop(region)).mean),
            "region_pixels_above_10": sum(over.crop(region).histogram()[11:])}


print(json.dumps({"default": difference("default", ""), "frames": difference("frames", ""),
                  "frames_raised_2mm": difference("frames", "-raised"),
                  "bay_raised_2mm": difference("frames", "-bay")}, indent=2))
