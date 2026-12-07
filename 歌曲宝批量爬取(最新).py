import requests
from lxml import etree
import time
import json
import random
import base64
import os
import ddddocr

# 设置目录，用于保存下载的音乐
song_file = '歌曲宝'
if not os.path.exists(song_file):
    os.makedirs(song_file)

name = input('请输入歌手姓名：')
url = 'https://www.gequbao.com/s/' + name
headers = {
    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/150.0.0.0 Safari/537.36'}
sousuo_resp = requests.get(url=url, headers=headers)
tree = etree.HTML(sousuo_resp.text)
a_tags = tree.xpath('//a[@class="hover-zoom d-block text-decoration-none"]')

for a in a_tags:
    detail_url = a.xpath('./@href')[0]
    detail_url = 'https://www.gequbao.com' + detail_url
    music_name = a.xpath('./@title')[0]
    print(f'开始下载{music_name}')

    detail_resp = requests.get(url=detail_url, headers=headers)
    detail_result = detail_resp.text

    str_data = detail_result.split('\\u0022play_id\\u0022:\\u0022')[1]
    play_id = str_data.split('\\u0022')[0]

    play_url = 'https://www.gequbao.com/member/common-play-url'
    play_data = {'id': play_id}

    # 尝试直接获取音乐链接
    music_url = None
    try:
        play_resp = requests.post(url=play_url, data=play_data, headers=headers)
        result = json.loads(play_resp.text)
        music_url = result['data']['url']
    except:
        # 直接获取失败，尝试验证码识别（最多3次）
        print(f'{music_name}无法直接获取链接，尝试验证码识别')

        for attempt in range(1, 4):
            print(f'--- 第{attempt}次尝试验证码识别 ---')

            # 1、获取验证码图片
            random_num = random.random()
            captcha_url = f'https://www.gequbao.com/api/captcha?{random_num}'
            captcha_resp = requests.get(url=captcha_url, headers=headers)
            data = json.loads(captcha_resp.text)
            img_field = data['data']['img']
            key = data['data']['key']

            # 2、Base64解码图片
            if img_field.startswith('data:image/jpeg;base64,'):
                base64_data = img_field.split(',', 1)[1]
            else:
                base64_data = img_field
            base64_data = base64_data.strip()
            missing_padding = len(base64_data) % 4
            if missing_padding:
                base64_data += '=' * (4 - missing_padding)
            img_bytes = base64.b64decode(base64_data, validate=False)

            # 3、保存并识别验证码
            captcha_file = f'captcha{attempt}.jpg'
            with open(captcha_file, 'wb') as f:
                f.write(img_bytes)

            ocr = ddddocr.DdddOcr(show_ad=False)
            with open(captcha_file, 'rb') as f:
                captcha_bytes = f.read()
            captcha_code = ocr.classification(captcha_bytes)
            print(f'第{attempt}次识别结果: {captcha_code}')

            # 4、用识别结果请求音乐链接
            play_data1 = {
                'id': play_id,
                'captchaCode': captcha_code,
                'key': key
            }
            play_resp = requests.post(url=play_url, data=play_data1, headers=headers)
            result = json.loads(play_resp.text)

            try:
                music_url = result['data']['url']
                print(f'第{attempt}次识别成功！')
                break
            except:
                print(f'第{attempt}次识别失败，重试中...')

        # 3次都失败则跳过
        if music_url is None:
            print(f'{music_name}无法获取链接地址，跳过下载')
            continue

    # 下载音乐
    music_resp = requests.get(url=music_url, headers=headers)
    with open(f'{song_file}/{music_name}.mp3', 'wb') as f:
        f.write(music_resp.content)
    print(f'{song_file}/{music_name}下载完成')
    time.sleep(random.randint(1, 4))
