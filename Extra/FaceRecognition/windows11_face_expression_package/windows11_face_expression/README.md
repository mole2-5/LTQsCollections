# 实时人脸检测与粗略表情识别

## 1. 功能

- 调用笔记本内置摄像头或 USB 外接摄像头。
- 实时检测画面中的多张人脸并绘制人脸框。
- 使用 MediaPipe Face Mesh 提取面部关键点。
- 依据嘴角宽度、嘴唇开合程度等几何比例，给出“微笑倾向”“张嘴/惊讶倾向”“平静/不明显”三类粗略标签。
- 支持切换摄像头、保存截图、显示/隐藏关键点。

> 重要：输出是可观察面部动作的粗略描述，不是对真实情绪、人格或心理状态的判断。不同人、角度、光照、遮挡和摄像头质量都会影响结果。不要将结果用于招聘、考核、身份认证、医疗诊断或其他高风险决策。

## 2. 运行环境

建议：
- Windows 11 64 位
- Python 3.10 或 3.11（建议使用 64 位版本）
- 可用的内置摄像头或 USB 摄像头
- 普通 CPU 即可；无需独立显卡

本项目依赖：
- `opencv-python==4.10.0.84`：摄像头采集、画面显示和绘制。
- `mediapipe==0.10.21`：Face Mesh 人脸关键点模型。

## 3. 安装

在 Windows Terminal、PowerShell 或 CMD 中进入项目目录。

建议创建独立虚拟环境：

`前提是系统要有python3.11版本`
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

如果 PowerShell 阻止激活脚本，可改用 CMD：

```bat
.venv\Scripts\activate.bat
```

也可以不使用 requirements 文件，直接安装：

```powershell
pip install opencv-python==4.10.0.84 mediapipe==0.10.21
```

检查安装：

```powershell
python -c "import cv2, mediapipe as mp; print('OpenCV', cv2.__version__); print('MediaPipe', mp.__version__)"
```

## 4. 运行

默认使用摄像头索引 0：

```powershell
python face_expression_camera.py
```

指定摄像头索引：

```powershell
python face_expression_camera.py --camera 1
```

指定分辨率和最多检测人数：

```powershell
python face_expression_camera.py --camera 0 --width 1280 --height 720 --max-faces 5
```

如果设备索引较大，可增加扫描范围：

```powershell
python face_expression_camera.py --max-cameras 10
```

### 快捷键

| 按键 | 功能 |
|---|---|
| `q` 或 `Esc` | 退出 |
| `c` | 切换到下一个可用摄像头 |
| `s` | 保存当前画面截图 |
| `m` | 显示或隐藏面部关键点 |

截图默认保存在程序当前目录下的 `screenshots` 文件夹。

## 5. 摄像头选择与切换

OpenCV 通常使用整数索引表示摄像头：
- `0` 通常是系统首先枚举到的摄像头，常见为笔记本内置摄像头。
- `1`、`2` 等通常对应其他摄像头，但具体顺序由 Windows 和驱动决定。

连接 USB 摄像头后，可先运行默认程序；按 `c` 尝试切换。也可退出后使用 `--camera 1` 等参数指定启动设备。

如果不知道索引，可依次尝试 `--camera 0`、`--camera 1`、`--camera 2`。程序的 `--max-cameras` 参数控制按键切换时扫描的最大索引。

切换前建议关闭占用摄像头的会议软件、浏览器网页或相机应用。

## 6. 人脸检测与表情判断原理

### 6.1 人脸检测与关键点

MediaPipe Face Mesh 在视频帧中定位人脸，并输出每张脸的面部网格关键点。程序根据关键点坐标计算人脸区域并绘制矩形框，同时绘制面部轮廓线。

### 6.2 表情分类规则

程序使用以下关键点：
- `61`、`291`：嘴部左右端点。
- `13`、`14`：上下唇附近关键点。
- `234`、`454`：脸部左右侧参考点。

计算两个比例：
- `smile_ratio = 嘴角间距 / 脸部宽度`
- `open_ratio = 上下唇间距 / 嘴角间距`

当前经验规则：
1. `open_ratio > 0.22`：显示“张嘴 / 惊讶倾向”。
2. 否则，`smile_ratio > 0.38` 且 `open_ratio > 0.035`：显示“微笑倾向”。
3. 其他情况：显示“平静 / 不明显”。

这些阈值是便于演示的经验参数，不是经过临床或科学验证的情绪分类标准。侧脸、说话、遮挡、夸张表情、个体差异都可能导致误判。若要提高鲁棒性，应使用经过适当验证的表情数据集训练/评估模型，并在目标设备和人群上测试。

## 7. 常见问题

### 7.1 `No module named cv2` 或 `No module named mediapipe`

通常是安装依赖时使用的 Python 与运行程序时的 Python 不一致。先激活虚拟环境，再执行：

```powershell
python -m pip install -r requirements.txt
python face_expression_camera.py
```

### 7.2 `无法打开摄像头索引 0`

- 检查摄像头是否连接、是否被系统禁用。
- 打开 Windows“设置 → 隐私和安全性 → 摄像头”，允许摄像头访问，并允许桌面应用访问摄像头。
- 关闭 Teams、Zoom、浏览器等可能占用摄像头的程序。
- 尝试 `--camera 1` 或其他索引。
- 对 USB 摄像头，拔插后重新运行程序。

### 7.3 摄像头画面黑屏或卡顿

- 降低分辨率，例如 `--width 640 --height 480`。
- 关闭其他占用摄像头的应用。
- 更新摄像头驱动。
- 尝试不同的摄像头索引。

### 7.4 安装 MediaPipe 失败

- 确认使用 64 位 Python 3.10 或 3.11。
- 更新 pip：`python -m pip install --upgrade pip`。
- 确认网络可访问 Python 包索引。
- 不建议在同一个环境中混装多个 OpenCV 包（例如同时安装 `opencv-python` 和 `opencv-contrib-python`）。

### 7.5 表情判断不准确

本程序使用简单几何规则，仅适合演示。保持正脸、光线充足、脸部无遮挡；适当调整 `classify_expression()` 中的阈值。说话、咀嚼、打哈欠也可能被判为张嘴。

### 7.6 窗口无法响应快捷键

先用鼠标点击视频窗口，再按 `q`、`c`、`s` 或 `m`。OpenCV 的 `waitKey` 通常要求显示窗口处于可接收键盘事件的状态。

## 8. 文件清单

- `face_expression_camera.py`：完整主程序。
- `requirements.txt`：依赖及版本。
- `README.md`：本说明文档。
