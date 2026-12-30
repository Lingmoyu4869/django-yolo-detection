# Django + YOLO 目标检测平台
技术栈：Python, Django, YOLOv8

## 功能
1. 登录注册（可人脸识别登录）
2. 调用 YOLO 模型进行目标检测
3. 可视化绘制检测框，展示类别与置信度
4. 识别结果保存到数据库

## 注意事项
1. YOLO 权重文件较大，本仓库不存放预训练权重，请自行下载对应权重（平台里面是导入的跑好的4个模型的数据，可自行替换）
2. 依赖：Django、ultralytics、opencv-python（ultralytics和YOLO模型已经在代码文件里面，请查看）
3. 本项目为学习演示项目，推理速度受服务器/本地设备性能影响
4. 水果检测的训练测试集有问题，可更换为自己跑的模型数据
## 运行方式
1. 安装依赖
pip install django ultralytics opencv-python
