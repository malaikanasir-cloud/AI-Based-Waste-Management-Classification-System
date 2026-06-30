# utils.py
import csv
import datetime
import io
import json
import logging
import os
import random
from typing import List, Dict, Any, Optional, Tuple
from PIL import Image

# ──────────────────────────────────────────────────────────────────────────────
# Persistent Logging Setup
# ──────────────────────────────────────────────────────────────────────────────
LOG_FILE = "wasteiq.log"

for handler in logging.root.handlers[:]:
    logging.root.removeHandler(handler)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# ──────────────────────────────────────────────────────────────────────────────
# Constants
# ──────────────────────────────────────────────────────────────────────────────
ADMIN_USERNAME       = "admin"
ADMIN_PASSWORD       = "admin123"
CONFIDENCE_THRESHOLD = 40.0
MIN_IMAGE_DIM        = 100
ALLOWED_EXT          = {"jpg", "jpeg", "png", "webp", "bmp"}
CLASS_NAMES          = ["glass", "metal", "organic", "paper", "plastic"]
MODEL_PATH           = "waste_classifier_mobilenetv2.keras"
DATASET_SIZE_PER_CLASS = 500
HISTORY_FILE         = "wasteiq_history.json"

CATEGORIES = {
    "glass": {
        "color": "#673de6",
        "bg": "#f3f0fe",
        "disposal": "Place in the glass recycling bin. Rinse containers before disposal.",
        "howTo": "Separate by colour if required. Remove metal lids. Wrap broken glass in newspaper before binning.",
    },
    "metal": {
        "color": "#2563eb",
        "bg": "#eff6ff",
        "disposal": "Place in the metal recycling bin. Flatten cans to save space. Clean before disposal.",
        "howTo": "Rinse food tins and drink cans. Aluminium foil can also be recycled — scrunch into a ball first.",
    },
    "organic": {
        "color": "#059669",
        "bg": "#ecfdf5",
        "disposal": "Place in the compost bin. Organic waste can be composted and used as natural fertiliser.",
        "howTo": "Home composting works for fruit/veg scraps and garden waste. Avoid meat, fish or dairy in home compost.",
    },
    "paper": {
        "color": "#d97706",
        "bg": "#fffbeb",
        "disposal": "Place in the paper recycling bin. Keep paper dry and free from food contamination.",
        "howTo": "Flatten cardboard boxes. Remove tape and staples. Shredded paper should go in a sealed bag.",
    },
    "plastic": {
        "color": "#dc2626",
        "bg": "#fef2f2",
        "disposal": "Place in the plastic recycling bin. Check the recycling number on the container bottom.",
        "howTo": "Rinse containers before recycling. Check resin codes 1–7 on the base. Black plastic and film are generally not kerbside recyclable.",
    },
    "other": {
        "color": "#6b7280",
        "bg": "#f9fafb",
        "disposal": "Place in the general waste bin. Could not be confidently classified as recyclable.",
        "howTo": "Items that don't fit standard recycling streams usually go to general waste. Check your local council guide for special drop-off points.",
    },
}

# SVG logo
LOGO_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 40" fill="none">
  <rect x="22" y="22" width="14" height="15" rx="2" fill="white" opacity="0.9"/>
  <rect x="21" y="20" width="16" height="3" rx="1" fill="white" opacity="0.75"/>
  <line x1="26" y1="23" x2="26" y2="36" stroke="#673de6" stroke-width="1.2"/>
  <line x1="29" y1="23" x2="29" y2="36" stroke="#673de6" stroke-width="1.2"/>
  <line x1="32" y1="23" x2="32" y2="36" stroke="#673de6" stroke-width="1.2"/>
  <rect x="27" y="18" width="4" height="2" rx="1" fill="white" opacity="0.75"/>
  <circle cx="10" cy="9" r="3.5" fill="white" opacity="0.9"/>
  <path d="M10 13 L10 21" stroke="white" stroke-width="2.2" stroke-linecap="round"/>
  <path d="M10 15 L16 13 L20 11" stroke="white" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
  <circle cx="21" cy="10" r="2.5" fill="white" opacity="0.85"/>
  <path d="M18 12 Q19 9 21 10" stroke="white" stroke-width="1.2" stroke-dasharray="2,1.5" opacity="0.6" fill="none"/>
  <path d="M10 21 L8 28" stroke="white" stroke-width="2" stroke-linecap="round"/>
  <path d="M10 21 L12 28" stroke="white" stroke-width="2" stroke-linecap="round"/>
</svg>"""

CATEGORY_ICONS = {
    "glass":   """<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M8 2h8v4l2 4v10a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2V10l2-4z"/><path d="M8 10h8"/></svg>""",
    "metal":   """<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="6" y="3" width="12" height="18" rx="2"/><path d="M6 8h12M6 16h12"/></svg>""",
    "organic": """<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M11 20A7 7 0 0 1 4 13V5h8a7 7 0 0 1 7 7 7 7 0 0 1-7 7z"/><path d="M4 5c8 0 13 6 15 15"/></svg>""",
    "paper":   """<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M8 13h8M8 17h8M8 9h2"/></svg>""",
    "plastic": """<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M9 2h6v3l2 2v13a2 2 0 0 1-2 2H9a2 2 0 0 1-2-2V7l2-2z"/><path d="M9 12h6"/></svg>""",
    "other":   """<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="M9.1 9a3 3 0 0 1 5.8 1c0 2-3 3-3 3"/><path d="M12 17h.01"/></svg>""",
}


# ──────────────────────────────────────────────────────────────────────────────
# Persistent History Management
# ──────────────────────────────────────────────────────────────────────────────
def load_persistent_history() -> List[Dict]:
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, 'r', encoding='utf-8') as f:
                history = json.load(f)
                logger.info(f"Loaded {len(history)} records from persistent storage")
                return history
        except Exception as e:
            logger.error(f"Error loading history: {e}")
            return []
    else:
        logger.info("No existing history file found. Starting fresh.")
        return []


def save_persistent_history(history: List[Dict]) -> None:
    try:
        with open(HISTORY_FILE, 'w', encoding='utf-8') as f:
            json.dump(history, f, indent=2, ensure_ascii=False)
        logger.info(f"Saved {len(history)} records to persistent storage")
    except Exception as e:
        logger.error(f"Error saving history: {e}")


def add_to_history(category: str, confidence: float, source: str, disposal: str, history_list: List[Dict]) -> Dict:
    new_entry = {
        "id": len(history_list),
        "timestamp": datetime.datetime.now().strftime("%d %b %Y, %H:%M:%S"),
        "category": category,
        "confidence": confidence,
        "source": source,
        "disposal": disposal
    }
    history_list.insert(0, new_entry)
    save_persistent_history(history_list)
    logger.info(f"Added to history: {category} ({confidence}%)")
    return new_entry


def clear_all_history(history_list: List[Dict]) -> List[Dict]:
    cleared = []
    save_persistent_history(cleared)
    if os.path.exists(HISTORY_FILE):
        os.remove(HISTORY_FILE)
    logger.info("History cleared permanently")
    return cleared


# ──────────────────────────────────────────────────────────────────────────────
# Helper Functions
# ──────────────────────────────────────────────────────────────────────────────
def add_log(log_list: List[Dict], msg: str, typ: str = "info") -> List[Dict]:
    now = datetime.datetime.now().strftime("%H:%M")
    new_logs = [{"time": now, "msg": msg, "type": typ}] + log_list
    if len(new_logs) > 50:
        new_logs = new_logs[:50]
    log_level = {"success": logging.INFO, "info": logging.INFO,
                 "warning": logging.WARNING, "error": logging.ERROR}.get(typ, logging.INFO)
    logger.log(log_level, msg)
    return new_logs


def validate_image(file) -> Tuple[bool, str, Optional[Image.Image]]:
    if file is None:
        return False, "No file provided.", None
    name = getattr(file, "name", "image")
    ext  = name.rsplit(".", 1)[-1].lower() if "." in name else ""
    if ext and ext not in ALLOWED_EXT:
        return False, f"Unsupported format '.{ext}'. Allowed: JPG, PNG, WEBP, BMP.", None
    try:
        img = Image.open(file)
        img.verify()
        file.seek(0)
        img = Image.open(file)
    except Exception:
        return False, "File is not a valid image or appears corrupted.", None
    if img.width < MIN_IMAGE_DIM or img.height < MIN_IMAGE_DIM:
        return False, f"Image too small ({img.width}×{img.height}). Minimum: {MIN_IMAGE_DIM}×{MIN_IMAGE_DIM}px.", None
    return True, "OK", img


def history_to_csv(history_list: List[Dict]) -> bytes:
    buf = io.StringIO()
    w   = csv.writer(buf)
    w.writerow(["ID", "Timestamp", "Category", "Confidence (%)", "Source", "Disposal"])
    for h in history_list:
        w.writerow([h["id"], h["timestamp"], h["category"], h["confidence"], h["source"], h["disposal"]])
    return buf.getvalue().encode("utf-8")


EVAL_METRICS_FILE = "evaluation_metrics.json"


def load_evaluation_metrics() -> Optional[Dict[str, Any]]:
    """Load the real evaluation metrics produced by test_model.py.

    Returns None if the file doesn't exist yet (i.e. test_model.py hasn't
    been run), so the UI can show an honest 'not evaluated yet' state
    instead of fabricated numbers.
    """
    if os.path.exists(EVAL_METRICS_FILE):
        try:
            with open(EVAL_METRICS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading evaluation metrics: {e}")
            return None
    logger.warning(f"{EVAL_METRICS_FILE} not found. Run test_model.py to generate it.")
    return None


def evaluation_report_csv() -> bytes:
    """Export evaluation metrics — sourced from the real test_model.py output,
    never hardcoded, so it can't drift out of sync with the model."""
    metrics = load_evaluation_metrics()
    buf = io.StringIO()
    w = csv.writer(buf)

    if metrics is None:
        w.writerow(["Status", "No evaluation metrics found. Run test_model.py to generate a real report."])
        return buf.getvalue().encode("utf-8")

    w.writerow(["Metric", "Value"])
    w.writerow(["Accuracy",  f"{metrics['accuracy']}%"])
    w.writerow(["Loss",      metrics['loss']])
    w.writerow(["Precision (weighted avg)", metrics['weighted_avg']['precision']])
    w.writerow(["Recall (weighted avg)",    metrics['weighted_avg']['recall']])
    w.writerow(["F1-Score (weighted avg)",  metrics['weighted_avg']['f1_score']])
    w.writerow(["Test Images", metrics['total_test_images']])
    w.writerow([])
    w.writerow(["Category", "Precision", "Recall", "F1-Score", "Support"])
    for cls, vals in metrics['per_class'].items():
        w.writerow([cls.capitalize(), vals['precision'], vals['recall'], vals['f1_score'], vals['support']])

    return buf.getvalue().encode("utf-8")


def get_log_file_content() -> str:
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, 'r') as f:
            return f.read()
    return "No log file found."