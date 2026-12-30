import json
from django.shortcuts import render
from django.http import JsonResponse
from myapp.util.ImageUtil import *
import face_recognition
import cv2 as cv
from myapp.util.RandomUtil import *
import pymysql
import os
import uuid
from django.conf import settings
from ultralytics import YOLO
import base64
import numpy as np
from PIL import Image
import io
import hashlib
import time
from django.core.files.uploadedfile import InMemoryUploadedFile
from django.http import StreamingHttpResponse
# Create your views here.

#加载训练好的模型
pt_path1=os.path.join(settings.BASE_DIR,"..","myapp","static","data","bottle.pt")
pt_path2=os.path.join(settings.BASE_DIR,"..","myapp","static","data","flower.pt")
pt_path3=os.path.join(settings.BASE_DIR,"..","myapp","static","data","fruit.pt")
pt_path4=os.path.join(settings.BASE_DIR,"..","myapp","static","data","fracture.pt")
model_bottle = YOLO(pt_path1)
model_flower = YOLO(pt_path2)
model_fruit = YOLO(pt_path3)
model_fracture = YOLO(pt_path4)



# 访问localhost/8000/index/地址 返回index.html页面 my_index()
def home(request):
    return render(request,"home.html")

def login(request):
    return render(request,"login.html")

def register(request):
    return render(request,"register.html")

def model1(request):
    return render(request,"model1.html")

def model2(request):
    return render(request,"model2.html")

def model3(request):
    return render(request,"model3.html")

def model4(request):
    return render(request,"model4.html")

#注册
def register_user(request):
    """
    用户注册接口
    接收参数：
    - name: 姓名
    - username: 用户名
    - age: 年龄（可选）
    - phone: 电话
    - password: 密码
    - image: 人脸图片（base64格式）
    """
    if request.method != 'POST':
        return JsonResponse({'code': 400, 'message': '请求方法错误'}, status=400)

    conn = None
    try:
        data = json.loads(request.body.decode('utf-8'))
        name = data.get('name', '').strip()
        username = data.get('username', '').strip()
        age = data.get('age', None)
        phone = data.get('phone', '').strip()
        password = data.get('password', '').strip()
        image_data = data.get('image', None)

        if not all([name, username, phone, password]):
            return JsonResponse({'code': 400, 'message': '请填写所有必填字段'}, status=400)

        conn = pymysql.connect(
            host="localhost",
            port=3306,
            user="root",
            password="123456",
            database="clgc_jc",
            charset="utf8mb4"
        )
        cursor = conn.cursor()

        cursor.execute("select id from user_info where user_name = %s", (username,))
        if cursor.fetchone():
            cursor.close()
            conn.close()
            return JsonResponse({'code': 400, 'message': '用户名已存在'}, status=400)

        cursor.execute("select id from user_info where phone = %s", (phone,))
        if cursor.fetchone():
            cursor.close()
            conn.close()
            return JsonResponse({'code': 400, 'message': '该手机号已被注册'}, status=400)

        face_encoding_str = None

        if image_data:
            try:
                if ',' in image_data:
                    image_data = image_data.split(',')[1]
                image_bytes = base64.b64decode(image_data)

                img = Image.open(io.BytesIO(image_bytes))
                img_array = np.array(img)

                if len(img_array.shape) == 3 and img_array.shape[2] == 4:
                    img_array = cv.cvtColor(img_array, cv.COLOR_RGBA2BGR)
                elif len(img_array.shape) == 3 and img_array.shape[2] == 3:
                    img_array = cv.cvtColor(img_array, cv.COLOR_RGB2BGR)

                face_locations = face_recognition.face_locations(img_array)
                if not face_locations:
                    cursor.close()
                    conn.close()
                    return JsonResponse({'code': 400, 'message': '未检测到人脸，请重新拍摄'}, status=400)

                if len(face_locations) > 1:
                    cursor.close()
                    conn.close()
                    return JsonResponse({'code': 400, 'message': '检测到多张人脸，请确保只有一人在画面中'}, status=400)

                face_encodings = face_recognition.face_encodings(img_array, face_locations)
                if face_encodings:
                    face_encoding = face_encodings[0]
                    face_encoding_str = json.dumps(face_encoding.tolist())

            except Exception as e:
                cursor.close()
                conn.close()
                return JsonResponse({'code': 500, 'message': f'人脸处理失败: {str(e)}'}, status=500)
        else:
            cursor.close()
            conn.close()
            return JsonResponse({'code': 400, 'message': '请上传人脸照片'}, status=400)

        hashed_password = hashlib.md5(password.encode('utf-8')).hexdigest()

        sql = "insert into user_info(real_name, user_name, age, phone, password, face_encoding) values(%s, %s, %s, %s, %s, %s)"
        cursor.execute(sql, (name, username, int(age) if age else None, phone, hashed_password, face_encoding_str))
        conn.commit()
        user_id = cursor.lastrowid

        cursor.close()
        conn.close()

        return JsonResponse({
            'code': 200,
            'message': '注册成功',
            'data': {
                'user_id': user_id,
                'username': username
            }
        })

    except json.JSONDecodeError:
        if conn:
            conn.close()
        return JsonResponse({'code': 400, 'message': '数据格式错误'}, status=400)
    except Exception as e:
        if conn:
            try:
                conn.rollback()
            except:
                pass
            try:
                conn.close()
            except:
                pass
        return JsonResponse({'code': 500, 'message': f'注册失败: {str(e)}'}, status=500)

#检查用户名是否存在
def check_username_exists(request):
    if request.method == 'GET':
        username = request.GET.get('username', '')
        conn = None
        try:
            conn = pymysql.connect(
                host="localhost",
                port=3306,
                user="root",
                password="123456",
                database="clgc_jc",
                charset="utf8mb4"
            )
            cursor = conn.cursor()
            cursor.execute("select id from user_info where user_name = %s", (username,))
            exists = cursor.fetchone() is not None
            cursor.close()
            return JsonResponse({'exists': exists})
        except Exception as e:
            return JsonResponse({'code': 500, 'message': str(e)}, status=500)
        finally:
            if conn:
                conn.close()
    return JsonResponse({'code': 400, 'message': '请求方法错误'}, status=400)

#检查手机号是否存在
def check_phone_exists(request):
    if request.method == 'GET':
        phone = request.GET.get('phone', '')
        conn = None
        try:
            conn = pymysql.connect(
                host="localhost",
                port=3306,
                user="root",
                password="123456",
                database="clgc_jc",
                charset="utf8mb4"
            )
            cursor = conn.cursor()
            cursor.execute("select id from user_info where phone = %s", (phone,))
            exists = cursor.fetchone() is not None
            cursor.close()
            return JsonResponse({'exists': exists})
        except Exception as e:
            return JsonResponse({'code': 500, 'message': str(e)}, status=500)
        finally:
            if conn:
                conn.close()
    return JsonResponse({'code': 400, 'message': '请求方法错误'}, status=400)

#登录
def login_user(request):
    """
    用户登录接口
    支持两种登录方式:
    1. 账号密码登录: username, password
    2. 人脸识别登录: image (base64格式)
    """
    if request.method != 'POST':
        return JsonResponse({'code': 400, 'message': '请求方法错误'}, status=400)

    conn = None
    try:
        data = json.loads(request.body.decode('utf-8'))

        if 'image' in data and data['image']:
            return login_by_face(data, conn)
        elif 'username' in data and 'password' in data:
            return login_by_password(data, conn)
        else:
            return JsonResponse({'code': 400, 'message': '缺少必要参数'}, status=400)

    except json.JSONDecodeError:
        return JsonResponse({'code': 400, 'message': '数据格式错误'}, status=400)
    except Exception as e:
        if conn:
            try:
                conn.close()
            except:
                pass
        return JsonResponse({'code': 500, 'message': f'登录失败: {str(e)}'}, status=500)


def login_by_password(data, conn):
    """账号密码登录"""
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()

    if not username or not password:
        return JsonResponse({'code': 400, 'message': '请输入用户名和密码'}, status=400)

    try:
        conn = pymysql.connect(
            host="localhost",
            port=3306,
            user="root",
            password="123456",
            database="clgc_jc",
            charset="utf8mb4"
        )
        cursor = conn.cursor()

        hashed_password = hashlib.md5(password.encode('utf-8')).hexdigest()

        sql = "SELECT id, real_name, user_name, age, phone, face_encoding FROM user_info WHERE user_name = %s AND password = %s"
        cursor.execute(sql, (username, hashed_password))
        user = cursor.fetchone()

        if user:
            return JsonResponse({
                'code': 200,
                'message': '登录成功',
                'data': {
                    'id': user[0],
                    'real_name': user[1],
                    'username': user[2],
                    'age': user[3],
                    'phone': user[4],
                    'face_encoding': user[5]
                }
            })
        else:
            return JsonResponse({'code': 400, 'message': '用户名或密码错误'}, status=400)

    except Exception as e:
        if conn:
            try:
                conn.close()
            except:
                pass
        return JsonResponse({'code': 500, 'message': f'登录失败: {str(e)}'}, status=500)
    finally:
        if conn:
            try:
                cursor.close()
                conn.close()
            except:
                pass


def login_by_face(data, conn):
    """人脸识别登录"""
    image_data = data.get('image', '')

    if not image_data:
        return JsonResponse({'code': 400, 'message': '请上传人脸照片'}, status=400)

    try:
        if ',' in image_data:
            image_data = image_data.split(',')[1]
        image_bytes = base64.b64decode(image_data)

        img = Image.open(io.BytesIO(image_bytes))
        img_array = np.array(img)

        if len(img_array.shape) == 3 and img_array.shape[2] == 4:
            img_array = cv.cvtColor(img_array, cv.COLOR_RGBA2BGR)
        elif len(img_array.shape) == 3 and img_array.shape[2] == 3:
            img_array = cv.cvtColor(img_array, cv.COLOR_RGB2BGR)

        face_locations = face_recognition.face_locations(img_array)
        if not face_locations:
            return JsonResponse({'code': 400, 'message': '未检测到人脸，请重新拍摄'}, status=400)

        if len(face_locations) > 1:
            return JsonResponse({'code': 400, 'message': '检测到多张人脸，请确保只有一人在画面中'}, status=400)

        face_encodings = face_recognition.face_encodings(img_array, face_locations)
        if not face_encodings:
            return JsonResponse({'code': 400, 'message': '人脸特征提取失败'}, status=400)

        input_face_encoding = face_encodings[0]

        conn = pymysql.connect(
            host="localhost",
            port=3306,
            user="root",
            password="123456",
            database="clgc_jc",
            charset="utf8mb4"
        )
        cursor = conn.cursor()

        sql = "SELECT id, real_name, user_name, age, phone, face_encoding FROM user_info WHERE face_encoding IS NOT NULL AND face_encoding != ''"
        cursor.execute(sql)
        users = cursor.fetchall()

        best_match_id = None
        best_match_score = 0.5

        for user in users:
            try:
                stored_encoding = json.loads(user[5])
                stored_encoding = np.array(stored_encoding)

                match = face_recognition.compare_faces([stored_encoding], input_face_encoding, tolerance=0.5)
                if match[0]:
                    best_match_id = user[0]
                    break

                distance = face_recognition.face_distance([stored_encoding], input_face_encoding)[0]
                score = 1.0 - distance
                if score > best_match_score:
                    best_match_score = score
                    best_match_id = user[0]
            except Exception as e:
                print(f"对比用户 {user[2]} 失败: {e}")
                continue

        if best_match_id:
            sql = "SELECT id, real_name, user_name, age, phone, face_encoding FROM user_info WHERE id = %s"
            cursor.execute(sql, (best_match_id,))
            user = cursor.fetchone()

            if user:
                return JsonResponse({
                    'code': 200,
                    'message': '人脸识别登录成功',
                    'data': {
                        'id': user[0],
                        'real_name': user[1],
                        'username': user[2],
                        'age': user[3],
                        'phone': user[4],
                        'face_encoding': user[5]
                    }
                })
            else:
                return JsonResponse({'code': 400, 'message': '识别失败'}, status=400)
        else:
            return JsonResponse({'code': 400, 'message': '未找到匹配的用户'}, status=400)

    except Exception as e:
        if conn:
            try:
                conn.close()
            except:
                pass
        return JsonResponse({'code': 500, 'message': f'人脸识别登录失败: {str(e)}'}, status=500)
    finally:
        if conn:
            try:
                cursor.close()
                conn.close()
            except:
                pass


def bottle_detect(request):
    """塑料水瓶检测接口（图片/摄像头拍照）"""
    if request.method != 'POST':
        return JsonResponse({
            "status": 400,
            "msg": "请求方法错误!"
        })

    if model_bottle is None:
        return JsonResponse({
            "status": 500,
            "msg": "模型未加载，请检查模型文件是否存在!"
        })

    try:
        data = json.loads(request.body.decode('utf-8'))
        image_data = data.get('image', '')

        if not image_data:
            return JsonResponse({
                "status": 400,
                "msg": "请上传图片!"
            })

        if ',' in image_data:
            image_data = image_data.split(',')[1]
        image_bytes = base64.b64decode(image_data)

        img = Image.open(io.BytesIO(image_bytes))
        img_array = np.array(img)

        if len(img_array.shape) == 3 and img_array.shape[2] == 4:
            img_array = cv.cvtColor(img_array, cv.COLOR_RGBA2BGR)
        elif len(img_array.shape) == 3 and img_array.shape[2] == 3:
            img_array = cv.cvtColor(img_array, cv.COLOR_RGB2BGR)

        image_name = f"{uuid.uuid4()}.jpg"
        result_name = f"result_{image_name}"
        image_path = os.path.join(r"D:\teamwork\myapp", "static", "images", image_name)
        result_path = os.path.join(r"D:\teamwork\myapp", "static", "images", result_name)

        os.makedirs(os.path.dirname(image_path), exist_ok=True)

        cv.imwrite(image_path, img_array)

        print(f"开始检测图片: {image_path}")
        results = model_bottle([image_path])
        print(f"检测完成，结果数量: {len(results[0].boxes)}")

        if len(results[0].boxes) == 0:
            if os.path.exists(image_path):
                os.remove(image_path)
            return JsonResponse({
                "status": 500,
                "msg": "没有检测到塑料水瓶!",
                "processed_img_url": f"/static/images/{image_name}"
            })

        result_array = results[0].plot()
        cv.imwrite(result_path, result_array)

        if os.path.exists(image_path):
            os.remove(image_path)

        detected_count = len(results[0].boxes)
        class_names = results[0].names

        detections = []
        for box in results[0].boxes:
            cls_id = int(box.cls[0])
            conf = float(box.conf[0])
            class_name = class_names[cls_id]
            detections.append({
                "class": class_name,
                "confidence": round(conf * 100, 2)
            })

        return JsonResponse({
            "status": 200,
            "msg": f"检测成功！共发现 {detected_count} 个塑料水瓶",
            "processed_img_url": f"/static/images/{result_name}",
            "detections": detections,
            "count": detected_count
        })

    except json.JSONDecodeError:
        return JsonResponse({
            "status": 400,
            "msg": "数据格式错误!"
        })
    except Exception as e:
        print(f"检测异常: {e}")
        return JsonResponse({
            "status": 500,
            "msg": f"检测失败: {str(e)}"
        })


def bottle_video_detect(request):
    """塑料水瓶视频检测接口"""
    if request.method != 'POST':
        return JsonResponse({
            "status": 400,
            "msg": "请求方法错误!"
        })

    if model_bottle is None:
        return JsonResponse({
            "status": 500,
            "msg": "模型未加载，请检查模型文件是否存在!"
        })

    try:
        print("开始接收视频检测请求...")
        data = json.loads(request.body.decode('utf-8'))
        video_data = data.get('video', '')

        if not video_data:
            return JsonResponse({
                "status": 400,
                "msg": "请上传视频!"
            })

        print(f"视频数据大小: {len(video_data) / 1024 / 1024:.2f} MB")

        if ',' in video_data:
            video_data = video_data.split(',')[1]
        video_bytes = base64.b64decode(video_data)

        video_name = f"{uuid.uuid4()}.mp4"
        result_name = f"result_{video_name}"
        video_path = os.path.join(r"D:\teamwork\myapp", "static", "videos", video_name)
        result_path = os.path.join(r"D:\teamwork\myapp", "static", "videos", result_name)

        os.makedirs(os.path.dirname(video_path), exist_ok=True)

        with open(video_path, 'wb') as f:
            f.write(video_bytes)

        print(f"视频已保存: {video_path}")

        cap = cv.VideoCapture(video_path)
        if not cap.isOpened():
            return JsonResponse({
                "status": 500,
                "msg": "无法读取视频文件!"
            })

        fps = int(cap.get(cv.CAP_PROP_FPS))
        width = int(cap.get(cv.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv.CAP_PROP_FRAME_COUNT))

        print(f"视频信息: {width}x{height}, {fps}fps, {total_frames}帧")

        # 使用浏览器兼容的编码格式（H.264）
        fourcc = cv.VideoWriter_fourcc(*'avc1')
        out = cv.VideoWriter(result_path, fourcc, fps, (width, height))

        if not out.isOpened():
            print("avc1 编码失败，尝试使用 mp4v 编码")
            fourcc = cv.VideoWriter_fourcc(*'mp4v')
            out = cv.VideoWriter(result_path, fourcc, fps, (width, height))

        frame_count = 0
        detected_count = 0

        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            results = model_bottle([frame], verbose=False)

            if len(results[0].boxes) > 0:
                detected_count += len(results[0].boxes)

            annotated_frame = results[0].plot()
            out.write(annotated_frame)
            frame_count += 1

            if frame_count % 30 == 0:
                print(f"已处理 {frame_count}/{total_frames} 帧，发现 {detected_count} 个水瓶")

        cap.release()
        out.release()

        if os.path.exists(video_path):
            os.remove(video_path)

        print(f"视频检测完成，共处理 {frame_count} 帧，发现 {detected_count} 个水瓶")

        return JsonResponse({
            "status": 200,
            "msg": f"视频检测成功！共处理 {frame_count} 帧，发现 {detected_count} 个塑料水瓶",
            "processed_video_url": f"/static/videos/{result_name}",
            "frames_processed": frame_count,
            "total_detections": detected_count
        })

    except json.JSONDecodeError:
        print("视频检测错误: JSON 格式错误")
        return JsonResponse({
            "status": 400,
            "msg": "数据格式错误!"
        })
    except Exception as e:
        print(f"视频检测异常: {e}")
        import traceback
        traceback.print_exc()
        return JsonResponse({
            "status": 500,
            "msg": f"视频检测失败: {str(e)}"
        })


def flower_detect(request):
    """花朵检测接口（图片/摄像头拍照）"""
    if request.method != 'POST':
        return JsonResponse({
            "status": 400,
            "msg": "请求方法错误!"
        })

    if model_flower is None:
        return JsonResponse({
            "status": 500,
            "msg": "模型未加载，请检查模型文件是否存在!"
        })

    try:
        data = json.loads(request.body.decode('utf-8'))
        image_data = data.get('image', '')

        if not image_data:
            return JsonResponse({
                "status": 400,
                "msg": "请上传图片!"
            })

        if ',' in image_data:
            image_data = image_data.split(',')[1]
        image_bytes = base64.b64decode(image_data)

        img = Image.open(io.BytesIO(image_bytes))
        img_array = np.array(img)

        if len(img_array.shape) == 3 and img_array.shape[2] == 4:
            img_array = cv.cvtColor(img_array, cv.COLOR_RGBA2BGR)
        elif len(img_array.shape) == 3 and img_array.shape[2] == 3:
            img_array = cv.cvtColor(img_array, cv.COLOR_RGB2BGR)

        image_name = f"{uuid.uuid4()}.jpg"
        result_name = f"result_{image_name}"
        image_path = os.path.join(r"D:\teamwork\myapp", "static", "images", image_name)
        result_path = os.path.join(r"D:\teamwork\myapp", "static", "images", result_name)

        os.makedirs(os.path.dirname(image_path), exist_ok=True)

        cv.imwrite(image_path, img_array)

        print(f"开始检测图片: {image_path}")
        results = model_flower([image_path])
        print(f"检测完成，结果数量: {len(results[0].boxes)}")

        if len(results[0].boxes) == 0:
            if os.path.exists(image_path):
                os.remove(image_path)
            return JsonResponse({
                "status": 500,
                "msg": "没有检测到花朵!",
                "processed_img_url": f"/static/images/{image_name}"
            })

        result_array = results[0].plot()
        cv.imwrite(result_path, result_array)

        if os.path.exists(image_path):
            os.remove(image_path)

        detected_count = len(results[0].boxes)
        class_names = results[0].names

        detections = []
        for box in results[0].boxes:
            cls_id = int(box.cls[0])
            conf = float(box.conf[0])
            class_name = class_names[cls_id]
            detections.append({
                "class": class_name,
                "confidence": round(conf * 100, 2)
            })

        return JsonResponse({
            "status": 200,
            "msg": f"检测成功！共发现 {detected_count} 朵花",
            "processed_img_url": f"/static/images/{result_name}",
            "detections": detections,
            "count": detected_count
        })

    except json.JSONDecodeError:
        return JsonResponse({
            "status": 400,
            "msg": "数据格式错误!"
        })
    except Exception as e:
        print(f"检测异常: {e}")
        return JsonResponse({
            "status": 500,
            "msg": f"检测失败: {str(e)}"
        })


def flower_video_detect(request):
    """花朵视频检测接口"""
    if request.method != 'POST':
        return JsonResponse({
            "status": 400,
            "msg": "请求方法错误!"
        })

    if model_flower is None:
        return JsonResponse({
            "status": 500,
            "msg": "模型未加载，请检查模型文件是否存在!"
        })

    try:
        print("开始接收视频检测请求...")
        data = json.loads(request.body.decode('utf-8'))
        video_data = data.get('video', '')

        if not video_data:
            return JsonResponse({
                "status": 400,
                "msg": "请上传视频!"
            })

        print(f"视频数据大小: {len(video_data) / 1024 / 1024:.2f} MB")

        if ',' in video_data:
            video_data = video_data.split(',')[1]
        video_bytes = base64.b64decode(video_data)

        video_name = f"{uuid.uuid4()}.mp4"
        result_name = f"result_{video_name}"
        video_path = os.path.join(r"D:\teamwork\myapp", "static", "videos", video_name)
        result_path = os.path.join(r"D:\teamwork\myapp", "static", "videos", result_name)

        os.makedirs(os.path.dirname(video_path), exist_ok=True)

        with open(video_path, 'wb') as f:
            f.write(video_bytes)

        print(f"视频已保存: {video_path}")

        cap = cv.VideoCapture(video_path)
        if not cap.isOpened():
            return JsonResponse({
                "status": 500,
                "msg": "无法读取视频文件!"
            })

        fps = int(cap.get(cv.CAP_PROP_FPS))
        width = int(cap.get(cv.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv.CAP_PROP_FRAME_COUNT))

        print(f"视频信息: {width}x{height}, {fps}fps, {total_frames}帧")

        # 使用浏览器兼容的编码格式（H.264）
        fourcc = cv.VideoWriter_fourcc(*'avc1')
        out = cv.VideoWriter(result_path, fourcc, fps, (width, height))

        if not out.isOpened():
            print("avc1 编码失败，尝试使用 mp4v 编码")
            fourcc = cv.VideoWriter_fourcc(*'mp4v')
            out = cv.VideoWriter(result_path, fourcc, fps, (width, height))

        frame_count = 0
        detected_count = 0

        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            results = model_flower([frame], verbose=False)

            if len(results[0].boxes) > 0:
                detected_count += len(results[0].boxes)

            annotated_frame = results[0].plot()
            out.write(annotated_frame)
            frame_count += 1

            if frame_count % 30 == 0:
                print(f"已处理 {frame_count}/{total_frames} 帧，发现 {detected_count} 朵花")

        cap.release()
        out.release()

        if os.path.exists(video_path):
            os.remove(video_path)

        print(f"视频检测完成，共处理 {frame_count} 帧，发现 {detected_count} 朵花")

        return JsonResponse({
            "status": 200,
            "msg": f"视频检测成功！共处理 {frame_count} 帧，发现 {detected_count} 朵花",
            "processed_video_url": f"/static/videos/{result_name}",
            "frames_processed": frame_count,
            "total_detections": detected_count
        })

    except json.JSONDecodeError:
        print("视频检测错误: JSON 格式错误")
        return JsonResponse({
            "status": 400,
            "msg": "数据格式错误!"
        })
    except Exception as e:
        print(f"视频检测异常: {e}")
        import traceback
        traceback.print_exc()
        return JsonResponse({
            "status": 500,
            "msg": f"视频检测失败: {str(e)}"
        })
