import tensorflow as tf
import tf2onnx

keras_model_path = "models/eurosat_model.h5"
onnx_keras_path = "models/eurosat_model.onnx"

print("🔍 Loading Keras Model...")
model = tf.keras.models.load_model(keras_model_path)

print("⚡ Wrapping model function...")
@tf.function
def model_func(x):
    return model(x)

input_signature = [tf.TensorSpec(shape=(1, 64, 64, 3), dtype=tf.float32, name="input_1")]

print("🔄 Converting to ONNX...")
model_proto, _ = tf2onnx.convert.from_function(
    model_func,
    input_signature=input_signature,
    output_path=onnx_keras_path
)

print(f"✅ ONNX Model successfully created at: {onnx_keras_path}")