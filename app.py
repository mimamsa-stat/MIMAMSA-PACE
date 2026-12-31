import streamlit as st
import pandas as pd
import re
import base64
import os
import io
import unicodedata
import json
import urllib.request
from datetime import date, datetime
from pathlib import Path
# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="CO-PO Management Internal",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)    
