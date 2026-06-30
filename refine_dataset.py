import os
import cv2
import shutil
from PIL import Image
from tqdm import tqdm
import imagehash

# ==============================
# Configuration
# ==============================
RAW_DATA_DIR      = "Waste_Dataset_Raw"
REFINED_DATA_DIR  = "Waste_Dataset_Refined"

CATEGORIES        = ["glass", "metal", "organic", "paper", "plastic"]

IMAGE_SIZE       = 224

BLUR_THRESHOLD   = 55.0


if os.path.exists(REFINED_DATA_DIR):
    print(f"Deleting old refined dataset: '{REFINED_DATA_DIR}'")
    shutil.rmtree(REFINED_DATA_DIR)

os.makedirs(REFINED_DATA_DIR, exist_ok=True)
for category in CATEGORIES:
    os.makedirs(os.path.join(REFINED_DATA_DIR, category), exist_ok=True)

print(f"Folder structure created: '{REFINED_DATA_DIR}'")
print("=" * 60)

# ==============================
# Processing Functions
# ==============================

def is_corrupt_or_blurry(path):
    img = cv2.imread(path)
    if img is None:
        return True, "corrupt"

    gray     = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    variance = cv2.Laplacian(gray, cv2.CV_64F).var()

    if variance < BLUR_THRESHOLD:
        return True, "blurry"

    return False, "ok"


def resize_to_224(path):
    try:
        img = Image.open(path).convert("RGB")
        img.thumbnail((IMAGE_SIZE, IMAGE_SIZE), Image.Resampling.LANCZOS)

        canvas   = Image.new("RGB", (IMAGE_SIZE, IMAGE_SIZE), (255, 255, 255))
        x_offset = (IMAGE_SIZE - img.width)  // 2
        y_offset = (IMAGE_SIZE - img.height) // 2
        canvas.paste(img, (x_offset, y_offset))
        return canvas

    except Exception as e:
        print(f"   Resize error: {e}")
        return None


# ==============================
# Main Processing Loop
# ==============================
total_raw  = 0
total_kept = 0
grand_summary = {}

for category in CATEGORIES:
    raw_path     = os.path.join(RAW_DATA_DIR, category)
    refined_path = os.path.join(REFINED_DATA_DIR, category)

    if not os.path.exists(raw_path):

        print(f"ERROR: Folder '{category}' not found in raw data!")
        continue

    all_files = sorted([
        f for f in os.listdir(raw_path)
        if f.lower().endswith(('.png', '.jpg', '.jpeg'))
    ])

    seen_hashes      = set()
    kept             = 0
    corrupt_removed  = 0
    blur_removed     = 0
    duplicate_removed = 0

    print(f"\nProcessing [{category.upper()}] — {len(all_files)} images found")

    for filename in tqdm(all_files, desc=f"  Refining {category}"):
        file_path = os.path.join(raw_path, filename)

        unusable, reason = is_corrupt_or_blurry(file_path)
        if unusable:
            if reason == "corrupt":
                corrupt_removed += 1
            else:
                blur_removed += 1
            continue

        img = resize_to_224(file_path)
        if img is None:
            corrupt_removed += 1
            continue

        h = imagehash.phash(img)
        if h in seen_hashes:
            duplicate_removed += 1
            continue
        seen_hashes.add(h)

        save_name = f"{category}_{kept:04d}.jpg"
        img.save(os.path.join(refined_path, save_name))
        kept += 1

    raw_count  = len(all_files)
    total_raw  += raw_count
    total_kept += kept
    grand_summary[category] = {
        "raw": raw_count, "kept": kept,
        "blur_removed": blur_removed,
        "corrupt_removed": corrupt_removed,
        "duplicate_removed": duplicate_removed,
    }

# ==============================
# Final Summary
# ==============================
print("\n" + "=" * 60)
print("FINAL PREPROCESSING SUMMARY (5 CATEGORIES)")
print("=" * 60)
print(f"{'Category':<12} {'Raw':>6} {'Kept':>6} {'Blur':>6} {'Corrupt':>8} {'Dupes':>7}")
print("-" * 60)
for cat, s in grand_summary.items():
    print(f"{cat:<12} {s['raw']:>6} {s['kept']:>6} {s['blur_removed']:>6} {s['corrupt_removed']:>8} {s['duplicate_removed']:>7}")
print("-" * 60)
print(f"{'TOTAL':<12} {total_raw:>6} {total_kept:>6}")
print("=" * 60)
print(f"\nRefined dataset saved to: '{REFINED_DATA_DIR}'")