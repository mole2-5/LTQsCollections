# Windows 11 多维面部动作分析升级版

## 环境
Windows 11 64 位，建议 Python 3.11 64 位。普通 CPU 可运行。

## 安装
在项目目录 PowerShell 中执行：
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```
若沿用原项目虚拟环境，只需激活后执行：
```powershell
pip install Pillow "numpy<2"
```

## 运行
```powershell
python face_expression_camera.py
```
可选参数：
```powershell
python face_expression_camera.py --camera 1
python face_expression_camera.py --width 640 --height 480
python face_expression_camera.py --ema-alpha 0.20
```

## 快捷键
- Q / ESC：退出
- C：切换摄像头
- S：保存截图到 screenshots
- M：显示/隐藏面部网格
- D：显示/隐藏特征数值

## 升级点
- 使用 Face Mesh 的 x/y/z 归一化坐标计算三维欧氏距离。
- 用双眼连线和眼睛中点至下巴方向构造局部坐标系，减轻头部平面内旋转/倾斜的影响。
- 微笑同时检查嘴角上扬与嘴宽，降低仅因发音张嘴造成的误判。
- 使用内唇关键点 13、14 估计嘴部开合。
- 增加眼睑开合、眉眼距离、眉间距离和嘴角下垂指标。
- 对各项特征做 EMA 平滑，并要求候选标签连续出现多帧后才切换。
- Pillow 中文文字统一绘制，每帧只转换一次图像。

## 参数提示
EMA alpha 越小越平滑、反应越慢；越大反应越快但更容易抖动。建议 0.20~0.35。
若反应过慢可提高 alpha 或减少连续确认帧数（代码中 stable_frames 默认 4）。

## 技术限制
MediaPipe 的 z 是相对深度，并非标定后的毫米级真实深度。局部坐标系可缓解平面内旋转，但不能完全消除大幅偏航、俯仰和透视影响。若要更准确的三维姿态补偿，需要相机内参、solvePnP 和头部 3D 模型。

表情标签是演示用启发式规则，只描述可观察的面部动作倾向，不能证明真实心理情绪，也不应作为医疗、招聘、考核或其他高风险决策依据。

## 常见问题
- 中文字体异常：确认 `C:\Windows\Fonts\msyh.ttc` 存在；程序也会尝试黑体、宋体。
- MediaPipe 安装失败：确认使用 64 位 Python 3.11，检查 `python --version`。
- 标签仍闪烁：调低 `--ema-alpha`，例如 0.18。
- 反应太慢：调高 `--ema-alpha`，例如 0.4。
- 侧脸不稳定：属于单目关键点深度估计及规则分类限制，尽量保证五官可见。
