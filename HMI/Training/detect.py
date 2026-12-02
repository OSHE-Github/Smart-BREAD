import os, cv2, array, sys, ast, time
import numpy as np
import onnxruntime as ort
import multiprocessing.dummy as mp

#Runtime argument handling
argCount = len(sys.argv) - 1
models = array.array[argCount]

#Runtime vars
thresh = 60.0
totalTime = 0

img = cv2.imread("source2.jpg")

def init(image, modelPaths):
    global blob, sessions
    if len(modelPaths) == 0:
        print("ERROR: No models given!")
        print("Usage: detect.py <Path-to-model> <Path-to-model> <...>")
        return 0

    #ONNX Session options
    opts = ort.SessionOptions()
    opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL


    #Set up ONNX Runtime sessions
    sessions = [
        ort.InferenceSession(path, sess_options=opts, providers=providers)
        for path in modelPaths
    ]
    for sesh in sessions:
        print("Session provider: ")
        print(sesh.get_providers())

    startTime = time.perf_counter()
    findobj(img)
    endTime = time.perf_counter()

    return 1

def findobj(img):
    global totalTime, thresh, sessions

    outimg = img.copy()

    #Pre-process image into compatible format
    blob = cv2.resize(img, (640, 640))
    blob = cv2.cvtColor(blob, cv2.COLOR_BGR2RGB)
    blob = np.ascontiguousarray(blob, dtype=np.float32) / 255.0
    blob = np.transpose(blob, (2, 0, 1))  # Convert to (3, 640, 640)
    blob = np.expand_dims(blob, axis=0)   # Add batch dimension -> (1, 3, 640, 640)

    #Iterate over all sessions of onnx runtime
    for session in sessions:
        detections = []
        orig_h, orig_w = img.shape[:2]

        inferStart = time.perf_counter()
        objects = session.run(None, {session.get_inputs()[0].name: blob})
        inferEnd = time.perf_counter()
        totalTime += inferEnd-inferStart

        for i, obj in enumerate(objects):
            predictions = np.squeeze(obj, axis=0)
            predictions = np.transpose(predictions)

            boxes = predictions[:, :4]
            scores = predictions[:, 4:]
            confidences = np.max(scores, axis=1)
            print(np.max(confidences))

            # 3. Coordinate Filter & Non-Max Suppression
            mask = confidences > thresh/100.0
            filtered_boxes = boxes[mask]
            confidences = confidences[mask]

            boxes_xyxy = []
            for box in filtered_boxes:
                cx, cy, w, h = box

                #Scale box to correct dimensions
                x1 = cx - (w / 2.0)
                y1 = cy - (h / 2.0)
                x2 = cx + (w / 2.0)
                y2 = cy + (h / 2.0)
                boxes_xyxy.append([x1, y1, x2, y2])

            indices = cv2.dnn.NMSBoxes(boxes_xyxy, confidences.tolist(), thresh/100.0, 0.45)

            #Render boxes onto input frame
            if len(indices) > 0:

                #Dynamically scaling line widths and font size
                lineWidth = max(12, int(orig_h / 100))
                fontWidth = max(4, int(lineWidth / 3))
                fontSize = max(1.2, orig_h / 800)

                for idx in indices.flatten():

                    #Extract item name from detection
                    name = ast.literal_eval(session.get_modelmeta().custom_metadata_map["names"])[i]

                    #Extract x and y coordinates from detection
                    x1, y1, x2, y2 = boxes_xyxy[idx]
                    score = confidences[idx]

                    #Adjust box coordinates
                    rx1 = int((x1 / 640.0) * orig_w)
                    ry1 = int((y1 / 640.0) * orig_h)
                    rx2 = int((x2 / 640.0) * orig_w)
                    ry2 = int((y2 / 640.0) * orig_h)

                    #Calculate opposite coordinate locations
                    rx1, ry1 = max(0, rx1), max(0, ry1)
                    rx2, ry2 = min(orig_w, rx2), min(orig_h, ry2)

                    label = name + f": {score*100:.1f}%"
                    textOffset = max(40, int(lineWidth * 2.0))

                    detections.append({
                        "box": [rx1, ry1, rx2, ry2],
                        "centroid": []
                        "confidence": float(score),
                        "name": name
                    })

                    #Draw rectangle and text on screen
                    cv2.rectangle(outimg, (rx1, ry1), (rx2, ry2), (0, 255, 0), lineWidth)

                    cv2.putText(outimg, label, (rx1, max(textOffset, ry1 - int(lineWidth * 0.7))), cv2.FONT_HERSHEY_SIMPLEX, fontSize, (0, 255, 0), fontWidth)
                    output = "detections.png"
                    cv2.imwrite(output, outimg)

    return detections, outimg

init(img, sys.argv[1:])
