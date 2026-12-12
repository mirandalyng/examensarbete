import streamlit as st
from pathlib import Path
from quiz import logo, header


ASSETS = Path(__file__).parent / "assets"


def page():
    header(ASSETS / "saved.png")
    logo()


if __name__ == "__main__":
    page()
