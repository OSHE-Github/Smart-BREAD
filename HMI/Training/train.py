import os, json, shutil, warnings, sys, time
import multiprocessing.dummy as mp

#Automatic dependency install
try:
    import ultralytics, torch, cv2
    import numpy as np
except ImportError:
    import subprocess
    print("Installing Ultralytics YOLO framework...")
    subprocess.check_call(["pip", "install", "ultralytics", "torch", "opencv-python", "numpy"])

import torch, cv2
from ultralytics import YOLO
import numpy as np

os.makedirs("models", exist_ok=True)

#Training variable definitions
numEpochs = 20
imgSize = 640
batchSize = 16
workerThreads = 8
argCount = len(sys.argv) - 1

#Time debugging stuff
timeDebug = 1
if timeDebug:
    startTime = time.perf_counter()

def collect_images(root_dir, valid_extensions):
    found_paths = []
    skipped_exts = set()
    for root, _, files in os.walk(root_dir, followlinks=True):
        for file in files:
            ext = os.path.splitext(file)[1].lower()
            if ext in valid_extensions:
                found_paths.append(os.path.join(root, file))
            elif ext and ext != ".json":
                skipped_exts.add(ext)
    return found_paths, skipped_exts

def main(trainData, subject, bgData=""):
    trainData = os.path.abspath(os.path.expanduser(trainData.strip('"').strip("'")))
    if not os.path.exists(trainData):
        print(f"Error: Directory '{trainData}' does not exist.")
        return

    if bgData:
        bgData = os.path.abspath(os.path.expanduser(bgData.strip('"').strip("'")))
        if not os.path.exists(bgData):
            print(f"Error: Background directory '{bgData}' does not exist.")
            return

    #Convert Anylabeling to YOLO format
    print("\nParsing AnyLabeling JSON files and preparing data layout...")

    #Yolo Directory creation (wipe previous dataset & stale Ultralytics .cache files)
    yoloData = os.path.join(os.path.dirname(trainData), "yolo_dataset")
    if os.path.exists(yoloData):
        shutil.rmtree(yoloData)

    yoloImgDir = os.path.join(yoloData, "images", "train")
    yoloLabelDir = os.path.join(yoloData, "labels", "train")
    os.makedirs(yoloImgDir, exist_ok=True)
    os.makedirs(yoloLabelDir, exist_ok=True)

    #Recursively find all supported image files across trainData (and optional bgData)
    valid_extensions = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tif", ".tiff"}
    trainDataPaths, skipped_exts = collect_images(trainData, valid_extensions)

    if bgData and bgData != trainData:
        bgPaths, bg_skipped = collect_images(bgData, valid_extensions)
        trainDataPaths.extend(bgPaths)
        skipped_exts.update(bg_skipped)

    trainDataPaths = sorted(set(trainDataPaths))

    print(f"Scanned '{trainData}'" + (f" and '{bgData}'" if bgData else ""))
    print(f"Found {len(trainDataPaths)} total image files.")
    if skipped_exts:
        print(f"Note: Ignored non-image extensions: {sorted(skipped_exts)}")

    #Pair each path with a unique index to prevent filename collisions across subfolders
    indexedPaths = list(enumerate(trainDataPaths))

    #Convert anylabeling JSONS to a format YOLO can use (including empty background images)
    def convertJsons(item):
        idx, path = item
        orig_name = os.path.basename(path)
        stem, ext = os.path.splitext(orig_name)
        unique_stem = f"{idx:06d}_{stem}"
        out_img_name = unique_stem + ext.lower()

        #Read source image for original dimensions and verify image is valid
        temp_img = cv2.imread(path)
        if temp_img is None:
            print(f"Warning: Could not read image '{path}', skipping.")
            return (0, 0, 1)
        imgHeight, imgWidth = temp_img.shape[:2]

        pathJson = os.path.splitext(path)[0] + ".json"
        lines = []

        #Parse labels if a corresponding JSON file exists; otherwise treat as empty background
        if os.path.exists(pathJson):
            with open(pathJson, "r", encoding="utf-8") as f:
                data = json.load(f)

            for shape in data.get("shapes", []):
                if shape.get("label") == subject and shape.get("shape_type") == "rectangle":
                    points = shape.get("points", [])
                    if len(points) == 2:
                        x1, y1 = points[0]
                        x2, y2 = points[1]

                        #Calculate box centers and relative dimensions
                        xmin, xmax = min(x1, x2), max(x1, x2)
                        ymin, ymax = min(y1, y2), max(y1, y2)

                        #Calculate box width, height, and centerpoint coordinates
                        bWidth = xmax - xmin
                        bHeight = ymax - ymin

                        #Normalize coordinates between 0 and 1
                        normCenterX = (xmin + (bWidth / 2.0)) / imgWidth
                        normCenterY = (ymin + (bHeight / 2.0)) / imgHeight
                        normbWidth = bWidth / imgWidth
                        normbHeight = bHeight / imgHeight

                        #Format so YOLO can understand it: x_center y_center width height
                        lines.append(f"0 {normCenterX:.6f} {normCenterY:.6f} {normbWidth:.6f} {normbHeight:.6f}")

        #Copy image into training workspace cleanly (both labeled and background images)
        shutil.copy(path, os.path.join(yoloImgDir, out_img_name))

        #Save label file (empty .txt file if no subjects are present)
        with open(os.path.join(yoloLabelDir, unique_stem + ".txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

        if len(lines) > 0:
            return (1, 0, 0)  # (labeled, background, skipped)
        else:
            return (0, 1, 0)

    #Multithread the json conversion for faster execution
    p = mp.Pool(workerThreads)
    results = p.map(convertJsons, indexedPaths)
    p.close()
    p.join()

    labeled_count = sum(r[0] for r in results)
    background_count = sum(r[1] for r in results)
    skipped_count = sum(r[2] for r in results)

    print(f"Dataset ready: {labeled_count} labeled images, {background_count} background images ({labeled_count + background_count} total), {skipped_count} skipped.")
    if background_count == 0:
        print("WARNING: 0 background images were found! Check that your unlabeled blanks are inside the scanned folder(s).")

    initTime = time.perf_counter()
    if timeDebug:
        print(f"Time to convert: {round((initTime - startTime), 2)}s")

    #Agonizing YAML File formatting
    yaml_path = os.path.join(yoloData, "dataset.yaml")
    yaml_content = f"""path: "{yoloData}"
train: images/train
val: images/train  # Fallback to train for single-dataset optimization sets

names:
  0: {subject}
"""

    #Write YAML to disk
    with open(yaml_path, "w", encoding="utf-8") as f:
        f.write(yaml_content.strip())

    #Initialize devices and train the model.
    print("\nInitializing Nano YOLOv8 (yolov8n.pt) edge-optimized graph...")
    model = YOLO("yolov8n.pt")

    #Check for NVIDIA hardware for acceleration of training process
    if torch.cuda.is_available():
        print(f"\nCUDA enabled device found: [{torch.cuda.get_device_name(0)}]")
        device = 0
        cacheFlag = Falsew
    else:
        print("\nNo CUDA enabled device found: Falling back on CPU compute...")
        device = "cpu"
        cacheFlag = False

    #Train the model on specified device with specified flags attached
    print(f"Launching training on device: {str(device).upper()}...")
    model.train(data=yaml_path, epochs=numEpochs, imgsz=imgSize, batch=batchSize, device=device, workers=workerThreads, cache=cacheFlag)

    print("\nTraining completed successfully! Clean weights saved.")

    #Export as .pt and .onnx for use on multiple systems.
    print("\nTraining completed successfully! Committing weight outputs...")

    models_dir = "models"
    os.makedirs(models_dir, exist_ok=True)  # Creates the directory automatically if missing

    #Define names for the output files
    pyTorchModelPath = os.path.join(models_dir, subject+".pt")
    onnxModelPath = os.path.join(models_dir, subject+".onnx")

    #Try to save the models to disk
    try:
        #Save the .pt model to the disk
        shutil.copy(model.trainer.best, pyTorchModelPath)
        print(f"PyTorch model saved to:\n    [{pyTorchModelPath}]")

        #Create and save model as onnx for high efficiency runtime
        print("Compiling ONNX model...")
        shutil.move(model.export(format="onnx"), onnxModelPath)
        print(f"ONNX Model saved to:\n    [{onnxModelPath}]")

    except Exception as e:
        print(f"Automated export warning encountered: {e}")
        print("Please check your 'runs/detect/train/weights/' directory for standard backups.")


if __name__ == "__main__":
    if argCount == 3:
        trainData = sys.argv[1]
        subject = sys.argv[2]
        bgData = sys.argv[3]
    elif argCount == 2:
        trainData = sys.argv[1]
        subject = sys.argv[2]
        bgData = ""
    else:
        trainData = input("Enter the path to the training data: ").strip()
        bgData = input("Enter the path to background/blank images (or press Enter if inside training folder): ").strip()
        subject = input("Enter the name of the object to find: ").strip()

    main(trainData, subject, bgData)
