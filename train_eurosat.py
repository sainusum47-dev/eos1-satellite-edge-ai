import tensorflow as tf
from tensorflow.keras import layers, models
import os

# Ensure the output directory exists
os.makedirs("models", exist_ok=True)

# Build a simple EuroSAT satellite image classifier
model = models.Sequential([
    layers.Input(shape=(64, 64, 3)),
    layers.Conv2D(32, (3, 3), activation='relu'),
    layers.MaxPooling2D((2, 2)),
    layers.Conv2D(64, (3, 3), activation='relu'),
    layers.MaxPooling2D((2, 2)),
    layers.Flatten(),
    layers.Dense(64, activation='relu'),
    layers.Dense(10, activation='softmax')
])

model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])

# Save the initialized model to disk
model.save("models/eurosat_model.h5")
print("✅ Successfully generated models/eurosat_model.h5!")