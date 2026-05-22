# PhishGuard — Terminal Phishing Email Detector

A fully terminal-based machine learning application that classifies emails as
**Phishing** or **Safe** — no web browser, no localhost, just Python in your terminal.

---

## Quick Start (3 commands)

```bash
pip install -r requirements.txt
python main.py
```

That's it. The model trains automatically on first launch.

---

## Project Structure

```
phishing_terminal/
├── main.py               ← Run this. Full interactive terminal UI
├── requirements.txt      ← 3 dependencies only
├── README.md
│
├── model/
│   ├── __init__.py
│   ├── dataset.py        ← 70 labeled emails (35 phishing + 35 safe)
│   ├── features.py       ← 19 hand-crafted feature extractor
│   └── trainer.py        ← sklearn pipeline, train, evaluate, predict
│
└── models/               ← Auto-created on first run
    ├── phishing_model.pkl
    └── phishing_model_metrics.json
```

---

## Menu Options

| Option | Description |
|--------|-------------|
| 1 | Train / Retrain model (choose from 4 classifiers) |
| 2 | Classify a single email (type or paste text) |
| 3 | Batch classify multiple emails at once |
| 4 | View full model performance metrics |
| 5 | Visual confusion matrix with explanation |
| 6 | Browse all test set predictions |
| 7 | Feature analysis — what signals matter |
| 8 | Try 6 built-in sample emails |
| 9 | Compare all 4 classifiers side-by-side |
| 0 | Exit |

---

## Features

- **Random Forest** classifier (200 trees) — default
- **TF-IDF** word + character n-grams (8000 features combined)
- **19 hand-crafted signals**: suspicious TLDs, SSN requests, urgency words,
  credit card patterns, Bitcoin mentions, CAPS ratio, and more
- **5-fold cross-validation** for robust accuracy measurement
- **Batch mode**: classify many emails in one go with a summary
- **Classifier comparison**: train all 4 algorithms and compare metrics
- Colored terminal output — works on Windows 10+, macOS, Linux

---

## Available Classifiers

```
1. Random Forest        (default — best overall)
2. Logistic Regression  (fast, interpretable)
3. Gradient Boosting    (strong, slightly slower)
4. Linear SVC           (fast, good for text)
```

Switch with option 1 from the main menu, or retrain any time.

---

## Batch Mode Format

In option 3, separate emails with `---` on its own line, then type `END`:

```
Subject: Urgent verify account
Click http://secure.tk to verify now or account suspended
---
Hi team, standup is Thursday at 10am. See you then!
---
END
```

---

## Requirements

- Python 3.8+
- scikit-learn >= 1.3.0
- numpy >= 1.24.0
- joblib >= 1.3.0

```bash
pip install -r requirements.txt
```
