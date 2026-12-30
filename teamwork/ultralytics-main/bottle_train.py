from ultralytics import YOLO

if __name__ == '__main__':
    model = YOLO("yolo11s.pt")  # load a pretrained model (recommended for training)
    # Train the model
    results = model.train(data="./bottle_data.yaml", epochs=100, imgsz=640, batch=8, amp=False)
