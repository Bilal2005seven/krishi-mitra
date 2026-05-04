import os
import pickle
import numpy as np

model_path = os.path.join(
    os.path.dirname(__file__),
    "crop_recommendation.sav"
)

loaded_model = pickle.load(
    open(model_path,"rb")
)


def predict_crop(features):

    try:
        input_array = np.array(features).reshape(1,-1)

        prediction = loaded_model.predict(input_array)

        # Convert numpy string to native Python string for JSON serialization
        return str(prediction[0])

    except Exception as e:
        return {
            "error": str(e)
        }