"""청음평론팀: 완성한 소리를 귀로 듣고 채점한다. Gemini의 무료 한도로 듣고, 붐비면 건너뛴다. 결과는 사람이 고칠 때 참고한다.
python -m marketing.audio.critic out/x/sound.wav [비교할 예전 소리.wav]"""
import base64
import json
import subprocess
import sys

ASK = '''한국어 숏폼 단편영화의 소리입니다. 영화 음향감독이자 까다로운 시청자로서 끝까지 듣고 솔직하게 평가하세요. 칭찬은 빼세요.
JSON 하나로만 답하세요: {"또렷함":1-10,"음악":1-10,"효과음":1-10,"현장감":1-10,"감정":1-10,"균형":1-10,
"문제":[{"초":숫자,"무엇":"귀에 거슬리거나 어색한 것","고칠법":"구체적으로"}],"음악이목소리를가린곳":[초],"가장좋은순간":"몇 초, 왜","한줄평":""}'''
VERSUS = '''같은 이야기의 소리 두 가지입니다. 어느 쪽이 더 영화 같고 끝까지 듣고 싶은지 고르세요. JSON 하나로만 답하세요: {"고른것":"A|B","까닭":"","A의문제":"","B의문제":""}'''


def clip(path):
    made = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-b:a", "96k", "-f", "mp3", "-"], capture_output=True, check=True).stdout
    return {"inlineData": {"mimeType": "audio/mp3", "data": base64.b64encode(made).decode()}}


def main(new, old=None):
    from marketing.company.watch_desk import ask
    print("[청음평론팀]", json.dumps(ask([clip(new), {"text": ASK}], .2), ensure_ascii=False))
    for turn in range(2 if old else 0):  # 어느 쪽이 새것인지 숨기고, 차례를 바꿔 두 번 묻는다
        pair = [("새것", new), ("예전", old)]
        if turn:
            pair.reverse()
        answer = ask([{"text": "소리 A"}, clip(pair[0][1]), {"text": "소리 B"}, clip(pair[1][1]), {"text": VERSUS}], .2)
        print(f"[청음평론팀] A={pair[0][0]} B={pair[1][0]}", json.dumps(answer, ensure_ascii=False))


if __name__ == "__main__":
    main(*sys.argv[1:3])
