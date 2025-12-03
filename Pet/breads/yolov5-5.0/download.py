# -*- coding: utf-8 -*-
import sys
from pathlib import Path

# Add yolov5-5.0 directory to path to find utils
FILE = Path(__file__).resolve()
ROOT = FILE.parents[0]  # YOLOv5 root directory
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))  # add ROOT to PATH

from models.common import *
from utils.google_utils import attempt_download

if __name__ == '__main__':
    print("Downloading official yolov5s.pt...")
    # The function will place the file in the current directory
    attempt_download('yolov5s.pt')
    print("Download complete. The file 'yolov5s.pt' should be in the current directory.")
