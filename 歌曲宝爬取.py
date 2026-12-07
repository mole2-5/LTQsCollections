#初代手搓，多次请求容易失败
import requests
from lxml import etree
import time
import random
import json

msc_url = 'https://www.gequbao.com/s/%E6%9E%97%E4%BF%8A%E6%9D%B0'
msc_headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36 Edg/152.0.0.0'}#/@herf可以直接取

msc_resp = requests.get(msc_url, headers=msc_headers)
tree = etree.HTML(msc_resp.text)

tags = tree.xpath('//a[@class="hover-zoom d-block text-decoration-none"]')
#print(len(tags)) #xpath获取列表
#然后要提取每个元素中的内容
for tag in tags:
    inner_url = tag.xpath('./@href')[0]
    msc_url = 'https://www.gequbao.com'+inner_url
    name = tag.xpath('./@title')[0]#[0]取列表元素，不调用会得到列表

    msc_resp = requests.get(url=msc_url, headers=msc_headers)
    str1 = msc_resp.text
    str2 = str1.split('\\u0022play_id\\u0022:\\u0022')[1]
    inner_id = str2.split('\\u0022')[0]

    play_url = 'https://www.gequbao.com/member/common-play-url'
    play_resp = requests.post(url=play_url, data={'id': inner_id}, headers=msc_headers)
    #print(play_result.text)

    result = json.loads(play_resp.text)
    dlurl = result['data']['url']

    song = requests.get(url=dlurl, headers=msc_headers)

    with open(f'{name}.mp3','wb') as f:
        f.write(song.content)

    time.sleep(random.randint(1, 4))






'''
有一些版权的网站
第一次:requests--找到歌曲列表，歌曲详情页
第二次:requests--找出生证明，有了他才能找爹
第三次:requests--拿着出生证明去找爹，爹给了我歌曲内容，筛选出来儿子
第四次:requests--拿着歌曲链接下载
'''


