from ultralytics import YOLO

if __name__ == '__main__':
    # Load a model
    #从零开始训练
    #model = YOLO("./ccpd_model.yaml")  # build a new model from YAML
    #从预训练模型开始训练
    model = YOLO("yolo11s.pt")  # load a pretrained model (recommended for training)
    #混合训练
    #model = YOLO("yolo26n.yaml").load("yolo26n.pt")  # build from YAML and transfer weights

    # Train the model
    results = model.train(data="./ccpd_data.yaml", epochs=100, imgsz=640, batch=32, amp=False)
