from aip import AipOcr

# --- 1. 初始化（替换为你的密钥信息）---
# 你的 AppID, API Key, Secret Key (请替换为从百度控制台获取的真实值)
APP_ID = '你的AppID'
API_KEY = '你的API Key'
SECRET_KEY = '你的Secret Key'

# 创建AipOcr客户端
client = AipOcr(APP_ID, API_KEY, SECRET_KEY)

# --- 2. 封装识别函数 ---
def recognize_handwriting(image_path):
    """
    识别图片中的手写或印刷文字
    参数:
        image_path: 图片文件的本地路径
    返回:
        识别到的完整文本(string)
    """
    # 以二进制模式读取图片文件
    with open(image_path, 'rb') as f:
        image = f.read()

    # 调用百度API的手写文字识别接口
    # 如果是高清印刷体，可使用 client.basicAccurate(image)
    result = client.handwriting(image)

    # 解析返回结果
    text_content = ""
    if 'words_result' in result:
        for item in result['words_result']:
            text_content += item['words'] + "\n"
        return text_content.strip()
    else:
        # 识别失败，打印错误信息或返回空字符串
        print(f"识别失败，错误信息: {result}")
        return ""

# --- 3. 调用示例 ---
if __name__ == '__main__':
    # 请将 'test_image.jpg' 替换为你的图片路径
    extracted_text = recognize_handwriting('test_image.jpg')
    print("识别结果:")
    print(extracted_text)