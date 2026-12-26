"""Train the skin model with MobileNetV2 transfer learning: python train.py"""
import os, shutil
import numpy as np
import tensorflow as tf
from tensorflow.keras import layers

DATA = "skin-disease-datasaet"
SIZE, BATCH = (150, 150), 32   # must match app.py

def load(folder, **kw):
    return tf.keras.utils.image_dataset_from_directory(
        os.path.join(DATA, folder), image_size=SIZE, batch_size=BATCH, label_mode="int", **kw)

train = load("train_set", validation_split=0.2, subset="training", seed=42)
val = load("train_set", validation_split=0.2, subset="validation", seed=42)
test = load("test_set", shuffle=False)
print("Class order:", train.class_names)

# Give small classes more weight
root = os.path.join(DATA, "train_set")
counts = [len(os.listdir(os.path.join(root, c))) for c in train.class_names]
weights = {i: sum(counts) / (len(counts) * n) for i, n in enumerate(counts)}

augment = tf.keras.Sequential([layers.RandomFlip("horizontal"), layers.RandomRotation(0.1),
                               layers.RandomZoom(0.15), layers.RandomContrast(0.1)])
# app.py feeds pixels in 0..1, so train the same way
train = train.map(lambda x, y: (augment(x, training=True) / 255.0, y))
val = val.map(lambda x, y: (x / 255.0, y))
test = test.map(lambda x, y: (x / 255.0, y))

base = tf.keras.applications.MobileNetV2(input_shape=SIZE + (3,), include_top=False, weights="imagenet")
base.trainable = False
inputs = tf.keras.Input(shape=SIZE + (3,))
x = layers.Rescaling(2.0, offset=-1.0)(inputs)   # MobileNetV2 expects -1..1
x = base(x, training=False)
x = layers.GlobalAveragePooling2D()(x)
x = layers.Dropout(0.3)(x)
model = tf.keras.Model(inputs, layers.Dense(len(counts), activation="softmax")(x))

def fit(lr, epochs):
    model.compile(tf.keras.optimizers.Adam(lr), "sparse_categorical_crossentropy", ["accuracy"])
    stop = tf.keras.callbacks.EarlyStopping(patience=5, restore_best_weights=True)
    model.fit(train, validation_data=val, epochs=epochs, class_weight=weights, callbacks=[stop])

fit(1e-3, 20)                      # step 1: train the new top layer
base.trainable = True              # step 2: fine-tune the last 30 layers
for layer in base.layers[:-30]:
    layer.trainable = False
fit(1e-5, 15)

y_true = np.concatenate([y for _, y in test])
y_pred = model.predict(test).argmax(axis=1)
print(f"\nTest accuracy: {(y_true == y_pred).mean():.2%}")
for i, name in enumerate(sorted(os.listdir(root))):
    print(f"  {name}: {(y_pred[y_true == i] == i).mean():.2%}")

if os.path.exists("skin_disease_model.h5") and not os.path.exists("skin_disease_model_old.h5"):
    shutil.copy("skin_disease_model.h5", "skin_disease_model_old.h5")
model.save("skin_disease_model.h5")
print("Saved skin_disease_model.h5")
