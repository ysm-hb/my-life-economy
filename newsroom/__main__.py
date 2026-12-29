"""python -m newsroom : 다섯 부서를 차례로 돌린다. 실패하면 사이트는 마지막 호를 유지한다."""
import os
import sys

from . import news_desk, ops_desk, web_desk


def main():
    if ops_desk.already_done() and os.environ.get("TRIAL") != "true":
        print("[운영관리부] 오늘 호가 이미 나와 있어 쉽니다.")
        return
    try:
        briefs = news_desk.run()
        if briefs:
            web_desk.run(briefs)
            ops_desk.record("발행", f"{len(briefs)}건 전달")
        else:
            print("[안내] 새 발표가 없어 지난 호를 그대로 둡니다.")
            ops_desk.record("쉼", "새 발표 없음")
    except RuntimeError as error:
        ops_desk.record("실패", str(error))
        sys.exit(f"[중단] {error}")


if __name__ == "__main__":
    main()
