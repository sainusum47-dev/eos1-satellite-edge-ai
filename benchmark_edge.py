import os
import time
import numpy as np
import tensorflow as tf
import onnxruntime as ort

H5_PATH = "models/eurosat_model.h5"
ONNX_PATH = "models/eurosat_model.onnx"

# Generate dummy image tensor (1, 64, 64, 3)
dummy_input = np.random.randn(1, 64, 64, 3).astype(np.float32)

print("============ 🛰️ EDGE AI BENCHMARK REPORT ============")

# 1. Benchmark Keras (.h5)
keras_model = tf.keras.models.load_model(H5_PATH)
h5_size_mb = os.path.getsize(H5_PATH) / (1024 * 1024)

# Warmup
keras_model(dummy_input)

start = time.time()
for _ in range(100):
    keras_model(dummy_input, training=False)
h5_latency = ((time.time() - start) / 100) * 1000

# 2. Benchmark ONNX (.onnx)
onnx_session = ort.InferenceSession(ONNX_PATH)
input_name = onnx_session.get_inputs()[0].name
onnx_size_mb = os.path.getsize(ONNX_PATH) / (1024 * 1024)

# Warmup
onnx_session.run(None, {input_name: dummy_input})

start = time.time()
for _ in range(100):
    onnx_session.run(None, {input_name: dummy_input})
onnx_latency = ((time.time() - start) / 100) * 1000

# Results Printout
print(f"📊 Keras H5 Model   : {h5_size_mb:.2f} MB | Avg Latency: {h5_latency:.2f} ms")
print(f"⚡ ONNX Runtime Engine: {onnx_size_mb:.2f} MB | Avg Latency: {onnx_latency:.2f} ms")
print(f"🚀 Speedup Factor   : {h5_latency / onnx_latency:.2f}x faster on Edge")
print("====================================================")