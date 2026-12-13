"""Windows 11 实时人脸检测与多维面部动作分析
快捷键：Q/ESC退出，C切换摄像头，S截图，M网格开关，D特征数值开关。
注意：输出是可观察面部动作倾向，不是对真实心理情绪的判断。
"""
import argparse, time
from datetime import datetime
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np
from PIL import Image, ImageDraw, ImageFont


def load_font(size):
    for path in (r"C:\Windows\Fonts\msyh.ttc",
                 r"C:\Windows\Fonts\simhei.ttf",
                 r"C:\Windows\Fonts\simsun.ttc"):
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                pass
    return ImageFont.load_default()


def xyz(lm, i):
    p = lm[i]
    return np.array([p.x, p.y, p.z], dtype=float)


def d3(a, b):
    return float(np.linalg.norm(a - b))


def face_axes(lm):
    """用双眼连线和眼睛中点至下巴方向构造面部局部坐标系。"""
    le, re = xyz(lm, 33), xyz(lm, 263)
    origin = (le + re) / 2
    xv = re - le
    xv /= max(np.linalg.norm(xv), 1e-9)
    yv = xyz(lm, 152) - origin
    yv -= np.dot(yv, xv) * xv
    yv /= max(np.linalg.norm(yv), 1e-9)
    zv = np.cross(xv, yv)
    zv /= max(np.linalg.norm(zv), 1e-9)
    return origin, xv, yv, zv


def local_point(lm, i, axes):
    origin, xv, yv, zv = axes
    delta = xyz(lm, i) - origin
    return np.array([np.dot(delta, xv), np.dot(delta, yv), np.dot(delta, zv)])


def extract_features(lm):
    axes = face_axes(lm)
    face_w = max(d3(xyz(lm, 234), xyz(lm, 454)), 1e-6)
    p = lambda i: local_point(lm, i, axes)

    # 内唇间距（13、14）比外唇轮廓更适合估计嘴部开合
    ml, mr, up, low = p(61), p(291), p(13), p(14)
    mouth_center = (up + low) / 2
    corner_mid = (ml + mr) / 2
    mouth_width = d3(xyz(lm, 61), xyz(lm, 291))
    inner_gap = d3(xyz(lm, 13), xyz(lm, 14))
    # 局部 y 轴朝下，嘴角高于唇中心时结果为正
    smile_lift = (mouth_center[1] - corner_mid[1]) / face_w

    # 眼睑开合 / 眼宽
    eye_l = d3(xyz(lm, 159), xyz(lm, 145)) / max(d3(xyz(lm, 33), xyz(lm, 133)), 1e-6)
    eye_r = d3(xyz(lm, 386), xyz(lm, 374)) / max(d3(xyz(lm, 362), xyz(lm, 263)), 1e-6)
    eye_open = (eye_l + eye_r) / 2

    # 眉眼间距、内眉间距作为眉部动作的粗略指标
    brow_raise = (
        d3(xyz(lm, 105), xyz(lm, 159)) +
        d3(xyz(lm, 334), xyz(lm, 386))
    ) / (2 * face_w)
    brow_gap = d3(xyz(lm, 107), xyz(lm, 336)) / face_w

    return {
        "mouth_width": mouth_width / face_w,
        "mouth_open": inner_gap / max(mouth_width, 1e-6),
        "smile_lift": float(smile_lift),
        "eye_open": float(eye_open),
        "brow_raise": float(brow_raise),
        "brow_gap": float(brow_gap),
        "downturn": float(max(0, -smile_lift)),
    }


class TemporalFilter:
    """逐特征 EMA + 连续帧确认，抑制标签闪烁。"""
    def __init__(self, alpha=0.28, stable_frames=4):
        self.alpha = alpha
        self.stable_frames = stable_frames
        self.values = None
        self.label = "分析中"
        self.pending = None
        self.count = 0

    def update(self, features):
        if self.values is None:
            self.values = dict(features)
        else:
            for k, v in features.items():
                self.values[k] = self.alpha * v + (1 - self.alpha) * self.values[k]
        return self.values

    def stabilize(self, candidate):
        if candidate == self.label:
            self.pending, self.count = None, 0
        elif candidate == self.pending:
            self.count += 1
        else:
            self.pending, self.count = candidate, 1
        if self.count >= self.stable_frames:
            self.label, self.pending, self.count = candidate, None, 0
        return self.label


def classify(f):
    mouth_open, eye = f["mouth_open"], f["eye_open"]
    brow, lift = f["brow_raise"], f["smile_lift"]
    width, gap, down = f["mouth_width"], f["brow_gap"], f["downturn"]

    if mouth_open > 0.22 and (eye > 0.105 or brow > 0.105):
        return "惊讶倾向"
    if mouth_open > 0.22:
        return "张嘴倾向"
    # 微笑必须同时满足嘴角上扬与嘴宽条件，避免单纯发音张嘴误判
    if lift > 0.018 and width > 0.34:
        return "微笑 / 眯眼倾向" if eye < 0.075 else "微笑倾向"
    if down > 0.018 and brow > 0.085:
        return "嘴角下垂倾向"
    if gap < 0.19 and eye < 0.085:
        return "皱眉 / 眯眼倾向"
    if eye < 0.055:
        return "眯眼倾向"
    return "平静 / 不明显"


def open_camera(index, width, height):
    cap = cv2.VideoCapture(index, cv2.CAP_DSHOW)
    if not cap.isOpened():
        cap.release()
        cap = cv2.VideoCapture(index)
    if cap.isOpened():
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        return cap
    cap.release()
    return None


def find_camera(start, end, width, height):
    for i in range(start, end + 1):
        cap = open_camera(i, width, height)
        if cap is not None:
            return i, cap
    return None, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--camera", type=int, default=0)
    ap.add_argument("--max-cameras", type=int, default=5)
    ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--height", type=int, default=720)
    ap.add_argument("--max-faces", type=int, default=5)
    ap.add_argument("--ema-alpha", type=float, default=0.28)
    args = ap.parse_args()
    if not 0.01 <= args.ema_alpha <= 1:
        ap.error("--ema-alpha 应在 0.01 到 1.0 之间")

    cam = args.camera
    cap = open_camera(cam, args.width, args.height)
    if cap is None:
        print(f"无法打开摄像头 {cam}，检查权限或尝试 --camera 1")
        return

    mesh_api = mp.solutions.face_mesh
    draw_api = mp.solutions.drawing_utils
    filters = {}
    show_mesh, show_metrics = True, True
    shots = Path("screenshots")
    shots.mkdir(exist_ok=True)
    font, small, hint = load_font(22), load_font(17), load_font(16)
    prev, fps = time.time(), 0.0

    try:
        with mesh_api.FaceMesh(
            static_image_mode=False,
            max_num_faces=args.max_faces,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5,
        ) as face_mesh:
            print("启动成功：Q退出 C切换 S截图 M网格 D特征数值")
            while True:
                ok, frame = cap.read()
                if not ok:
                    cap.release()
                    time.sleep(0.4)
                    cap = open_camera(cam, args.width, args.height)
                    if cap is None:
                        print("摄像头读取失败，程序结束")
                        break
                    continue

                frame = cv2.flip(frame, 1)
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                rgb.flags.writeable = False
                result = face_mesh.process(rgb)
                rgb.flags.writeable = True
                h, w = frame.shape[:2]
                texts, active, count = [], set(), 0

                if result.multi_face_landmarks:
                    for face_id, face in enumerate(result.multi_face_landmarks, 1):
                        count += 1
                        active.add(face_id)
                        lm = face.landmark
                        xs, ys = [p.x for p in lm], [p.y for p in lm]
                        x1, y1 = max(0, int(min(xs)*w)), max(0, int(min(ys)*h))
                        x2, y2 = min(w-1, int(max(xs)*w)), min(h-1, int(max(ys)*h))
                        try:
                            raw = extract_features(lm)
                        except (ValueError, IndexError, FloatingPointError):
                            continue
                        if face_id not in filters:
                            filters[face_id] = TemporalFilter(args.ema_alpha)
                        smoothed = filters[face_id].update(raw)
                        label = filters[face_id].stabilize(classify(smoothed))

                        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 220, 0), 2)
                        if show_mesh:
                            draw_api.draw_landmarks(
                                frame, face, mesh_api.FACEMESH_CONTOURS,
                                landmark_drawing_spec=None,
                                connection_drawing_spec=draw_api.DrawingSpec(
                                    color=(80, 180, 255), thickness=1, circle_radius=1
                                )
                            )
                        texts.append((f"人脸 {face_id}：{label}",
                                      (x1, max(35, y1-29)), (0, 220, 0), font))
                        if show_metrics:
                            info = (f"嘴开合:{smoothed['mouth_open']:.2f} "
                                    f"嘴角上扬:{smoothed['smile_lift']:.3f} "
                                    f"眼开合:{smoothed['eye_open']:.2f} "
                                    f"眉眼距:{smoothed['brow_raise']:.2f}")
                            texts.append((info, (x1, min(h-60, y2+4)),
                                          (255, 255, 0), small))

                for old in list(filters):
                    if old not in active:
                        del filters[old]

                now = time.time()
                dt = now - prev
                if dt > 0:
                    current = 1 / dt
                    fps = current if fps == 0 else 0.9 * fps + 0.1 * current
                prev = now
                texts.append((f"摄像头：{cam}  人脸数：{count}  FPS：{fps:.1f}",
                              (10, 8), (0, 255, 255), small))
                texts.append(("Q退出  C切换  S截图  M网格  D特征数值",
                              (10, h-28), (255, 255, 255), hint))

                # 每帧仅做一次 PIL 转换，统一绘制全部中文，降低开销
                pil = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                painter = ImageDraw.Draw(pil)
                for text, pos, bgr, ft in texts:
                    painter.text(pos, text, font=ft,
                                 fill=(bgr[2], bgr[1], bgr[0]),
                                 stroke_width=1, stroke_fill=(0, 0, 0))
                frame = cv2.cvtColor(np.asarray(pil), cv2.COLOR_RGB2BGR)
                cv2.imshow("Face Analysis - OpenCV + MediaPipe", frame)
                key = cv2.waitKey(1) & 0xFF

                if key in (ord("q"), 27):
                    break
                if key == ord("m"):
                    show_mesh = not show_mesh
                elif key == ord("d"):
                    show_metrics = not show_metrics
                elif key == ord("s"):
                    path = shots / ("face_" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".jpg")
                    print("截图已保存" if cv2.imwrite(str(path), frame) else "截图保存失败", path)
                elif key == ord("c"):
                    cap.release()
                    new_id, new_cap = find_camera(cam+1, args.max_cameras,
                                                  args.width, args.height)
                    if new_cap is None:
                        new_id, new_cap = find_camera(0, cam, args.width, args.height)
                    if new_cap is not None:
                        cam, cap = new_id, new_cap
                        filters.clear()
                        print("已切换摄像头：", cam)
                    else:
                        cap = open_camera(cam, args.width, args.height)
                        if cap is None:
                            print("没有可用摄像头")
                            break
    finally:
        cap.release()
        cv2.destroyAllWindows()
        print("程序已退出")


if __name__ == "__main__":
    main()
