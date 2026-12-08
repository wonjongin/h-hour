<div align="center">

# ⏳ h-hour

**종료 시각까지 남은 시간을 터미널 전체화면에 띄워 주는 카운트다운 시계.**<br>
D-day를 시간 단위로 센다고 보면 됩니다. `H-3`은 3시간 남았다는 뜻이에요.

[![License: MIT](https://img.shields.io/github/license/wonjongin/h-hour?color=2ec4cc)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-3776ab?logo=python&logoColor=white)](https://www.python.org/)
[![Zero dependencies](https://img.shields.io/badge/dependencies-0-brightgreen)](pyproject.toml)
[![Platform](https://img.shields.io/badge/platform-macOS%20%7C%20Linux%20%7C%20Windows-lightgrey)](#-설치)
[![Last commit](https://img.shields.io/github/last-commit/wonjongin/h-hour)](https://github.com/wonjongin/h-hour/commits/main)
[![Stars](https://img.shields.io/github/stars/wonjongin/h-hour?style=social)](https://github.com/wonjongin/h-hour/stargazers)

[English](README.md) · **한국어**

<img src="assets/demo.svg" alt="시험까지 남은 시간을 보여 주는 h-hour 화면" width="820">

</div>

## ✨ 특징

- **전체화면 큰 시계.** 블록 숫자가 터미널 크기에 맞춰 커지고, 창 크기를 바꾸면 다시 배치돼요.
- **한눈에 보는 H-hour.** 위에는 `H-8`, 아래에는 정확한 `HH:MM:SS`, 그리고 진행률 바가 나와요.
- **다양한 시각 입력.** `18:30`, `"2026-12-31 23:59"`, `"12-25 10:00"`, 상대 시간 `+1h30m`까지 받아요.
- **색으로 알림.** 평소엔 청록색, 10분 남으면 노란색, 마지막 1분엔 빨간색이에요.
- **0이 된 뒤에도 계속.** 삐 소리와 함께 `H-HOUR`가 깜빡이고, 그 뒤로는 `H+0`처럼 지난 시간을 세요.
- **의존성 없음.** 파이썬 표준 라이브러리만 쓰는 파일 하나예요.

## 📦 설치

```bash
pipx install git+https://github.com/wonjongin/h-hour
```

[uv](https://docs.astral.sh/uv/)를 쓴다면:

```bash
uv tool install git+https://github.com/wonjongin/h-hour
```

설치 없이 바로 실행하려면:

```bash
git clone https://github.com/wonjongin/h-hour && cd h-hour
python3 hhour.py 18:30
```

> [!NOTE]
> Windows에서는 먼저 `pip install windows-curses`를 설치하세요.

## 🚀 사용법

```bash
h-hour 18:30                    # 오늘 18:30 (이미 지났으면 내일)
h-hour 18:30:15
h-hour "2026-12-31 23:59"
h-hour "12-25 10:00"            # 올해 (이미 지났으면 내년)
h-hour +90m                     # 지금부터 90분 뒤
h-hour +1h30m -t "기말고사"      # 제목 붙이기
h-hour 10:30 -s                 # 시:분만 표시
h-hour                          # 실행 후 시각을 물어봄
```

### 옵션

| 옵션 | 설명 |
| --- | --- |
| `-t`, `--title TEXT` | 시계 위에 표시할 제목 |
| `-s`, `--no-seconds` | 초 없이 시:분만 표시 (`08:16`), 분 단위로 올림 |
| `--no-bell` | 시간이 다 됐을 때 소리 내지 않기 |
| `-V`, `--version` | 버전 출력 |

### 단축키

| 키 | 동작 |
| --- | --- |
| `q` / `Esc` | 종료 |

## 🎨 색상

| 남은 시간 | 색 |
| --- | --- |
| 10분 초과 | 청록색 |
| 10분 이하 | 노란색 |
| 1분 이하, H-hour 이후 | 빨간색 |

> [!TIP]
> 한글 제목의 글자 사이가 벌어져 보이면 터미널 폰트를 D2Coding처럼 한글 폭이 맞는 고정폭 폰트로 바꿔 보세요.

## 📄 라이선스

[MIT](LICENSE)
