"""Build and check source-only CS0075 code practice.

Run with Python, PyMuPDF, Tesseract and the local AndyHub API.
Every PDF page is scanned, including screenshots. No training or downloads run.
"""

import ast
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

import fitz

sys.dont_write_bytecode = True
sys.path[:0] = [
    r"D:\Personal Projects\All In One Reviewer",
    r"C:\Users\Dawn\Documents\Personal Projects\All In One Reviewer",
]
from andyhub_api.schemas import NoteContent

HERE = Path(__file__).resolve().parent
ML = HERE.parent
OUTPUT = ML.parent / "AndyHub Export" / "payload_ml_code_fillins.json"
FINALS = "ML Exam Prep/sources/finals/"
BLOCKS = "ML Exam Prep/ml_code_blocks.py"
QUIZZES = "ML Exam Prep/ml_past_quizzes.py"
TUNING = FINALS + "M5S1 - Model Tuning.pdf"
METRICS = FINALS + "M5S2 - Evaluation Metrics.pdf"
M4 = FINALS + "M4 - Representing Data and Engineering Features - Main.pdf"
NOTEBOOKS = [
    "M1_DataPreprocessing.ipynb", "M2.ipynb", "class.ipynb",
    "K-means1.ipynb", "K-means2.ipynb", "k-means3.ipynb", "k-means4.ipynb",
]
SUBJECT = "Machine Learning Algorithm"
TITLE = "ML Finals Code Fill-ins"
BLANK = re.compile(r"____\((\d+)\)")
CHOICE = re.compile(r"\{\{(.*?)\}\}")

CAPITALS = "Fill-in answers must be typed in CAPITAL LETTERS."
MISTAKES = {
    "A": [
        "SA1: coef_ stores feature weights; intercept_ stores the offset. Keep the trailing underscore.",
        "SA1 keyed isna() wrong: use isnull().sum() for its missing-value question.",
        "SA1: LinearRegression, Ridge and Lasso come from sklearn.linear_model.",
        "SA1: the KNN parameter is n_neighbors, not k or neighbors.",
    ],
    "B": ["SA3: oob_score=True enables the estimate; oob_score_ reads the fitted estimate."],
    "C": [],
    "D": [],
    "E": ["SA1: r2_score and mean_squared_error come from sklearn.metrics, not sklearn.linear_model."],
}

# {{correct|wrong|wrong|wrong}} marks one exam blank and its four choices.
SNIPPETS = [
    (
        "Snippet A: M1/M2 preprocessing and regression",
        ["M1_DataPreprocessing.ipynb", BLOCKS, QUIZZES],
        "Independent M1 preprocessing warm-up, then one wave-data regression split shared by KNN and the linear models. "
        "The permitted code blocks supply the taught regression sequences; the correct SA1 answer supplies isnull().sum().",
        r'''import numpy as np
import pandas as pd
from sklearn.impute import {{SimpleImputer|MeanImputer|StandardScaler|simpleimputer}}
df = pd.read_csv('diabetes_NaN_age 3.csv')
missing_values_summary = df.{{isnull|is_null|is_NaN|IsNull}}().sum()
imputer_mean = SimpleImputer(strategy='mean', missing_values=np.nan)
df['Age'] = imputer_mean.fit_transform(df[['Age']]).ravel()
from sklearn.preprocessing import StandardScaler
scaler = StandardScaler()
numeric_cols = df.select_dtypes(include='number').columns
df[numeric_cols] = scaler.{{fit_transform|FitTransform|fit|predict}}(df[numeric_cols])
import mglearn
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsRegressor
X, y = mglearn.datasets.make_wave(n_samples=60)
X_train, X_test, y_train, y_test = train_test_split(X, y, random_state=0)
reg = KNeighborsRegressor({{n_neighbors|neighbors|k_neighbor|k}}=3)
reg.fit(X_train, y_train)
print("Test set R^2: {:.2f}".format(reg.score(X_test, y_test)))
from sklearn.{{linear_model|metrics|model_selection|preprocessing}} import LinearRegression
lr = LinearRegression().fit(X_train, y_train)
print("lr.coef_: {}".format(lr.{{coef_|coef|intercept_|coeff_}}))
print("lr.intercept_: {}".format(lr.{{intercept_|intercept|coef_|offset_}}))
print("Training set score: {:.2f}".format(lr.score(X_train, y_train)))
print("Test set score: {:.2f}".format(lr.score(X_test, y_test)))
from sklearn.linear_model import Ridge
ridge = {{Ridge|Lasso|LinearRegression|ridge}}().fit(X_train, y_train)
print("Test set score: {:.2f}".format(ridge.score(X_test, y_test)))
from sklearn.linear_model import Lasso
lasso = {{Lasso|Ridge|LogisticRegression|lasso}}().fit(X_train, y_train)
lasso001 = Lasso(alpha=0.01, max_iter=100000).fit(X_train, y_train)''',
    ),
    (
        "Snippet B: M2S3 tree, forest, boosting and SVC",
        ["class.ipynb", BLOCKS, FINALS + "M2S3 drive notes/GB Machines - learning_rate.pdf"],
        "Use the class heart-data split for each classifier, with scaling before SVC fitting. "
        "Tree/SVC sequences come from the permitted code blocks; boosting comes from the learning-rate PDF.",
        r'''import pandas as pd, numpy as np
df = pd.read_csv('heart_v2.csv')  # Load the dataset
X = df.drop('heart disease',axis=1)
y = df['heart disease']
from sklearn.model_selection import train_test_split
X_train, X_test, y_train, y_test = train_test_split(X, y, train_size=0.7, random_state=42)
from sklearn.tree import {{DecisionTreeClassifier|DecisionTreeRegressor|RandomForestClassifier|DecisiontreeClassifier}}
tree = DecisionTreeClassifier(max_depth=4, random_state=0)
tree.fit(X_train, y_train)
print("Accuracy on test set: {:.3f}".format(tree.score(X_test, y_test)))
from sklearn.{{ensemble|tree|metrics|linear_model}} import RandomForestClassifier
classifier_rf = RandomForestClassifier(random_state=42, n_jobs=-1, max_depth=5,
                                       n_estimators=100, {{oob_score|oob_score_|oobscore|OOB_SCORE}}=True)
classifier_rf.fit(X_train, y_train)
print("Training Accuracy:", classifier_rf.score(X_train, y_train))
classifier_rf.{{oob_score_|oob_score|oobscore_|OOB_SCORE_}}
predictions = classifier_rf.predict(X_test)
from sklearn.metrics import accuracy_score
accuracy = accuracy_score(y_test, predictions)
print(f'Accuracy: {accuracy * 100:.2f}%')
from sklearn.ensemble import {{GradientBoostingClassifier|RandomForestClassifier|GradientBoostingRegressor|GradientboostingClassifier}}
clf = GradientBoostingClassifier({{learning_rate|learning_rate_|learn_rate|Learning_rate}}=0.1, n_estimators=100, random_state=42)
clf.fit(X_train, y_train)
predictions = clf.{{predict|fit|score|Predict}}(X_test)
accuracy = accuracy_score(y_test, predictions)
print(f'Accuracy with learning_rate=0.1: {accuracy * 100:.2f}%')
from sklearn.svm import SVC
min_on_training = X_train.min(axis=0)
range_on_training = (X_train - min_on_training).max(axis=0)
X_train_scaled = (X_train - min_on_training) / range_on_training
X_test_scaled = (X_test - min_on_training) / range_on_training
svc = {{SVC|SVR|LinearSVC|svc}}(C=1000)
svc.fit(X_train_scaled, y_train)''',
    ),
    (
        "Snippet C: M3 K-means and the elbow loop",
        ["K-means2.ipynb"],
        "Follow K-means2.ipynb in cell order: generate blobs, collect and plot inertia, then fit and inspect the chosen model.",
        r'''from sklearn.{{cluster|clusters|neighbors|decomposition}} import KMeans
from sklearn.datasets import make_blobs
import matplotlib.pyplot as plt
X, _ = make_blobs(
    n_samples=400,
    centers=3,
    cluster_std=1.0,
    random_state=42
)
inertias = []
k_values = range(1, 11)
for k in k_values:
    model = {{KMeans|Kmeans|KNeighborsClassifier|DBSCAN}}(
        {{n_clusters|n_cluster|n_neighbors|clusters}}=k,
        tol=1e-2,
        random_state=42,
        n_init=5
    )
    model.fit(X)
    inertias.append(model.{{inertia_|inertia|labels_|score_}})
plt.plot(k_values, inertias, marker="o")
plt.show()
kmeans = KMeans(
    n_clusters=3,
    {{tol|max_iter|n_init|tolerance}}=1e-4,
    max_iter=300,
    random_state=42,
    {{n_init|n_iter_|init|n_iterations}}=10
)
kmeans.fit(X)
print("Centroids:\n", kmeans.{{cluster_centers_|cluster_centers|centroids_|Cluster_centers_}})
print("Cluster labels:\n", kmeans.{{labels_|labels|label_|target_}})
print("Iterations used:", kmeans.n_iter_)
print("Inertia:", kmeans.inertia_)''',
    ),
    (
        "Snippet D: M5 cross-validation and grid search",
        [TUNING, "class.ipynb", BLOCKS],
        "Compare KFold, StratifiedKFold and ShuffleSplit on iris, then fit the class notebook's forest grid on the same split. "
        "PDF screenshot pages are discovered during the complete scan, not selected by page number.",
        r'''from sklearn import datasets
from sklearn.model_selection import {{KFold|Kfold|K_Fold|KfoldCV}}, cross_val_score
from sklearn.ensemble import RandomForestClassifier
iris = datasets.load_iris()
X = iris.data
y = iris.target
model = RandomForestClassifier(random_state=42)
kf = KFold({{n_splits|n_split|cv|n_folds}}=5, shuffle=True, random_state=42)
scores = {{cross_val_score|cross_validate_score|cross_val_scores|Cross_val_score}}(model, X, y, cv=kf, scoring='accuracy')
from sklearn.model_selection import {{StratifiedKFold|StratifiedKfold|Stratified_KFold|StratifiedKFoldCV}}, cross_val_score
skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
scores = cross_val_score(model, X, y, {{cv|CV|n_splits|scoring}}=skf, scoring='accuracy')
from sklearn.model_selection import train_test_split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42)
from sklearn.linear_model import LogisticRegression
logreg = LogisticRegression().fit(X_train, y_train)
from sklearn.model_selection import {{ShuffleSplit|ShuffledSplit|Shuffle_Split|ShuffleSplitCV}}
shuffle_split = ShuffleSplit(test_size=.5, train_size=.5, {{n_splits|n_iter|n_folds|cv}}=10)
scores = cross_val_score(logreg, iris.data, iris.target, cv={{shuffle_split|shuffleSplit|shuffle_split_|Shuffle_Split}})
print("Cross-validation scores:\n{}".format(scores))
rf = RandomForestClassifier(random_state=42, n_jobs=-1)
params = {
    'max_depth': [2,3,5,10,20],
    'min_samples_leaf': [5,10,20,50,100,200],
    'n_estimators': [10,25,30,50,100,200]
}
from sklearn.model_selection import {{GridSearchCV|GridSearchCv|GridSearch|Grid_Search_CV}}
grid_search = GridSearchCV(estimator=rf,
                           {{param_grid|params|parameter_grid|grid_params}}=params,
                           cv = 4,
                           n_jobs=-1, verbose=1, {{scoring|score|metric|accuracy_score}}="accuracy")   #verbose parameter controls the level of detail
grid_search.fit(X_train, y_train)
grid_search.{{best_score_|best_score|score_|oob_score_}}
print(f'Best Parameters: {grid_search.best_params_}')''',
    ),
    (
        "Snippet E: M5 classification and regression metrics",
        [TUNING, METRICS, "class.ipynb", FINALS + "M2S3 drive notes/GB Machines - learning_rate.pdf"],
        "Use the taught iris split and forest, then compute precision/recall, a confusion matrix and a classification report. "
        "The final fixed true/predicted arrays are the PDF's separate regression-metrics example, not iris predictions.",
        r'''from sklearn import datasets
iris = datasets.load_iris()
X = iris.data
y = iris.target
from sklearn.model_selection import train_test_split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42)
from sklearn.ensemble import RandomForestClassifier
model = RandomForestClassifier(random_state=42)
model.fit(X_train, y_train)
predictions = model.predict(X_test)
from sklearn.{{metrics|linear_model|model_selection|preprocessing}} import precision_score, recall_score, f1_score
precision = {{precision_score|Precision_score|precision|precision_score_}}(y_test, predictions, average='macro')
y_pred = model.predict(X_test)
recall = {{recall_score|Recall_score|recall|recall_score_}}(y_test, y_pred)
from sklearn.metrics import confusion_matrix, ConfusionMatrixDisplay
cm = {{confusion_matrix|ConfusionMatrix|confusion_matrix_|confusion_metrics}}(y_test, y_pred)
disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=iris.target_names)
from sklearn.metrics import {{classification_report|ClassificationReport|classification_report_|classifier_report}}
report = classification_report(y_test, y_pred, target_names=iris.target_names)
print(report)
from sklearn.metrics import mean_squared_error
true_values = [2.5, 3.7, 1.8, 4.0, 5.2]
predicted_values = [2.1, 3.9, 1.7, 3.8, 5.0]
mse = {{mean_squared_error|MeanSquaredError|mean_square_error|mean_squared_error_}}(true_values, predicted_values)
from sklearn.metrics import {{r2_score|R2_score|r_squared|r2_score_}}
r2 = r2_score(true_values, predicted_values)
print('R-squared (R2) Score: ', round(r2,{{2|0|1|3}}))''',
    ),
]

TOPICS = [
    ("M4 get_dummies", [M4], r"get_dummies\("),
    ("M4 binning", [M4], r"(?:KBinsDiscretizer|(?:pd|pandas)\.(?:cut|qcut)|(?:np|numpy)\.digitize)\("),
    ("M4 scaling", [M4], r"(?:StandardScaler|MinMaxScaler|RobustScaler|MaxAbsScaler|Normalizer|scale)\("),
    ("M4 polynomial features", [M4], r"PolynomialFeatures\("),
    ("M3 association-rule algorithms", NOTEBOOKS[3:] + [
        FINALS + "M3S1 - Understanding Unsupervised Learning.pdf", FINALS + "K-means notes.pdf",
    ], r"(?:apriori|fpgrowth|fp_growth|association_rules)\("),
    ("M1/M2 1:14 slicing (quiz-only)", NOTEBOOKS[:2] + [BLOCKS], r"\[:,1:14\]"),
    ("M1/M2 seaborn iris loader (quiz-only)", NOTEBOOKS[:2] + [BLOCKS], r"load_dataset\(['\"]iris['\"]\)"),
    ("M5 precision", [METRICS], r"precision_score\("),
    ("M5 recall", [METRICS], r"recall_score\("),
    ("M5 confusion matrix", [METRICS], r"confusion_matrix\("),
    ("M5 classification report", [METRICS], r"classification_report\("),
    ("M5 R2", [METRICS], r"r2_score\("),
    ("M5 MSE", [METRICS], r"mean_squared_error\("),
]


def normalize(text):
    # OCR of the slide screenshots drops underscores and curls quotes, so ignore both.
    text = text.replace("\u2019", "'").replace("\u2018", "'")
    return re.sub(r"[\s_]+", "", text)


def answer_key(solution):
    keys = {}
    for entry in solution["answer"].splitlines():
        match = re.fullmatch(r"____\((\d+)\): (.+)", entry)
        if not match or match[1] in keys:
            raise ValueError(f"Invalid or duplicate key: {entry}")
        keys[match[1]] = match[2]
    return keys


def card_question(section, number):
    exercise, solution = section["worked_examples"]
    key = answer_key(solution)
    context = [
        BLANK.sub(lambda match: match[0] if match[1] == number else key[match[1]], line)
        for line in exercise["steps"]
    ]
    return f"{section['heading']}, blank ({number}). Supply the exact module code:\n" + "\n".join(context)


def make_section(heading, sources, summary, template):
    answers = []

    def replace(match):
        options = match[1].split("|")
        if len(options) != 4 or len(set(options)) != 4:
            raise ValueError(f"Invalid choices: {match[0]}")
        answers.append(options)
        return f"____({len(answers)})"

    lines = CHOICE.sub(replace, template).splitlines()
    key = {str(i): choices[0] for i, choices in enumerate(answers, 1)}
    section = {
        "heading": heading,
        "summary": "Sources: " + "; ".join(sources) + ". " + summary,
        "key_terms": [], "properties": [], "memory_aids": [], "comparisons": [],
        "worked_examples": [
            {"problem": "Fill each blank with the exact module code.", "steps": lines,
             "answer": "Try the entire snippet before opening the full answer key."},
            {"problem": "Full answer key and completed snippet",
             "steps": [BLANK.sub(lambda match: key[match[1]], line) for line in lines],
             "answer": "\n".join(f"____({number}): {answer}" for number, answer in key.items())},
        ],
        "common_mistakes": MISTAKES[heading[8]] + [CAPITALS],
        "source_refs": sources,
    }
    return section, answers


def make_cards(section, answers):
    cards = []
    for i, options in enumerate(answers, 1):
        offset = (i + ord(section["heading"][8])) % 4
        cards.append({
            "type": "multiple_choice",
            "question": card_question(section, str(i)),
            "correct_answer": options[0],
            "options": json.dumps(options[offset:] + options[:offset]),
            "times_missed": 0,
        })
    return cards


def build_payload(omitted):
    sections, cards = [], []
    for snippet in SNIPPETS:
        section, answers = make_section(*snippet)
        sections.append(section)
        cards.extend(make_cards(section, answers))
    return {
        "notes": [{
            "title": TITLE, "subject": SUBJECT, "module_ids": [],
            "content": {
                "sections": sections, "formula_sheet": [], "self_check": [],
                "cram_sheet": [{"topic": "Source coverage", "remember": topic} for topic in omitted],
            },
        }],
        "decks": [{
            "name": TITLE, "subject": SUBJECT,
            "modules_included": "Finals code: M1, M2, M2S3, M3 and M5",
            "cards": cards,
        }],
    }


def python_sources():
    sources = {}
    for name in NOTEBOOKS:
        notebook = json.loads((ML / name).read_text(encoding="utf-8"))
        sources[name] = [
            "".join(cell["source"]) for cell in notebook["cells"] if cell["cell_type"] == "code"
        ]
    for name in [BLOCKS, QUIZZES]:
        tree = ast.parse((ML / name).read_text(encoding="utf-8"))
        sources[name] = []
        for node in tree.body:
            if not isinstance(node, ast.Assign):
                continue
            names = [target.id for target in node.targets if isinstance(target, ast.Name)]
            allowed = {"NOTEBOOK", "SLIDES", "IMPORT_ROWS"} if name == BLOCKS else {"SA1", "SA3"}
            if not allowed.intersection(names):
                continue
            for row in ast.literal_eval(node.value):
                # Only taught code columns or correct quiz answers, never distractors.
                sources[name].append(row[1])
    return sources


def tesseract_path():
    executable = shutil.which("tesseract")
    if not executable:
        executable = str(Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Tesseract-OCR/tesseract.exe")
    if not Path(executable).is_file():
        raise ValueError(
            "Source verification needs Tesseract for PDF screenshots. Install Tesseract-OCR "
            "or add it to PATH on this computer. No payload was written; coverage is unverified."
        )
    return executable


def screenshot_images(data):
    with fitz.open(stream=data) as image:
        pixels = image[0].get_pixmap(matrix=fitz.Matrix(3, 3), colorspace=fitz.csGRAY)
    table = bytes(255 if value > 200 else 0 for value in range(256))
    binary = fitz.Pixmap(fitz.csGRAY, pixels.width, pixels.height, pixels.samples.translate(table), False)
    pixels.gamma_with(0.5)
    return pixels.tobytes("png"), binary.tobytes("png")


def pdf_images(path):
    texts, images, seen = [], [], set()
    with fitz.open(path) as document:
        for page in document:
            texts.append(page.get_text())
            images.append((page.get_pixmap(matrix=fitz.Matrix(2, 2), colorspace=fitz.csGRAY).tobytes("png"), 3))
            for image in page.get_images(full=True):
                xref = image[0]
                if xref in seen:
                    continue
                seen.add(xref)
                rects = page.get_image_rects(xref)
                if rects and max(rect.get_area() for rect in rects) < page.rect.get_area() * 0.9:
                    # Full-slide images were scanned above; crop smaller screenshots to preserve code.
                    images.extend((png, 6) for png in screenshot_images(document.extract_image(xref)["image"]))
        print(f"Scanned {path.name}: {len(document)} pages (text and OCR)")
    return texts, images


def ocr_text(executable, image):
    png, mode = image
    command = [executable, "stdin", "stdout", "--psm", str(mode)]
    if mode == 6:
        alphabet = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 _.,=:()[]{}'\"#%+-*/\\"
        command += ["-c", "tessedit_char_whitelist=" + alphabet]
    result = subprocess.run(command, input=png, capture_output=True)
    if result.returncode:
        raise ValueError("PDF OCR failed: " + result.stderr.decode("utf-8", errors="replace").strip())
    return result.stdout.decode("utf-8")


def read_sources():
    executable = tesseract_path()
    sources = python_sources()
    pdfs = sorted((ML / FINALS).glob("*.pdf"))
    pdfs += sorted((ML / FINALS / "M2S3 drive notes").glob("*.pdf"))
    images, locations = {}, {}
    for path in pdfs:
        name = path.relative_to(ML).as_posix()
        sources[name], rasters = pdf_images(path)
        locations[name] = []
        for raster in rasters:
            key = (hashlib.sha256(raster[0]).digest(), raster[1])
            images[key] = raster
            locations[name].append(key)
    # Identical screenshots recur in the main slides and submodule PDFs.
    with ThreadPoolExecutor(max_workers=6) as pool:
        texts = dict(zip(images, pool.map(lambda image: ocr_text(executable, image), images.values())))
    for name, keys in locations.items():
        sources[name].extend(texts[key] for key in keys)
    return sources


def omitted_topics(sources):
    practiced = normalize("\n".join(CHOICE.sub(lambda match: match[1].split("|")[0], row[3]) for row in SNIPPETS))
    omitted = []
    for topic, names, pattern in TOPICS:
        hits = sum(
            len(re.findall(pattern, normalize(text), re.IGNORECASE))
            for name in names for text in sources[name]
        )
        if hits == 0:
            omitted.append(f"{topic}: no module code (0 hits across text and complete PDF OCR scan).")
        elif not re.search(pattern, practiced, re.IGNORECASE):
            raise ValueError(f"{topic}: found module code but no practice; include it before exporting.")
    return omitted


def check_section(section):
    exercise, solution = section["worked_examples"]
    lines, keys = exercise["steps"], answer_key(solution)
    blanks = [number for line in lines for number in BLANK.findall(line)]
    expected = [str(i) for i in range(1, len(blanks) + 1)]
    if blanks != expected or set(blanks) != set(keys) or not 8 <= len(blanks) <= 15:
        raise ValueError(f"Blank/key mismatch: {section['heading']}")
    filled = [BLANK.sub(lambda match: keys[match[1]], line) for line in lines]
    if filled != solution["steps"] or any("____" in line for line in filled):
        raise ValueError(f"Completed snippet disagrees with key: {section['heading']}")
    if not 15 <= len(filled) <= 35:
        raise ValueError(f"Expected 15 to 35 lines: {section['heading']}")
    compile("\n".join(filled), section["heading"], "exec")
    print(f"{section['heading']}: {len(lines)} lines, {len(blanks)} blanks")
    return filled


def check_snippets(sections, sources):
    if not 3 <= len(sections) <= 5:
        raise ValueError("Expected 3 to 5 snippets")
    missing = []
    for section in sections:
        filled = check_section(section)
        source_lines = {
            normalize(line)
            for name in section["source_refs"] for text in sources[name] for line in text.splitlines()
        }
        for number, line in enumerate(filled, 1):
            wanted = normalize(line)
            # Accept a complete source line or its code before an inline comment.
            if wanted not in source_lines and not any(text.startswith(wanted + "#") for text in source_lines):
                missing.append((section["heading"], number, line))
    if missing:
        for heading, number, line in missing:
            print(f"LINE NOT FOUND: {heading}, line {number}: {line}")
        raise ValueError(f"{len(missing)} code lines not found in cited sources")


def check_deck(cards, sections):
    expected = {
        card_question(section, number): answer
        for section in sections for number, answer in answer_key(section["worked_examples"][1]).items()
    }
    if not 30 <= len(cards) <= 50:
        raise ValueError("Expected 30 to 50 cards")
    questions = set()
    for card in cards:
        options = json.loads(card["options"])
        if not isinstance(options, list) or not all(isinstance(option, str) for option in options):
            raise ValueError(f"Options must be a JSON array of strings: {card['question']}")
        if len(options) != 4 or len(set(options)) != 4 or options.count(card["correct_answer"]) != 1:
            raise ValueError(f"Invalid options: {card['question']}")
        if card["question"] in questions or expected.get(card["question"]) != card["correct_answer"]:
            raise ValueError(f"Duplicate question or wrong snippet answer: {card['question']}")
        if card["type"] != "multiple_choice" or card["times_missed"] != 0:
            raise ValueError("Invalid card type or times_missed")
        questions.add(card["question"])
    if questions != set(expected):
        raise ValueError("Each snippet blank must have exactly one card")
    print(f"Deck: {len(cards)} cards")


def check_payload(payload, sources):
    note, = payload["notes"]
    deck, = payload["decks"]
    if note["title"] != TITLE or deck["name"] != TITLE:
        raise ValueError("Unexpected note/deck title")
    if note["subject"] != SUBJECT or deck["subject"] != SUBJECT or note["module_ids"] != []:
        raise ValueError("Unexpected subject or module_ids")
    NoteContent.model_validate(note["content"])
    text = json.dumps(payload, ensure_ascii=False)
    if "\u2014" in text or re.search(r"\b(?:AI|assistants?|co[ -]?authors?)\b", text, re.IGNORECASE):
        raise ValueError("Payload contains forbidden punctuation or attribution")
    sections = note["content"]["sections"]
    check_snippets(sections, sources)
    check_deck(deck["cards"], sections)
    print("NoteContent, source lines, blank keys, deck and text checks passed.")


def main():
    try:
        sources = read_sources()
        omitted = omitted_topics(sources)
        payload = build_payload(omitted)
        encoded = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
        check_payload(json.loads(encoded), sources)
        for topic in omitted:
            print("Omitted:", topic)
        OUTPUT.write_text(encoded, encoding="utf-8")
        print("Wrote", OUTPUT.relative_to(ML.parent))
    except (ValueError, OSError) as error:
        print(f"ERROR: {error}\nPayload was not written.", file=sys.stderr)
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
