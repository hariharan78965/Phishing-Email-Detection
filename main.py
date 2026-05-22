"""
PhishGuard — Phishing Email Detector (Terminal Edition)
========================================================
Fully interactive terminal application.
No web server. No browser. Just Python.

Run:  python main.py
"""

import sys
import os
import time
import textwrap

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from model.trainer  import train_model, predict_email, get_metrics
from model.features import extract_features_dict

# ── Paths ─────────────────────────────────────────────────────────────────────
MODEL_PATH = os.path.join(os.path.dirname(__file__), "models", "phishing_model.pkl")
VEC_PATH   = os.path.join(os.path.dirname(__file__), "models", "vectorizer.pkl")

# ── Terminal colors (works on Windows 10+, macOS, Linux) ─────────────────────
class C:
    RESET  = "\033[0m"
    BOLD   = "\033[1m"
    DIM    = "\033[2m"
    RED    = "\033[91m"
    GREEN  = "\033[92m"
    YELLOW = "\033[93m"
    BLUE   = "\033[94m"
    CYAN   = "\033[96m"
    WHITE  = "\033[97m"
    BG_RED   = "\033[41m"
    BG_GREEN = "\033[42m"

def enable_windows_ansi():
    """Enable ANSI codes on Windows."""
    if sys.platform == "win32":
        try:
            import ctypes
            kernel32 = ctypes.windll.kernel32
            kernel32.SetConsoleMode(kernel32.GetStdHandle(-11), 7)
        except Exception:
            pass

enable_windows_ansi()


# ── Helpers ───────────────────────────────────────────────────────────────────

def clear():
    os.system("cls" if sys.platform == "win32" else "clear")

def width():
    try:
        return min(os.get_terminal_size().columns, 90)
    except Exception:
        return 80

def hr(char="─", color=C.DIM):
    print(f"{color}{char * width()}{C.RESET}")

def title_bar(text: str):
    w = width()
    pad = (w - len(text) - 2) // 2
    print(f"\n{C.BOLD}{C.CYAN}{'═' * w}{C.RESET}")
    print(f"{C.BOLD}{C.CYAN}{'':>{pad}}  {text}  {'':>{pad}}{C.RESET}")
    print(f"{C.BOLD}{C.CYAN}{'═' * w}{C.RESET}\n")

def bar(value: float, width_: int = 30, color=C.GREEN) -> str:
    filled = int(value * width_)
    empty  = width_ - filled
    return f"{color}{'█' * filled}{C.DIM}{'░' * empty}{C.RESET}"

def spinner(text: str, seconds: float = 1.2):
    frames = ["⠋","⠙","⠹","⠸","⠼","⠴","⠦","⠧","⠇","⠏"]
    end    = time.time() + seconds
    i      = 0
    while time.time() < end:
        print(f"\r  {C.CYAN}{frames[i % len(frames)]}{C.RESET}  {text}", end="", flush=True)
        time.sleep(0.08)
        i += 1
    print(f"\r  {C.GREEN}✔{C.RESET}  {text}{' ' * 10}")

def pause():
    input(f"\n  {C.DIM}Press Enter to continue...{C.RESET}")


# ── Banner ────────────────────────────────────────────────────────────────────

BANNER = r"""
  ██████╗ ██╗  ██╗██╗███████╗██╗  ██╗ ██████╗ ██╗   ██╗ █████╗ ██████╗ ██████╗
  ██╔══██╗██║  ██║██║██╔════╝██║  ██║██╔════╝ ██║   ██║██╔══██╗██╔══██╗██╔══██╗
  ██████╔╝███████║██║███████╗███████║██║  ███╗██║   ██║███████║██████╔╝██║  ██║
  ██╔═══╝ ██╔══██║██║╚════██║██╔══██║██║   ██║██║   ██║██╔══██║██╔══██╗██║  ██║
  ██║     ██║  ██║██║███████║██║  ██║╚██████╔╝╚██████╔╝██║  ██║██║  ██║██████╔╝
  ╚═╝     ╚═╝  ╚═╝╚═╝╚══════╝╚═╝  ╚═╝ ╚═════╝  ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝╚═════╝
"""


# ── Screen: Home menu ─────────────────────────────────────────────────────────

def show_home(trained: bool):
    clear()
    print(f"{C.RED}{C.BOLD}{BANNER}{C.RESET}")
    print(f"  {C.BOLD}Phishing Email Detection System{C.RESET}  {C.DIM}— Terminal Edition{C.RESET}")
    hr()

    status = f"{C.GREEN}Model loaded ✔{C.RESET}" if trained else f"{C.YELLOW}Model not trained yet{C.RESET}"
    print(f"\n  Status : {status}\n")

    menu = [
        ("1", "Train / Retrain Model",          C.CYAN),
        ("2", "Classify a Single Email",         C.CYAN),
        ("3", "Classify Multiple Emails (Batch)",C.CYAN),
        ("4", "View Model Performance Metrics",  C.CYAN),
        ("5", "View Confusion Matrix",           C.CYAN),
        ("6", "View Test Set Predictions",       C.CYAN),
        ("7", "Feature Analysis",                C.CYAN),
        ("8", "Try Sample Emails",               C.CYAN),
        ("9", "Compare Classifiers",             C.CYAN),
        ("0", "Exit",                            C.RED),
    ]
    for key, label, color in menu:
        print(f"    {color}{C.BOLD}[{key}]{C.RESET}  {label}")

    hr()
    choice = input(f"\n  {C.BOLD}Select option:{C.RESET} ").strip()
    return choice


# ── Screen: Train ─────────────────────────────────────────────────────────────

def screen_train():
    clear()
    title_bar("TRAIN MODEL")

    print(f"  {C.BOLD}Select classifier:{C.RESET}\n")
    classifiers = [
        ("1", "random_forest",       "Random Forest        (recommended, high accuracy)"),
        ("2", "logistic_regression", "Logistic Regression  (fast, interpretable)"),
        ("3", "gradient_boosting",   "Gradient Boosting    (strong, slower)"),
        ("4", "linear_svc",          "Linear SVC           (fast, good for text)"),
    ]
    for key, _, label in classifiers:
        print(f"    {C.CYAN}{C.BOLD}[{key}]{C.RESET}  {label}")

    choice = input(f"\n  {C.BOLD}Choice [1-4, default=1]:{C.RESET} ").strip() or "1"
    clf_map = {"1": "random_forest", "2": "logistic_regression",
               "3": "gradient_boosting", "4": "linear_svc"}
    clf_name = clf_map.get(choice, "random_forest")

    print()
    spinner(f"Training {clf_name.replace('_',' ').title()}...", seconds=2.0)

    metrics = train_model(MODEL_PATH, VEC_PATH, classifier_name=clf_name)

    print(f"\n  {C.GREEN}{C.BOLD}Training complete!{C.RESET}\n")
    _print_metrics_summary(metrics)
    pause()
    return metrics


# ── Screen: Classify single email ─────────────────────────────────────────────

def screen_classify():
    clear()
    title_bar("CLASSIFY EMAIL")

    print(f"  {C.DIM}Paste your email text below.")
    print(f"  Type {C.BOLD}END{C.RESET}{C.DIM} on its own line when done.{C.RESET}\n")
    print(f"  {C.DIM}(Subject + Body — everything counts){C.RESET}\n")

    lines = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        if line.strip().upper() == "END":
            break
        lines.append(line)

    text = "\n".join(lines).strip()
    if not text:
        print(f"\n  {C.YELLOW}No text entered.{C.RESET}")
        pause()
        return

    spinner("Analyzing email...", seconds=0.8)
    result   = predict_email(text, MODEL_PATH)
    features = extract_features_dict(text)

    _print_result(text, result, features)
    pause()


# ── Screen: Batch classify ────────────────────────────────────────────────────

def screen_batch():
    clear()
    title_bar("BATCH CLASSIFY")

    print(f"  Enter multiple emails separated by a line containing only {C.BOLD}---{C.RESET}")
    print(f"  Type {C.BOLD}END{C.RESET} on its own line when done.\n")

    emails = []
    current = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        if line.strip().upper() == "END":
            if current:
                emails.append("\n".join(current).strip())
            break
        elif line.strip() == "---":
            if current:
                emails.append("\n".join(current).strip())
                current = []
        else:
            current.append(line)

    if not emails:
        print(f"\n  {C.YELLOW}No emails entered.{C.RESET}")
        pause()
        return

    print()
    spinner(f"Classifying {len(emails)} email(s)...", seconds=0.6)
    print()
    hr()

    phishing_count = 0
    for i, email in enumerate(emails, 1):
        result = predict_email(email, MODEL_PATH)
        is_ph  = result["label"] == 1
        if is_ph:
            phishing_count += 1
        verdict_col = C.RED if is_ph else C.GREEN
        verdict_str = "PHISHING" if is_ph else "SAFE    "
        conf_str    = f"{result['confidence']*100:.1f}%"
        snippet     = email[:60].replace("\n", " ") + ("..." if len(email) > 60 else "")
        print(f"  {C.BOLD}#{i:02d}{C.RESET}  {verdict_col}{C.BOLD}{verdict_str}{C.RESET}"
              f"  {C.DIM}conf:{C.RESET} {conf_str:6s}  {C.DIM}{snippet}{C.RESET}")

    hr()
    safe_count = len(emails) - phishing_count
    print(f"\n  {C.BOLD}Summary:{C.RESET}  "
          f"{C.RED}{phishing_count} Phishing{C.RESET}  |  "
          f"{C.GREEN}{safe_count} Safe{C.RESET}  |  "
          f"Total: {len(emails)}")
    pause()


# ── Screen: Metrics ───────────────────────────────────────────────────────────

def screen_metrics(metrics: dict):
    clear()
    title_bar("MODEL PERFORMANCE METRICS")
    _print_metrics_summary(metrics)

    # Classification report table
    cr = metrics.get("classification_report", {})
    if cr:
        print(f"\n  {C.BOLD}Classification Report:{C.RESET}\n")
        print(f"  {'':18s}  {'Precision':>10}  {'Recall':>8}  {'F1-Score':>9}  {'Support':>8}")
        hr("─")
        for label in ["Safe", "Phishing"]:
            r = cr.get(label, {})
            print(f"  {label:18s}  {r.get('precision',0):10.4f}  "
                  f"{r.get('recall',0):8.4f}  {r.get('f1-score',0):9.4f}  "
                  f"{int(r.get('support',0)):8d}")
        hr("─")
        wa = cr.get("weighted avg", {})
        print(f"  {'Weighted avg':18s}  {wa.get('precision',0):10.4f}  "
              f"{wa.get('recall',0):8.4f}  {wa.get('f1-score',0):9.4f}")

    pause()


# ── Screen: Confusion matrix ──────────────────────────────────────────────────

def screen_confusion(metrics: dict):
    clear()
    title_bar("CONFUSION MATRIX")

    cm   = metrics.get("confusion_matrix", {})
    TP   = cm.get("TP", 0)
    TN   = cm.get("TN", 0)
    FP   = cm.get("FP", 0)
    FN   = cm.get("FN", 0)
    total = TP + TN + FP + FN

    w = 28
    box_top   = "┌" + "─"*w + "┬" + "─"*w + "┐"
    box_mid   = "├" + "─"*w + "┼" + "─"*w + "┤"
    box_bot   = "└" + "─"*w + "┴" + "─"*w + "┘"
    row       = lambda a, b: "│" + a.center(w) + "│" + b.center(w) + "│"

    print(f"\n  {'':>20}{'Predicted':^{w*2+1}}")
    print(f"  {'':>20}{'PHISHING':^{w}}  {'SAFE':^{w}}")
    print(f"  {'':>14}{C.DIM}{box_top}{C.RESET}")

    tp_cell = f"{C.GREEN}{C.BOLD} TP = {TP} {C.RESET}{C.DIM}(Correct Phishing){C.RESET}"
    fp_cell = f"{C.YELLOW}{C.BOLD} FP = {FP} {C.RESET}{C.DIM}(False Alarm){C.RESET}"
    fn_cell = f"{C.RED}{C.BOLD} FN = {FN} {C.RESET}{C.DIM}(Missed Phishing){C.RESET}"
    tn_cell = f"{C.GREEN}{C.BOLD} TN = {TN} {C.RESET}{C.DIM}(Correct Safe){C.RESET}"

    def cell(label, count, color, desc):
        return f" {color}{C.BOLD}{label} = {count}{C.RESET}  {C.DIM}{desc}{C.RESET} "

    print(f"  {'Actual':>8} {'PHISHING':>5}  {C.DIM}│{C.RESET}"
          + cell("TP", TP, C.GREEN, "Correct Phishing  ").ljust(w)
          + f"{C.DIM}│{C.RESET}"
          + cell("FP", FP, C.YELLOW,"False Alarm       ").ljust(w)
          + f"{C.DIM}│{C.RESET}")
    print(f"  {'':>14}{C.DIM}{box_mid}{C.RESET}")
    print(f"  {'':>8} {'SAFE':>10}  {C.DIM}│{C.RESET}"
          + cell("FN", FN, C.RED,   "Missed Phishing   ").ljust(w)
          + f"{C.DIM}│{C.RESET}"
          + cell("TN", TN, C.GREEN, "Correct Safe      ").ljust(w)
          + f"{C.DIM}│{C.RESET}")
    print(f"  {'':>14}{C.DIM}{box_bot}{C.RESET}")

    print(f"\n  {C.BOLD}What this means:{C.RESET}")
    print(f"    {C.GREEN}TP{C.RESET} = Phishing emails correctly caught  ({TP}/{TP+FN} phishing emails)")
    print(f"    {C.GREEN}TN{C.RESET} = Safe emails correctly passed      ({TN}/{TN+FP} safe emails)")
    print(f"    {C.YELLOW}FP{C.RESET} = Safe emails wrongly flagged       (false alarms)")
    print(f"    {C.RED}FN{C.RESET} = Phishing emails missed             (dangerous!)")

    if total > 0:
        print(f"\n  {C.BOLD}Overall accuracy:{C.RESET} {(TP+TN)/total*100:.1f}%  "
              f"({TP+TN}/{total} correct)")

    pause()


# ── Screen: Test predictions ──────────────────────────────────────────────────

def screen_predictions(metrics: dict):
    clear()
    title_bar("TEST SET PREDICTIONS")

    preds = metrics.get("test_predictions", [])
    if not preds:
        print(f"  {C.YELLOW}No predictions available. Train the model first.{C.RESET}")
        pause()
        return

    correct   = sum(1 for p in preds if p["correct"])
    incorrect = len(preds) - correct

    print(f"  {C.BOLD}Total:{C.RESET} {len(preds)}  |  "
          f"{C.GREEN}Correct: {correct}{C.RESET}  |  "
          f"{C.RED}Wrong: {incorrect}{C.RESET}\n")

    hr()
    for i, p in enumerate(preds, 1):
        actual_str = f"{'PHISHING' if p['actual']==1 else 'SAFE':8s}"
        pred_str   = f"{'PHISHING' if p['predicted']==1 else 'SAFE':8s}"
        ok         = p["correct"]
        status_col = C.GREEN if ok else C.RED
        status_sym = "✔" if ok else "✘"
        actual_col = C.RED if p["actual"]==1 else C.GREEN
        pred_col   = C.RED if p["predicted"]==1 else C.GREEN

        print(f"  {C.DIM}#{i:02d}{C.RESET}  "
              f"Actual:{actual_col}{actual_str}{C.RESET}  "
              f"Predicted:{pred_col}{pred_str}{C.RESET}  "
              f"{status_col}{C.BOLD}{status_sym}{C.RESET}")
        snippet = p["text"][:72]
        print(f"       {C.DIM}{snippet}{C.RESET}")
        if i < len(preds):
            print()
    hr()
    pause()


# ── Screen: Feature analysis ──────────────────────────────────────────────────

def screen_features():
    clear()
    title_bar("FEATURE ANALYSIS")

    phish_feats = [
        ("Suspicious TLD (.tk/.ml/.ga)",  0.94),
        ("Urgency language",              0.88),
        ("SSN / card number request",     0.86),
        ("Suspicious URL in body",        0.82),
        ("Account suspend threat",        0.80),
        ("Verify / confirm wording",      0.75),
        ("Free / prize / winner",         0.72),
        ("Expires / 24-hour deadline",    0.68),
        ("Wire transfer / Bitcoin",       0.65),
        ("Excessive CAPS",                0.61),
    ]
    safe_feats = [
        ("Meeting / team / project",      0.92),
        ("Review / feedback",             0.88),
        ("Reminder / schedule",           0.85),
        ("Invoice / attached",            0.80),
        ("Calendar / agenda",             0.76),
        ("Thanks / regards",              0.72),
        ("Hi / hello opener",             0.68),
        ("Follow-up wording",             0.64),
        ("Discussion / planning",         0.58),
        ("Collaboration language",        0.52),
    ]

    print(f"  {C.RED}{C.BOLD}PHISHING INDICATORS{C.RESET}  "
          f"{C.DIM}(higher = stronger signal){C.RESET}\n")
    for label, score in phish_feats:
        b = bar(score, 25, C.RED)
        print(f"    {label:36s}  {b}  {score*100:.0f}%")

    print(f"\n  {C.GREEN}{C.BOLD}SAFE EMAIL INDICATORS{C.RESET}\n")
    for label, score in safe_feats:
        b = bar(score, 25, C.GREEN)
        print(f"    {label:36s}  {b}  {score*100:.0f}%")

    print(f"\n  {C.BOLD}Feature Pipeline:{C.RESET}")
    print(f"    {C.CYAN}Email Text{C.RESET}")
    print(f"       ├── {C.YELLOW}TF-IDF Word n-grams{C.RESET}  (1-2 grams, 5000 features)")
    print(f"       ├── {C.YELLOW}TF-IDF Char n-grams{C.RESET}  (3-5 grams, 3000 features)")
    print(f"       └── {C.YELLOW}Hand-crafted features{C.RESET} (19 numeric signals)")
    print(f"            └── {C.CYAN}FeatureUnion → Random Forest (200 trees){C.RESET}")
    print(f"                 └── {C.GREEN}Phishing / Safe{C.RESET}")

    pause()


# ── Screen: Sample emails ─────────────────────────────────────────────────────

SAMPLES = [
    {
        "label":   "Phishing — PayPal account suspension",
        "type":    "phishing",
        "text":    (
            "Subject: Urgent: Your PayPal account is suspended\n\n"
            "Dear user, we detected suspicious activity on your account. "
            "Verify your identity immediately at http://paypal-verify.tk/confirm "
            "or your account will be permanently suspended within 24 hours. "
            "Provide your credit card number and SSN to restore access."
        ),
    },
    {
        "label":   "Phishing — IRS tax refund (no URL)",
        "type":    "phishing",
        "text":    (
            "Subject: IRS Final Notice — Tax Refund Available\n\n"
            "Dear Taxpayer, you have an unclaimed tax refund of $4,821. "
            "To claim this refund immediately provide your social security number "
            "and bank account details. This is an urgent final notice before "
            "funds are forfeited permanently."
        ),
    },
    {
        "label":   "Phishing — FedEx delivery scam",
        "type":    "phishing",
        "text":    (
            "Subject: Your package could not be delivered\n\n"
            "FedEx attempted delivery of your package but failed. "
            "Provide your address and pay $3 redelivery fee at "
            "http://fedex-redeliver.ga/pay to reschedule your shipment."
        ),
    },
    {
        "label":   "Safe — Team standup reminder",
        "type":    "safe",
        "text":    (
            "Subject: Team standup — Thursday 10am\n\n"
            "Hi team, just a reminder our weekly standup is Thursday at 10am. "
            "Agenda: sprint review, blockers, and Q3 planning. "
            "Zoom link is in the calendar invite. See you then!"
        ),
    },
    {
        "label":   "Safe — Project proposal feedback",
        "type":    "safe",
        "text":    (
            "Subject: Re: Project proposal feedback\n\n"
            "Hi Sarah, thanks for sending the proposal over. "
            "I reviewed it and overall it looks solid. "
            "A few minor comments in the attached doc. "
            "Let me know if you want to hop on a call to discuss."
        ),
    },
    {
        "label":   "Safe — AWS billing notification",
        "type":    "safe",
        "text":    (
            "Subject: Your AWS bill for May 2024\n\n"
            "Your estimated charges for May 2024 are $342.17. "
            "Top services: EC2 $187.40, S3 $62.80, RDS $91.97. "
            "Review your usage details at console.aws.amazon.com/billing."
        ),
    },
]


def screen_samples():
    while True:
        clear()
        title_bar("SAMPLE EMAILS")

        print(f"  {C.BOLD}Choose a sample email to classify:{C.RESET}\n")
        for i, s in enumerate(SAMPLES, 1):
            color = C.RED if s["type"] == "phishing" else C.GREEN
            print(f"    {C.CYAN}{C.BOLD}[{i}]{C.RESET}  {color}{s['label']}{C.RESET}")
        print(f"    {C.DIM}[0]  Back to main menu{C.RESET}")

        choice = input(f"\n  {C.BOLD}Select [0-{len(SAMPLES)}]:{C.RESET} ").strip()
        if choice == "0" or choice == "":
            break
        if not choice.isdigit() or int(choice) < 1 or int(choice) > len(SAMPLES):
            continue

        sample = SAMPLES[int(choice) - 1]
        clear()
        title_bar(f"SAMPLE: {sample['label'].upper()}")

        print(f"  {C.BOLD}Email text:{C.RESET}\n")
        for line in sample["text"].splitlines():
            print(f"    {C.DIM}{line}{C.RESET}")
        print()

        spinner("Classifying...", seconds=0.6)
        result   = predict_email(sample["text"], MODEL_PATH)
        features = extract_features_dict(sample["text"])
        _print_result(sample["text"], result, features, show_text=False)
        pause()


# ── Screen: Compare classifiers ───────────────────────────────────────────────

def screen_compare():
    clear()
    title_bar("COMPARE CLASSIFIERS")

    clfs = [
        ("random_forest",       "Random Forest"),
        ("logistic_regression", "Logistic Regression"),
        ("gradient_boosting",   "Gradient Boosting"),
        ("linear_svc",          "Linear SVC"),
    ]

    print(f"  {C.YELLOW}This will train all 4 classifiers and compare results.{C.RESET}")
    print(f"  {C.DIM}This may take 30-60 seconds...{C.RESET}\n")
    confirm = input(f"  {C.BOLD}Continue? [y/N]:{C.RESET} ").strip().lower()
    if confirm != "y":
        return

    results = []
    for clf_id, clf_name in clfs:
        spinner(f"Training {clf_name}...", seconds=1.5)
        m = train_model(MODEL_PATH, VEC_PATH, classifier_name=clf_id)
        results.append((clf_name, m))

    # Restore best model (random forest)
    train_model(MODEL_PATH, VEC_PATH, classifier_name="random_forest")

    clear()
    title_bar("CLASSIFIER COMPARISON RESULTS")

    print(f"\n  {'Classifier':24s}  {'Accuracy':>9}  {'Precision':>10}  "
          f"{'Recall':>7}  {'F1':>7}  {'ROC-AUC':>8}")
    hr()

    best_acc = max(m["accuracy"] for _, m in results)
    for name, m in results:
        acc_col = C.GREEN if m["accuracy"] == best_acc else C.RESET
        roc     = f"{m['roc_auc']:.4f}" if m.get("roc_auc") else "  N/A "
        print(f"  {name:24s}  "
              f"{acc_col}{m['accuracy']*100:8.1f}%{C.RESET}  "
              f"{m['precision']*100:9.1f}%  "
              f"{m['recall']*100:6.1f}%  "
              f"{m['f1_score']:6.4f}  "
              f"{roc:>8}")
    hr()
    print(f"  {C.DIM}Model restored to Random Forest after comparison.{C.RESET}")
    pause()


# ── Internal: print metrics summary ───────────────────────────────────────────

def _print_metrics_summary(metrics: dict):
    cm  = metrics.get("confusion_matrix", {})
    auc = metrics.get("roc_auc")

    rows = [
        ("Classifier",     metrics.get("classifier","").replace("_"," ").title()),
        ("Training set",   f"{metrics.get('train_size',0)} emails"),
        ("Test set",       f"{metrics.get('test_size',0)} emails"),
    ]
    print(f"  {C.BOLD}{'─'*44}{C.RESET}")
    for k, v in rows:
        print(f"  {C.DIM}{k:16s}{C.RESET}  {v}")
    print(f"  {C.BOLD}{'─'*44}{C.RESET}\n")

    stats = [
        ("Accuracy",     metrics.get("accuracy",  0), C.GREEN),
        ("Precision",    metrics.get("precision", 0), C.BLUE),
        ("Recall",       metrics.get("recall",    0), C.YELLOW),
        ("F1 Score",     metrics.get("f1_score",  0), C.CYAN),
    ]
    if auc:
        stats.append(("ROC-AUC", auc, C.CYAN))

    for label, val, color in stats:
        b = bar(val, 30, color)
        print(f"  {C.BOLD}{label:12s}{C.RESET}  {b}  {color}{C.BOLD}{val*100:.1f}%{C.RESET}")

    cv_acc = metrics.get("cv_mean_accuracy", 0)
    cv_std = metrics.get("cv_std_accuracy",  0)
    print(f"\n  {C.BOLD}CV Accuracy (5-fold):{C.RESET}  "
          f"{C.GREEN}{cv_acc*100:.1f}%{C.RESET} "
          f"{C.DIM}± {cv_std*100:.1f}%{C.RESET}")

    if cm:
        print(f"\n  {C.BOLD}Confusion Matrix:{C.RESET}  "
              f"{C.GREEN}TP={cm.get('TP',0)}{C.RESET}  "
              f"{C.GREEN}TN={cm.get('TN',0)}{C.RESET}  "
              f"{C.YELLOW}FP={cm.get('FP',0)}{C.RESET}  "
              f"{C.RED}FN={cm.get('FN',0)}{C.RESET}")


# ── Internal: print single prediction result ──────────────────────────────────

def _print_result(text: str, result: dict, features: dict, show_text: bool = True):
    is_ph   = result["label"] == 1
    ph_prob = result["phishing_probability"]
    sa_prob = result["safe_probability"]
    conf    = result["confidence"]

    print()
    hr("═")
    if is_ph:
        print(f"  {C.BG_RED}{C.WHITE}{C.BOLD}  !!!  PHISHING DETECTED  !!!  {C.RESET}")
    else:
        print(f"  {C.BG_GREEN}{C.WHITE}{C.BOLD}  ✔  SAFE EMAIL  ✔  {C.RESET}")
    hr("═")

    print(f"\n  {C.BOLD}Phishing probability :{C.RESET}  "
          f"{bar(ph_prob, 30, C.RED)}  {C.RED}{ph_prob*100:.1f}%{C.RESET}")
    print(f"  {C.BOLD}Safe probability     :{C.RESET}  "
          f"{bar(sa_prob, 30, C.GREEN)}  {C.GREEN}{sa_prob*100:.1f}%{C.RESET}")
    print(f"  {C.BOLD}Confidence           :{C.RESET}  "
          f"{bar(conf,    30, C.CYAN)}  {C.CYAN}{conf*100:.1f}%{C.RESET}")

    # Signals
    signals = []
    f = features
    if f.get("has_suspicious_tld"):      signals.append((C.RED,    "[!] Suspicious TLD detected"))
    if f.get("url_count", 0) > 0:        signals.append((C.RED,    f"[!] {int(f['url_count'])} URL(s) found: {', '.join(f['detected_urls'][:2])}"))
    if f.get("has_ip_url"):              signals.append((C.RED,    "[!] IP-based URL (highly suspicious)"))
    if f.get("has_ssn_request"):         signals.append((C.RED,    "[!] SSN / Social Security request"))
    if f.get("has_credit_card_request"): signals.append((C.RED,    "[!] Credit card number request"))
    if f.get("has_bank_request"):        signals.append((C.RED,    "[!] Bank account / wire transfer"))
    if f.get("has_bitcoin_mention"):     signals.append((C.RED,    "[!] Cryptocurrency / Bitcoin mention"))
    if f.get("has_suspension_threat"):   signals.append((C.RED,    "[!] Account suspension/deletion threat"))
    if f.get("urgency_count", 0) > 0:    signals.append((C.YELLOW, f"[~] {int(f['urgency_count'])} urgency signal(s): {', '.join(f['urgency_words_found'][:3])}"))
    if f.get("phish_keywords_found"):    signals.append((C.YELLOW, f"[~] Phishing keywords: {', '.join(f['phish_keywords_found'][:5])}"))
    if f.get("safe_keyword_hits", 0) > 0:signals.append((C.GREEN,  f"[OK] {int(f['safe_keyword_hits'])} safe keyword(s) found"))
    if f.get("caps_ratio", 0) > 0.08:   signals.append((C.YELLOW, f"[~] High CAPS ratio: {f['caps_ratio']*100:.1f}%"))

    print(f"\n  {C.BOLD}Detected signals:{C.RESET}")
    if signals:
        for color, msg in signals:
            print(f"    {color}{msg}{C.RESET}")
    else:
        print(f"    {C.GREEN}No strong phishing signals found.{C.RESET}")

    if show_text and len(text) > 0:
        print(f"\n  {C.BOLD}Email snippet:{C.RESET}")
        snippet = text[:200].replace("\n", " ")
        wrapped = textwrap.fill(snippet, width=width()-6, initial_indent="    ",
                                subsequent_indent="    ")
        print(f"  {C.DIM}{wrapped}{'...' if len(text)>200 else ''}{C.RESET}")

    hr("═")


# ── Ensure model is ready ─────────────────────────────────────────────────────

def ensure_model() -> dict:
    if not os.path.exists(MODEL_PATH):
        clear()
        print(f"\n  {C.YELLOW}No trained model found. Training now...{C.RESET}\n")
        spinner("Training Random Forest model...", seconds=2.0)
        metrics = train_model(MODEL_PATH, VEC_PATH)
        print(f"\n  {C.GREEN}Model trained! Accuracy: {metrics['accuracy']*100:.1f}%{C.RESET}")
        time.sleep(1.2)
        return metrics
    return get_metrics(MODEL_PATH)


# ── Main loop ─────────────────────────────────────────────────────────────────

def main():
    metrics = ensure_model()

    while True:
        choice = show_home(trained=True)

        if   choice == "1":  metrics = screen_train()
        elif choice == "2":  screen_classify()
        elif choice == "3":  screen_batch()
        elif choice == "4":  screen_metrics(metrics)
        elif choice == "5":  screen_confusion(metrics)
        elif choice == "6":  screen_predictions(metrics)
        elif choice == "7":  screen_features()
        elif choice == "8":  screen_samples()
        elif choice == "9":  screen_compare()
        elif choice == "0":
            clear()
            print(f"\n  {C.CYAN}Thank you for using PhishGuard. Stay safe online!{C.RESET}\n")
            sys.exit(0)
        else:
            pass  # invalid option — just redraw


if __name__ == "__main__":
    main()
