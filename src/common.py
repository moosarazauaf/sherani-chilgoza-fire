"""Shared Earth Engine set-up for the Sherani fire study."""
import os
import sys

FLOOD_MAP = r"C:/Users/Moosa/OneDrive/Desktop/Flood map"
BOX = [69.3, 30.9, 70.5, 31.9]  # Sherani district and the Sulaiman range around it


def init():
    sys.path.insert(0, FLOOD_MAP + "/backend")
    from dotenv import load_dotenv
    load_dotenv(FLOOD_MAP + "/backend/.env")
    load_dotenv(FLOOD_MAP + "/.env")
    cwd = os.getcwd()
    os.chdir(FLOOD_MAP + "/backend")  # the key path in .env is relative to the backend
    from gee_layers import init_ee
    init_ee()
    os.chdir(cwd)
    import ee
    return ee
