import os
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'

import numpy as np
import tensorflow as tf
from tensorflow.keras import layers, models, callbacks
from tensorflow.keras.preprocessing.image import ImageDataGenerator
import matplotlib.pyplot as plt
import json

# ──────────────────────────────────────────────────────────────────────────────
# Configuration
# ──────────────────────────────────────────────────────────────────────────────
BASE_DIR        = os.path.dirname(os.path.abspath(__file__))
TRAIN_DIR       = os.path.join(BASE_DIR, "Waste_Dataset_Split", "train")
TEST_DIR        = os.path.join(BASE_DIR, "Waste_Dataset_Split", "test")
MODEL_PATH      = os.path.join(BASE_DIR, "waste_classifier_mobilenetv2.keras")
CLASS_JSON_PATH = os.path.join(BASE_DIR, "class_indices.json")

IMG_SIZE   = (224, 224)
BATCH_SIZE = 32
EPOCHS     = 20

# ──────────────────────────────────────────────────────────────────────────────
# Step 1: Data Generators (with Augmentation for Training)
# ──────────────────────────────────────────────────────────────────────────────
print("=" * 60)
print("STEP 1: Loading Dataset...")
print("=" * 60)

train_datagen = ImageDataGenerator(
    rescale=1.0 / 255,
    rotation_range=20,
    width_shift_range=0.2,
    height_shift_range=0.2,
    shear_range=0.2,
    zoom_range=0.2,
    horizontal_flip=True,
    fill_mode='nearest'
)

test_datagen = ImageDataGenerator(rescale=1.0 / 255)

train_generator = train_datagen.flow_from_directory(
    TRAIN_DIR,
    target_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    class_mode='categorical',
    shuffle=True
)

test_generator = test_datagen.flow_from_directory(
    TEST_DIR,
    target_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    class_mode='categorical',
    shuffle=False
)

# Save class indices
class_indices = train_generator.class_indices
with open(CLASS_JSON_PATH, 'w') as f:
    json.dump(class_indices, f, indent=4)

print(f"\nClasses found: {class_indices}")
print(f"Training samples  : {train_generator.samples}")
print(f"Testing  samples  : {test_generator.samples}")
print(f"Class indices saved to: {CLASS_JSON_PATH}")

# ──────────────────────────────────────────────────────────────────────────────
# Step 2: Build Model (MobileNetV2 Transfer Learning)
# ──────────────────────────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("STEP 2: Building Model (MobileNetV2)...")
print("=" * 60)

num_classes = len(class_indices)

base_model = tf.keras.applications.MobileNetV2(
    input_shape=(224, 224, 3),
    include_top=False,
    weights='imagenet'
)
base_model.trainable = False  # Freeze base layers

model = models.Sequential([
    base_model,
    layers.GlobalAveragePooling2D(),
    layers.Dense(256, activation='relu'),
    layers.Dropout(0.3),
    layers.Dense(128, activation='relu'),
    layers.Dropout(0.2),
    layers.Dense(num_classes, activation='softmax')
])

model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=0.001),
    loss='categorical_crossentropy',
    metrics=['accuracy']
)

model.summary()

# ──────────────────────────────────────────────────────────────────────────────
# Step 3: Callbacks
# ──────────────────────────────────────────────────────────────────────────────
callback_list = [
    callbacks.EarlyStopping(
        monitor='val_accuracy',
        patience=5,
        restore_best_weights=True,
        verbose=1
    ),
    callbacks.ReduceLROnPlateau(
        monitor='val_loss',
        factor=0.5,
        patience=3,
        min_lr=1e-6,
        verbose=1
    ),
    callbacks.ModelCheckpoint(
        filepath=MODEL_PATH,
        monitor='val_accuracy',
        save_best_only=True,
        verbose=1
    )
]

# ──────────────────────────────────────────────────────────────────────────────
# Step 4: Train Model
# ──────────────────────────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print(f"STEP 3: Training for {EPOCHS} Epochs...")
print("=" * 60)

history = model.fit(
    train_generator,
    epochs=EPOCHS,
    validation_data=test_generator,
    callbacks=callback_list,
    verbose=1
)

# ──────────────────────────────────────────────────────────────────────────────
# Step 5: Evaluate Model
# ──────────────────────────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("STEP 4: Evaluating Model...")
print("=" * 60)

loss, accuracy = model.evaluate(test_generator, verbose=1)
print(f"\nFinal Test Accuracy : {accuracy * 100:.2f}%")
print(f"Final Test Loss     : {loss:.4f}")
print(f"\nModel saved to: {MODEL_PATH}")

# ──────────────────────────────────────────────────────────────────────────────
# Step 6: Plot Training Graphs
# ──────────────────────────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("STEP 5: Saving Training Graphs...")
print("=" * 60)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

# Accuracy plot
ax1.plot(history.history['accuracy'],     label='Train Accuracy', color='blue')
ax1.plot(history.history['val_accuracy'], label='Val Accuracy',   color='orange')
ax1.set_title('Model Accuracy')
ax1.set_xlabel('Epoch')
ax1.set_ylabel('Accuracy')
ax1.legend()
ax1.grid(True)

# Loss plot
ax2.plot(history.history['loss'],     label='Train Loss', color='blue')
ax2.plot(history.history['val_loss'], label='Val Loss',   color='orange')
ax2.set_title('Model Loss')
ax2.set_xlabel('Epoch')
ax2.set_ylabel('Loss')
ax2.legend()
ax2.grid(True)

plt.tight_layout()
graph_path = os.path.join(BASE_DIR, "training_results.png")
plt.savefig(graph_path, dpi=150)
plt.show()
print(f"Training graph saved to: {graph_path}")

print("\n" + "=" * 60)
print("TRAINING COMPLETE!")
print(f"  Model  : {MODEL_PATH}")
print(f"  Classes: {list(class_indices.keys())}")
print(f"  Accuracy: {accuracy * 100:.2f}%")
print("=" * 60)