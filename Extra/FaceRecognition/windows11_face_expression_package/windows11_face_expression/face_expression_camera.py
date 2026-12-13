"""
Windows 11 实时人脸检测与粗略表情识别
技术：OpenCV + MediaPipe Face Mesh
快捷键：
  q / ESC : 退出
  c       : 切换到下一个可用摄像头
  s       : 保存当前画面截图
  m       : 显示/隐藏面部关键点
"""

import argparse
import time
from datetime import datetime
from pathlib import Path

import cv2
import mediapipe as mp


# MediaPipe Face Mesh landmark indices
MOUTH_LEFT = 61
MOUTH_RIGHT = 291
UPPER_LIP = 13
LOWER_LIP = 14


def distance(p1, p2):
    """二维归一化坐标之间的欧氏距离。"""
    dx = p1[0] - p2[0]
    dy = p1[1] - p2[1]
    return (dx * dx + dy * dy) ** 0.5


def classify_expression(landmarks):
    """
    使用面部几何比例进行粗略表情分类。
    返回：标签、用于调试的指标。
    注意：这是启发式规则，不是心理状态或情绪诊断。
    """
    left = (landmarks[MOUTH_LEFT].x, landmarks[MOUTH_LEFT].y)
    right = (landmarks[MOUTH_RIGHT].x, landmarks[MOUTH_RIGHT].y)
    upper = (landmarks[UPPER_LIP].x, landmarks[UPPER_LIP].y)
    lower = (landmarks[LOWER_LIP].x, landmarks[LOWER_LIP].y)

    # 用左右脸颊附近的关键点近似脸部宽度
    face_left = (landmarks[234].x, landmarks[234].y)
    face_right = (landmarks[454].x, landmarks[454].y)

    mouth_width = distance(left, right)
    mouth_open = distance(upper, lower)
    face_width = max(distance(face_left, face_right), 1e-6)

    smile_ratio = mouth_width / face_width
    open_ratio = mouth_open / max(mouth_width, 1e-6)

    # 阈值为经验值，受拍摄角度、距离、个体差异及光照影响
    if open_ratio > 0.32:
        label = "Open mouth / Tendency toward surprise"
    elif smile_ratio > 0.28 and open_ratio > 0.035:
        label = "Smiling / Tendency toward happiness"
    elif smile_ratio > 0.28 and open_ratio <= 0.035:
        label = "Smiling but mouth closed"
    elif smile_ratio <= 0.28 and open_ratio > 0.035:
        label = "Mouth open but not smiling"
    else:
        label = "Neutral / Not smiling"

    return label, smile_ratio, open_ratio


def open_camera(index, width, height):
    """打开摄像头。Windows 优先尝试 DirectShow，失败后回退默认后端。"""
    cap = cv2.VideoCapture(index, cv2.CAP_DSHOW)
    if not cap.isOpened():
        cap.release()
        cap = cv2.VideoCapture(index)

    if cap.isOpened():
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
        # 某些摄像头/驱动不支持该设置，失败不影响运行
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        return cap

    cap.release()
    return None


def find_camera(start_index, max_index, width, height):
    """从 start_index 开始，查找下一个可打开的摄像头。"""
    for idx in range(start_index, max_index + 1):
        cap = open_camera(idx, width, height)
        if cap is not None:
            return idx, cap
    return None, None


def main():
    parser = argparse.ArgumentParser(
        description="实时人脸检测与粗略表情识别（OpenCV + MediaPipe）"
    )
    parser.add_argument("--camera", type=int, default=0,
                        help="启动摄像头索引，默认 0")
    parser.add_argument("--max-cameras", type=int, default=5,
                        help="扫描的最大摄像头索引，默认 5")
    parser.add_argument("--width", type=int, default=1280,
                        help="摄像头请求宽度，默认 1280")
    parser.add_argument("--height", type=int, default=720,
                        help="摄像头请求高度，默认 720")
    parser.add_argument("--max-faces", type=int, default=5,
                        help="最多检测人脸数，默认 5")
    args = parser.parse_args()

    camera_index = args.camera
    cap = open_camera(camera_index, args.width, args.height)
    if cap is None:
        print(f"[错误] 无法打开摄像头索引 {camera_index}。")
        print("请检查摄像头权限、连接状态，或尝试 --camera 1。")
        return

    mp_face_mesh = mp.solutions.face_mesh
    mp_drawing = mp.solutions.drawing_utils

    show_mesh = True
    screenshot_dir = Path("screenshots")
    screenshot_dir.mkdir(exist_ok=True)

    # Face Mesh 在 CPU 上即可运行
    try:
        with mp_face_mesh.FaceMesh(
            static_image_mode=False,
            max_num_faces=args.max_faces,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5,
        ) as face_mesh:

            prev_time = time.time()
            fps = 0.0
            print("程序已启动：q退出，c切换摄像头，s截图，m显示/隐藏关键点。")

            while True:
                ok, frame = cap.read()
                if not ok:
                    print("[警告] 摄像头读取失败，尝试重新打开当前摄像头……")
                    cap.release()
                    time.sleep(0.5)
                    cap = open_camera(camera_index, args.width, args.height)
                    if cap is None:
                        print("[错误] 摄像头重新连接失败，程序结束。")
                        break
                    continue

                # 镜像显示更符合自拍预览习惯；检测坐标仍对应当前画面
                frame = cv2.flip(frame, 1)
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                rgb.flags.writeable = False
                results = face_mesh.process(rgb)
                rgb.flags.writeable = True

                face_count = 0
                h, w = frame.shape[:2]

                if results.multi_face_landmarks:
                    for face_landmarks in results.multi_face_landmarks:
                        face_count += 1
                        pts = face_landmarks.landmark

                        xs = [p.x for p in pts]
                        ys = [p.y for p in pts]
                        x1 = max(0, int(min(xs) * w))
                        y1 = max(0, int(min(ys) * h))
                        x2 = min(w - 1, int(max(xs) * w))
                        y2 = min(h - 1, int(max(ys) * h))

                        expression, smile_ratio, open_ratio = classify_expression(pts)

                        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 220, 0), 2)
                        cv2.putText(
                            frame, f"Face {face_count}: {expression}",
                            (x1, max(25, y1 - 10)),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 220, 0), 2,
                            cv2.LINE_AA
                        )

                        if show_mesh:
                            mp_drawing.draw_landmarks(
                                image=frame,
                                landmark_list=face_landmarks,
                                connections=mp_face_mesh.FACEMESH_CONTOURS,
                                landmark_drawing_spec=None,
                                connection_drawing_spec=mp_drawing.DrawingSpec(
                                    color=(80, 180, 255), thickness=1, circle_radius=1
                                ),
                            )

                now = time.time()
                elapsed = now - prev_time
                if elapsed > 0:
                    instant_fps = 1.0 / elapsed
                    fps = instant_fps if fps == 0 else (0.9 * fps + 0.1 * instant_fps)
                prev_time = now

                cv2.putText(frame, f"Camera: {camera_index} | Faces: {face_count} | FPS: {fps:.1f}",
                            (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.65,
                            (0, 255, 255), 2, cv2.LINE_AA)
                cv2.putText(frame, "q: quit  c: switch camera  s: screenshot  m: mesh",
                            (10, h - 15), cv2.FONT_HERSHEY_SIMPLEX, 0.52,
                            (255, 255, 255), 1, cv2.LINE_AA)

                cv2.imshow("Live Face Detection & Expression (OpenCV + MediaPipe)", frame)
                key = cv2.waitKey(1) & 0xFF

                if key in (ord("q"), 27):
                    break
                elif key == ord("m"):
                    show_mesh = not show_mesh
                elif key == ord("s"):
                    filename = screenshot_dir / (
                        "face_capture_" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".jpg"
                    )
                    if cv2.imwrite(str(filename), frame):
                        print(f"[截图] 已保存：{filename.resolve()}")
                    else:
                        print("[警告] 截图保存失败。")
                elif key == ord("c"):
                    cap.release()
                    next_start = camera_index + 1
                    new_index, new_cap = find_camera(
                        next_start, args.max_cameras, args.width, args.height
                    )
                    if new_cap is None:
                        print("[提示] 后续索引未发现摄像头，尝试从索引 0 重新扫描。")
                        new_index, new_cap = find_camera(
                            0, camera_index, args.width, args.height
                        )

                    if new_cap is not None:
                        camera_index, cap = new_index, new_cap
                        print(f"[摄像头] 已切换到索引 {camera_index}")
                    else:
                        print("[错误] 没有找到其他可用摄像头，尝试重新打开原摄像头。")
                        cap = open_camera(camera_index, args.width, args.height)
                        if cap is None:
                            print("[错误] 原摄像头也无法重新打开，程序结束。")
                            break

    except Exception as exc:
        print(f"[运行错误] {exc}")
        raise
    finally:
        cap.release()
        cv2.destroyAllWindows()
        print("程序已退出，摄像头资源已释放。")


if __name__ == "__main__":
    main()
