import os
import shutil
from sklearn.model_selection import train_test_split

# ==============================
# Configuration
# ==============================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SOURCE_DIR = os.path.join(BASE_DIR, "Waste_Dataset_Refined")
DEST_DIR = os.path.join(BASE_DIR, "Waste_Dataset_Split")

# Exact 70/30 split as per teacher's instruction
TRAIN_RATIO = 0.70
TEST_RATIO = 0.30
RANDOM_STATE = 42

# ==============================
# Step 0: Clear Previous Output
# ==============================
if os.path.exists(DEST_DIR):
    print(f"Deleting old split dataset: '{DEST_DIR}'")
    shutil.rmtree(DEST_DIR)

train_dir = os.path.join(DEST_DIR, "train")
test_dir = os.path.join(DEST_DIR, "test")

os.makedirs(train_dir, exist_ok=True)
os.makedirs(test_dir, exist_ok=True)

print(f"Folder structure created (70/30): '{DEST_DIR}'")
print("=" * 60)

# ==============================
# Step 1: Split and Copy
# ==============================
grand_summary = {}

# Filter categories (aapki 5 categories)
categories = [d for d in os.listdir(SOURCE_DIR) if os.path.isdir(os.path.join(SOURCE_DIR, d))]

for category in sorted(categories):
    category_path = os.path.join(SOURCE_DIR, category)

    images = sorted([
        img for img in os.listdir(category_path)
        if img.lower().endswith(('.png', '.jpg', '.jpeg'))
    ])

    if len(images) < 2:
        continue

    # Split into exactly two sets: Train (70%) and Test (30%)
    train_imgs, test_imgs = train_test_split(
        images,
        train_size=TRAIN_RATIO,
        test_size=TEST_RATIO,
        random_state=RANDOM_STATE,
        shuffle=True
    )


    # Helper function to copy files
    def copy_files(files, source, target_folder):
        target_path = os.path.join(DEST_DIR, target_folder, category)
        os.makedirs(target_path, exist_ok=True)
        for f in files:
            shutil.copy(os.path.join(source, f), os.path.join(target_path, f))


    copy_files(train_imgs, category_path, 'train')
    copy_files(test_imgs, category_path, 'test')

    grand_summary[category] = {
        "total": len(images),
        "train": len(train_imgs),
        "test": len(test_imgs),
    }
    print(f"  {category:<10} | Train: {len(train_imgs)} | Test: {len(test_imgs)}")

# ==============================
# Final Summary
# ==============================
print("\n" + "=" * 60)
print(f"{'Category':<12} {'Total':>7} {'Train(70%)':>12} {'Test(30%)':>12}")
print("-" * 60)
for cat, s in grand_summary.items():
    print(f"{cat:<12} {s['total']:>7} {s['train']:>12} {s['test']:>12}")
print("-" * 60)
print(f"Split complete! 2 Folders created in: {DEST_DIR}")