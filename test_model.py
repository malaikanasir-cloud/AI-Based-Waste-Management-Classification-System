import os
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'

import numpy as np
import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.preprocessing import image
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from sklearn.metrics import confusion_matrix, classification_report
import seaborn as sns
import json
import random

# ──────────────────────────────────────────────────────────────────────────────
# Configuration
# ──────────────────────────────────────────────────────────────────────────────
BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "waste_classifier_mobilenetv2.keras")
TEST_DIR   = os.path.join(BASE_DIR, "Waste_Dataset_Split", "test")
JSON_PATH  = os.path.join(BASE_DIR, "class_indices.json")

IMG_SIZE   = (224, 224)
BATCH_SIZE = 32

# ──────────────────────────────────────────────────────────────────────────────
# Step 1: Load Model & Class Names
# ──────────────────────────────────────────────────────────────────────────────
print("=" * 60)
print("STEP 1: Loading Model...")
print("=" * 60)

model = tf.keras.models.load_model(MODEL_PATH)
print(f"Model loaded: {MODEL_PATH}")

with open(JSON_PATH, 'r') as f:
    class_indices = json.load(f)

class_names = {v: k for k, v in class_indices.items()}
CLASS_LIST  = [class_names[i] for i in range(len(class_names))]
print(f"Classes: {CLASS_LIST}")

# ──────────────────────────────────────────────────────────────────────────────
# Step 2: Load Test Data
# ──────────────────────────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("STEP 2: Loading Test Dataset...")
print("=" * 60)

test_datagen = ImageDataGenerator(rescale=1.0 / 255)

test_generator = test_datagen.flow_from_directory(
    TEST_DIR,
    target_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    class_mode='categorical',
    shuffle=False
)

print(f"Test samples: {test_generator.samples}")

# ──────────────────────────────────────────────────────────────────────────────
# Step 3: Evaluate Overall Accuracy
# ──────────────────────────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("STEP 3: Evaluating Overall Accuracy...")
print("=" * 60)

loss, accuracy = model.evaluate(test_generator, verbose=1)
print(f"\nTest Accuracy : {accuracy * 100:.2f}%")
print(f"Test Loss     : {loss:.4f}")

# ──────────────────────────────────────────────────────────────────────────────
# Step 4: Predictions for Confusion Matrix
# ──────────────────────────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("STEP 4: Generating Predictions...")
print("=" * 60)

test_generator.reset()
y_pred_probs = model.predict(test_generator, verbose=1)
y_pred       = np.argmax(y_pred_probs, axis=1)
y_true       = test_generator.classes

# ──────────────────────────────────────────────────────────────────────────────
# Step 5: Classification Report (Per-Class Accuracy)
# ──────────────────────────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("STEP 5: Per-Class Accuracy Report")
print("=" * 60)

report = classification_report(y_true, y_pred, target_names=CLASS_LIST)
print(report)

# Save report to text file
report_path = os.path.join(BASE_DIR, "classification_report.txt")
with open(report_path, 'w') as f:
    f.write(f"Test Accuracy: {accuracy * 100:.2f}%\n")
    f.write(f"Test Loss    : {loss:.4f}\n\n")
    f.write(report)
print(f"Report saved to: {report_path}")

# ──────────────────────────────────────────────────────────────────────────────
# Step 5b: Save machine-readable metrics (single source of truth for the app)
# ──────────────────────────────────────────────────────────────────────────────
report_dict = classification_report(y_true, y_pred, target_names=CLASS_LIST, output_dict=True)
cm_for_json = confusion_matrix(y_true, y_pred).tolist()

metrics_payload = {
    "accuracy": round(accuracy * 100, 2),
    "loss": round(loss, 4),
    "total_test_images": int(len(y_true)),
    "correct_predictions": int((y_pred == y_true).sum()),
    "labels": CLASS_LIST,
    "confusion_matrix": cm_for_json,
    "per_class": {
        cls: {
            "precision": round(report_dict[cls]["precision"], 4),
            "recall": round(report_dict[cls]["recall"], 4),
            "f1_score": round(report_dict[cls]["f1-score"], 4),
            "support": int(report_dict[cls]["support"]),
        }
        for cls in CLASS_LIST
    },
    "macro_avg": {
        "precision": round(report_dict["macro avg"]["precision"], 4),
        "recall": round(report_dict["macro avg"]["recall"], 4),
        "f1_score": round(report_dict["macro avg"]["f1-score"], 4),
    },
    "weighted_avg": {
        "precision": round(report_dict["weighted avg"]["precision"], 4),
        "recall": round(report_dict["weighted avg"]["recall"], 4),
        "f1_score": round(report_dict["weighted avg"]["f1-score"], 4),
    },
}

metrics_json_path = os.path.join(BASE_DIR, "evaluation_metrics.json")
with open(metrics_json_path, 'w') as f:
    json.dump(metrics_payload, f, indent=2)
print(f"Machine-readable metrics saved to: {metrics_json_path}")
print("The Streamlit app's Evaluation page now reads this file directly, "
      "so the dashboard always matches whatever test_model.py actually measured.")

# ──────────────────────────────────────────────────────────────────────────────
# Step 6: Confusion Matrix
# ──────────────────────────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("STEP 6: Plotting Confusion Matrix...")
print("=" * 60)

cm = confusion_matrix(y_true, y_pred)

plt.figure(figsize=(10, 8))
sns.heatmap(
    cm,
    annot=True,
    fmt='d',
    cmap='Blues',
    xticklabels=CLASS_LIST,
    yticklabels=CLASS_LIST
)
plt.title('Waste Classification Confusion Matrix', fontsize=14, fontweight='bold')
plt.ylabel('True Label',      fontsize=12)
plt.xlabel('Predicted Label', fontsize=12)
plt.tight_layout()

cm_path = os.path.join(BASE_DIR, "confusion_matrix_results.png")
plt.savefig(cm_path, dpi=150)
plt.show()
print(f"Confusion matrix saved: {cm_path}")

# ──────────────────────────────────────────────────────────────────────────────
# Step 7: Random Image Predictions (Visual Test)
# ──────────────────────────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("STEP 7: Random Image Visual Test (10 samples)...")
print("=" * 60)

all_classes = [
    c for c in os.listdir(TEST_DIR)
    if os.path.isdir(os.path.join(TEST_DIR, c))
]

fig = plt.figure(figsize=(18, 8))
gs  = gridspec.GridSpec(2, 5, figure=fig)

for i in range(10):
    selected_class = random.choice(all_classes)
    class_path     = os.path.join(TEST_DIR, selected_class)
    all_images     = [
        f for f in os.listdir(class_path)
        if f.lower().endswith(('.jpg', '.jpeg', '.png'))
    ]
    selected_img   = random.choice(all_images)
    img_path       = os.path.join(class_path, selected_img)

    img_load  = image.load_img(img_path, target_size=IMG_SIZE)
    img_array = image.img_to_array(img_load)
    img_array = np.expand_dims(img_array, axis=0) / 255.0

    preds      = model.predict(img_array, verbose=0)
    class_idx  = np.argmax(preds[0])
    confidence = np.max(preds[0]) * 100
    predicted  = class_names[class_idx].upper()
    actual     = selected_class.upper()

    is_correct = predicted.lower() == actual.lower()
    color      = 'green' if is_correct else 'red'
    status     = '✓' if is_correct else '✗'

    ax = fig.add_subplot(gs[i // 5, i % 5])
    ax.imshow(img_load)
    ax.set_title(
        f"{status} Pred: {predicted}\nActual: {actual}\n{confidence:.1f}%",
        fontsize=8,
        color=color,
        fontweight='bold'
    )
    ax.axis('off')

    print(f"  [{status}] Actual: {actual:<10} | Predicted: {predicted:<10} | Confidence: {confidence:.1f}%")

plt.suptitle('Random Test Predictions (Green=Correct, Red=Wrong)',
             fontsize=12, fontweight='bold')
plt.tight_layout()

visual_path = os.path.join(BASE_DIR, "test_predictions_visual.png")
plt.savefig(visual_path, dpi=150)
plt.show()
print(f"\nVisual test saved: {visual_path}")

# ──────────────────────────────────────────────────────────────────────────────
# Final Summary
# ──────────────────────────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("TESTING COMPLETE!")
print(f"  Overall Accuracy    : {accuracy * 100:.2f}%")
print(f"  Confusion Matrix    : confusion_matrix_results.png")
print(f"  Classification Report: classification_report.txt")
print(f"  Visual Predictions  : test_predictions_visual.png")
print("=" * 60)