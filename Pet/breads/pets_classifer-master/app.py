# -*- coding: utf-8 -*-
# @File    : app.py
# @Author  : AaronJny
# @Time    : 2019/12/18
# @Desc    :
import tensorflow as tf
from flask import Flask
from flask import jsonify
from flask import request, render_template

import settings
from models import my_densenet

app = Flask(__name__)

# 导入模型
model = my_densenet()
# 加载训练好的参数
model.load_weights(settings.MODEL_PATH)

# 根據使用者最新提供的列表，建立最終的、最精確的英文到中文犬種名稱對照表
ENGLISH_TO_CHINESE_MAP = {
    'formosan': '台灣土狗',
    'shiba': '柴犬',
    'dachshund': '臘腸狗',
    'bichon': '比熊犬',
    'corgi': '柯基',
    'akita': '秋田犬',
    'dalmatian': '大麥町犬',
    'Chihuahua': '吉娃娃',
    'Maltese_dog': '馬爾濟斯',
    'Shih-Tzu': '西施犬',
    'Rhodesian_ridgeback': '羅得西亞背脊犬',
    'Afghan_hound': '阿富汗獵犬',
    'beagle': '米格魯',
    'whippet': '惠比特犬',
    'Norwegian_elkhound': '挪威獵麋犬',
    'Weimaraner': '威瑪犬',
    'Yorkshire_terrier': '約克夏㹴',
    'Boston_bull': '波士頓㹴',
    'miniature_schnauzer': '迷你雪納瑞',
    'West_Highland_white_terrier': '西高地白㹴',
    'golden_retriever': '黃金獵犬',
    'Labrador_retriever': '拉布拉多犬',
    'Old_English_sheepdog': '英國古代牧羊犬',
    'Shetland_sheepdog': '喜樂蒂牧羊犬',
    'Border_collie': '邊境牧羊犬',
    'Rottweiler': '羅威那犬',
    'German_shepherd': '德國牧羊犬',
    'Doberman': '杜賓犬',
    'miniature_pinscher': '迷你品犬',
    'Tibetan_mastiff': '藏獒',
    'French_bulldog': '法國鬥牛犬',
    'Saint_Bernard': '聖伯納犬',
    'malamute': '阿拉斯加雪橇犬',
    'Siberian_husky': '哈士奇',
    'Samoyed': '薩摩耶犬',
    'pug': '巴哥犬',
    'Pomeranian': '博美犬',
    'chow': '鬆獅犬',
    'poodle': '貴賓狗',
    'Mixed_breed_dogs': '米克斯'
}


@app.route('/', methods=['GET'])
def index():
    """
    首页，vue入口
    """
    return render_template('index.html')


@app.route('/api/v1/pets_classify/', methods=['POST'])
def pets_classify():
    """
    宠物图片分类接口，上传一张图片，返回此图片上的宠物是那种类别，概率多少
    """
    print("====== [DEBUG] 收到一個 /api/v1/pets_classify/ 請求 ======")
    try:
        # 获取用户上传的图片
        img_str = request.files.get('file').read()
        # 进行数据预处理
        x = tf.image.decode_image(img_str, channels=3)
        x = tf.image.resize(x, (224, 224))
        x = x / 255.
        x = (x - tf.constant(settings.IMAGE_MEAN)) / tf.constant(settings.IMAGE_STD)
        x = tf.reshape(x, (1, 224, 224, 3))
        # 预测
        print("====== [DEBUG] 圖片預處理完成，準備進行模型預測 ======")
        y_pred = model(x)
        print("====== [DEBUG] 模型預測完成 ======")

        # 获取前两名的预测结果
        top_2 = tf.nn.top_k(y_pred, k=2)
        probs = top_2.values.numpy()[0]
        indices = top_2.indices.numpy()[0]

        # 第一个预测
        first_pred_class_en = settings.CODE_CLASS_MAP.get(indices[0])
        first_pred_class_ch = ENGLISH_TO_CHINESE_MAP.get(first_pred_class_en, first_pred_class_en) # 找不到中文則退回英文
        first_pred_conf = float(probs[0])
        print(f"====== [DEBUG] Top-1 Prediction: {first_pred_class_ch} with confidence {first_pred_conf}")

        # 第二个预测
        second_pred_class_en = settings.CODE_CLASS_MAP.get(indices[1])
        second_pred_class_ch = ENGLISH_TO_CHINESE_MAP.get(second_pred_class_en, second_pred_class_en) # 找不到中文則退回英文
        second_pred_conf = float(probs[1])
        print(f"====== [DEBUG] Top-2 Prediction: {second_pred_class_ch} with confidence {second_pred_conf}")

        # 将预测结果组织成前端期望的json格式
        res = {
            'first_prediction': {
                'class': first_pred_class_ch,
                'confidence': first_pred_conf
            },
            'second_prediction': {
                'class': second_pred_class_ch,
                'confidence': second_pred_conf
            }
        }
        # 返回json数据
        return jsonify(res)
    except Exception as e:
        print("====== [ERROR] 處理請求時發生嚴重錯誤 ======")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e), 'code': 500}), 500


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=settings.WEB_PORT)
