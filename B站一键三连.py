'''
1. 导入模块
2. 打开b站
3. 判断是否登录
4. 获取所有视频的a标签
5. 循环每个a标签
6. 点击a标签，跳转到视频详情页
7. 判断是否点赞
8. 如果点赞，打印，如果没有点赞，执行一键三连
9. 关闭页面
'''

# 导入库
from DrissionPage import ChromiumPage
# 导入动作链 实现一键三连这个行为必要的模块
from DrissionPage.common import Actions
import time

page = ChromiumPage()

# 访问页面 b站的作者视频页面
page.get(input('Enter Url:'))
# 暂停一秒
time.sleep(1)
print("开始操作")

"""
判断是否登录
1. 如果有登录按钮，就让用户扫码登录
2. 没有，就说明登录了，正常执行后面流程
"""
#获取登录按钮 如果有这个按钮，就说明没登录，需要登录
islogin = page.ele('.header-login-entry') 
# print(islogin) # 找到了


"""
判断登录按钮是否存在
1. 如果按钮存在，返回标签对象
2. 如果按钮不存在，空标签对象
找到了就是 True，没找到就是 False
"""
if islogin:
    print("提示用户手机扫码登录")
    islogin.click()
    input("终端按一下回车，表示扫码完毕登录了") # 作用，为了让代码知道登陆了
    print("已经登录完毕")
else:
    print("你已经登陆过了") # 第二次会保留登陆状态
    
# 获取所有视频的a标签 bili-cover-card就是每个视频a部分
all_video = page.eles('xpath://a[@class="bili-cover-card"]')
# print(len(all_video)) # [40个a]


#循环每个a标签
for new_video in all_video[0:3]:
    #模拟点击 点击a标签，跳转到视频详情页
    new_video.click()
    
    
    # 获取最新打开的页面 由于点击a标签，会自动打开新页面，所以需要获取最新打开的页面
    newpage = page.latest_tab
    
    
    # 一键三连逻辑 先看该作品有没有一键三连，如果有就打印，如果没有就执行一键三连
    # 判别是否点赞 找到点赞按钮： title="点赞（Q）"  这个属性在点赞标签上是唯一的，通过这个属性找
    iszan = newpage.ele('@title:点赞')
    
    
    """
    判断是否点赞
    1. 如果点赞标签的类名有on 说明已经点赞
    2.如果没on 说明还没点赞
    """
    """
    获取属性值
    1. attr() 就是获取标签的属性值
    2. 标签.attr(属性名)
    """

    if "on" in iszan.attr("class"):
        print("被点了")
    else:
        # 执行一键三连 走这个判断说明之前没有点赞
        print("执行一键三连")
        
        # 创建动作链对象 也就是执行这个动作的对象
        ac = Actions(newpage) # 以当前页面为准，创建动作变量
        '''
        移动鼠标到点赞位置
        长按3秒
        松开鼠标
        '''
        #移动 移动鼠标到指定标签上
        ac.move_to(ele_or_loc=iszan)
        time.sleep(1)
        # 按住鼠标左键
        ac.hold() 
        time.sleep(3)
        # 松开鼠标
        ac.release()
        print("实现一键三连")
        
    # 关闭页面 点赞结束后，应该关闭该作品页面
    newpage.close()
    print("这个作品已点赞")
    # 等待 休息一秒，继续下一次循环
    time.sleep(1)

'''
1.打开作者视频页面
2.首次看有没有登录，页面有登录的标签，就说明要登录
    判断如果找到了，就点击自己扫码登录
    如果没找到就打印登录了
3.获取所有作品a标签
    循环每个a标签
        click()点击进去==》新开页面进入详情页
        找到点赞按钮，根据“on”看有没有点赞
        如果on了，说明点了
        如果没on
            创建动作一键三连
        每循环一次，点完了就关闭该页面     
'''
























