# Getting started

## In easy words
You can use the app in three ways: open it on the web, keep it on your phone, or run your own copy from the download. None of them needs an account.

| Home | A lesson | Settings and safety mode |
|---|---|---|
| ![Home screen](https://raw.githubusercontent.com/keyur140/Vidya-Open/main/docs/screenshots/02_home.png) | ![A lesson](https://raw.githubusercontent.com/keyur140/Vidya-Open/main/docs/screenshots/04_lesson.png) | ![Settings](https://raw.githubusercontent.com/keyur140/Vidya-Open/main/docs/screenshots/13_settings.png) |

## 1. Open it on the web
Go to https://keyur140.github.io/Vidya-Open/ on a phone or a computer. Choose your language, then a subject.

## 2. Keep it on your phone or computer
After opening the page, use "Add to Home screen" (phone) or "Install" (computer browser). After the first visit the app works offline. Lesson packs are saved when you first open a subject, so open the subjects you want while you still have internet.

## 3. Run your own copy
Download the release zip from https://github.com/keyur140/Vidya-Open/releases/latest, unzip it, then:

```bash
python -m http.server 8000 -d app
# open http://localhost:8000
```

To share it without internet, copy the `app/` folder to an SD card or another computer and run the same command there.

## For developers and researchers

```bash
pip install -r requirements.txt
python -m pytest tests --ignore=tests/e2e   # 135 tests
python verify.py                            # checks every file fingerprint, rebuilds the maths pack byte for byte
python run_all.py                           # build, gates and the studies that need no internet or model
```

More detail: [REPRODUCE.md](https://github.com/keyur140/Vidya-Open/blob/main/REPRODUCE.md) and [Reproduce and verify](Reproduce-and-verify).

## Your data
The app stores progress only on your own device. The privacy benchmark measured 0 requests to other hosts while learning ([runs/benchmarks/privacy_integrity.json](https://github.com/keyur140/Vidya-Open/blob/main/runs/benchmarks/privacy_integrity.json)).
