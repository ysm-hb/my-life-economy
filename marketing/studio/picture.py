"""화면기술팀: 완성된 영상에서 컷마다 한 장씩 뽑아 어둡거나 날아간 화면, 멈춘 화면, 색의 흐름을 잰다."""
import subprocess

import numpy as np

W, H, FPS = 90, 160, 8


def flicker(video):
    """한두 장만 검거나 하얗게 튀는 화면을 24장 모두에서 찾는다"""
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(video), "-vf", "fps=24,scale=18:32", "-f", "rawvideo", "-pix_fmt", "gray", "-"], check=True, capture_output=True).stdout
    light = np.frombuffer(raw, np.uint8).reshape(-1, 32 * 18).mean(1) / 255
    return [f"{i / 24:.2f}초: 화면이 한순간 깜빡입니다" for i in flashes(light)]


def flashes(light):
    found = []
    for i in range(2, len(light) - 2):
        around = [light[i - 2], light[i + 2]]
        if light[i] < min(around) - .12 or light[i] > max(around) + .3:
            found.append(i)
    return [i for i in found if i - 1 not in found]


def frames(video):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(video), "-vf", f"fps={FPS},scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3).astype(np.float32) / 255


def check(pictures, cuts):
    notes, rows = [], []
    light = pictures @ np.array([.2126, .7152, .0722], np.float32)
    for c in cuts:
        a, b = int(c["start"] * FPS), max(int(c["start"] * FPS) + 1, int((c["start"] + c["dur"]) * FPS))
        part = light[a:b]
        if not len(part):
            continue
        rows.append(float(part.mean()))
        dark = float((part.mean((1, 2)) < .035).mean() * c["dur"])
        if dark > .7:
            notes.append(f"{c['start']:.0f}초: 화면이 {dark:.1f}초 동안 거의 검습니다")
        if (part > .985).mean() > .12:
            notes.append(f"{c['start']:.0f}초: 밝은 곳이 하얗게 날아갔습니다")
        if part.std() < .07 and dark <= .7:
            notes.append(f"{c['start']:.0f}초: 밝고 어두운 차이가 적어 화면이 탁합니다")
    still = np.abs(np.diff(light, axis=0)).mean((1, 2)) < .0006
    run = longest = 0
    for s in still:
        run = run + 1 if s else 0
        longest = max(longest, run)
    if longest / FPS > .6:
        notes.append(f"움직임이 멈춘 화면이 {longest / FPS:.1f}초 있습니다")
    return {"평균 밝기": round(float(np.mean(rows)), 3), "가장 오래 멈춘 시간": round(longest / FPS, 2)}, notes


def sheet(video, cuts, out):
    """컷마다 한 장씩 모은 그림"""
    times = "+".join(f"lt(abs(t-{c['start'] + c['dur'] * .6:.3f}),0.0209)" for c in cuts)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-vf", f"select='{times}',scale=216:-1,tile=10x{-(-len(cuts) // 10)}:padding=6:color=white", "-vsync", "0", "-frames:v", "1", str(out)], check=True)
