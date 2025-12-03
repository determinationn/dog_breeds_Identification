from flask import Flask, request, jsonify
import numpy as np
import cv2
import torch
import base64
from models.experimental import attempt_load
from utils.general import check_img_size, non_max_suppression, scale_coords
from utils.torch_utils import select_device

app = Flask(__name__)

# 修正後的模型載入
device = select_device('')
# 使用絕對路徑並修正斜線，避免路徑解析錯誤
weights = 'C:/Users/User/Desktop/pet/Pet/breads/yolov5-5.0/weights/best.pt'
model, imgsz, half = None, 640, False # 初始化

def load_model_globally():
    """在應用程式啟動時載入模型"""
    global model, imgsz, half
    try:
        model = attempt_load(weights, map_location=device)
        stride = int(model.stride.max())
        imgsz = check_img_size(640, s=stride)
        half = device.type != 'cpu'
        if half:
            model.half()
        print(f"Model loaded successfully from {weights}")
        print(f"Image size: {imgsz}, Half precision: {half}")
    except Exception as e:
        print(f"!!!!!!!!!! Error loading model !!!!!!!!!: {e}")
        import traceback
        traceback.print_exc()

load_model_globally()

@app.route('/detect', methods=['POST'])
def detect_objects():
    if model is None:
        return jsonify({"error": "Model is not loaded, check server logs for errors."}), 500
    try:
        if 'image' not in request.files:
            return jsonify({"error": "未上傳圖片"}), 400
        
        file = request.files['image']
        # 將圖片讀入記憶體
        img_bytes = file.read()
        nparr = np.frombuffer(img_bytes, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        # 準備圖片進行預測
        img0 = image.copy()
        img = cv2.resize(img0, (imgsz, imgsz))
        img = img[:, :, ::-1].transpose(2, 0, 1)  # BGR to RGB, HWC to CHW
        img = np.ascontiguousarray(img)

        img = torch.from_numpy(img).to(device)
        img = img.half() if half else img.float()
        img /= 255.0
        if img.ndimension() == 3:
            img = img.unsqueeze(0)
        
        # YOLO 模型預測
        pred = model(img, augment=False)[0]
        pred = non_max_suppression(pred, conf_thres=0.25, iou_thres=0.45, classes=None, agnostic=False)
        
        # 儲存裁剪後的圖像和預測結果
        cropped_images = []
        detection_index = 0
        for i, det in enumerate(pred): # detections per image
            if len(det):
                # 將座標從 imgsz 縮放回原始圖片尺寸
                det[:, :4] = scale_coords(img.shape[2:], det[:, :4], img0.shape).round()
                
                for *xyxy, conf, cls in reversed(det):
                    x1, y1, x2, y2 = int(xyxy[0]), int(xyxy[1]), int(xyxy[2]), int(xyxy[3])
                    
                    # 從原始圖片中裁剪
                    crop_img = img0[y1:y2, x1:x2]
                    
                    if crop_img.size == 0:
                        print(f"Warning: Crop image size is 0 for box {xyxy}, skipping.")
                        continue
                    
                    # 編碼為 base64
                    success, buffer = cv2.imencode('.jpg', crop_img)
                    if success:
                        img_base64 = base64.b64encode(buffer).decode('utf-8')
                        
                        # 準備預測結果
                        prediction_data = [{
                            'class_id': int(cls),
                            'class_name': model.names[int(cls)],
                            'confidence': float(conf),
                            'box': [x1, y1, x2, y2]
                        }]

                        cropped_images.append({
                            "filename": f"crop_{detection_index}.jpg",
                            "image_data": img_base64,
                            "prediction": {
                                "code": 0,
                                "data": prediction_data
                            }
                        })
                        detection_index += 1
                    else:
                        print(f"Warning: Could not encode cropped image for box {xyxy}.")

        return jsonify({"predictions": cropped_images})
    
    except Exception as e:
        print(f"!!!!!!!!!! An error occurred during detection !!!!!!!!!: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001)
