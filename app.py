from flask import Flask, request, send_file, render_template
from PIL import Image
import io

app = Flask(__name__)

def decompose_image(img):
    """將圖片分解為純色光[F0]和白光[W]兩部分。"""
    
    # 確保圖片為 RGB 模式 => 因為主要是要分解F_0 & X_min
    img = img.convert('RGB')
    width, height = img.size
    
    # 建立兩個新的圖片物件來存放分解結果
    img_f0 = Image.new('RGB', (width, height))
    img_w = Image.new('RGB', (width, height)) #　(X_min, X_min, X_min)
    
    pixels_f0 = []
    pixels_w = []

    # 遍歷所有像素
    for pixel in img.getdata():
        R, G, B = pixel
        
        # 1. 找出最小值 X_min
        X_min = min(R, G, B)
        
        # 2. 計算純色光 [F0]
        R_f0 = R - X_min
        G_f0 = G - X_min
        B_f0 = B - X_min
        pixels_f0.append((R_f0, G_f0, B_f0))
        
        # 3. 計算白光 [W] (純灰階)
        R_w = X_min
        G_w = X_min
        B_w = X_min
        pixels_w.append((R_w, G_w, B_w))

    img_f0.putdata(pixels_f0)
    img_w.putdata(pixels_w)
    
    return img_f0, img_w

@app.route('/', methods=['GET', 'POST'])
def upload_file():
    if request.method == 'POST':
        if 'file' not in request.files:
            return 'No file part'
        file = request.files['file']
        if file.filename == '':
            return 'No selected file'
        
        # 讀取圖片並進行分解
        img = Image.open(file.stream)
        img_f0, img_w = decompose_image(img)

        # 將結果圖片存入記憶體緩衝區
        byte_arr_f0 = io.BytesIO()
        img_f0.save(byte_arr_f0, format='PNG')
        byte_arr_w = io.BytesIO()
        img_w.save(byte_arr_w, format='PNG')
        
        # 將圖片數據編碼為 base64 傳給前端 (避免檔案 I/O 複雜性)
        import base64
        f0_data = base64.b64encode(byte_arr_f0.getvalue()).decode('utf-8')
        w_data = base64.b64encode(byte_arr_w.getvalue()).decode('utf-8')
        
        return render_template('results.html', f0_img=f0_data, w_img=w_data)
        
    return render_template('upload.html')

if __name__ == '__main__':
    app.run(debug=True)