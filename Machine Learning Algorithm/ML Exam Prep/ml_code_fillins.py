"""Build and check source-only CS0075 code practice.

Run with Python; requires PyMuPDF, Pillow, Tesseract, and the local AndyHub API.
PDF screenshots are OCRed in memory. No model training or dataset downloads run.
"""

import ast
import io
import json
import os
from pathlib import Path
import re
import shutil
import string
import subprocess
import sys

import fitz
from PIL import Image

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
SUBJECT = "Machine Learning Algorithm"
TITLE = "ML Finals Code Fill-ins"
BLANK = re.compile(r"____\((\d+)\)")
CHOICE = re.compile(r"\{\{(.*?)\}\}")

MISTAKES = [
    "SA1: df_array[:,1:14] selects 13 columns, not 14; the upper slice bound is excluded.",
    "SA1: coef_ stores feature weights; intercept_ stores the offset. Keep the trailing underscore.",
    "SA1 keyed isna() wrong for its missing-value question: reproduce isnull().sum() for that item. Both pandas methods detect missing values.",
    "SA1: models such as LinearRegression, Ridge and Lasso come from sklearn.linear_model; r2_score and mean_squared_error come from sklearn.metrics.",
    "SA1: the KNN parameter is n_neighbors, not k or neighbors.",
    "SA3: oob_score=True enables the estimate; oob_score_ reads the fitted estimate.",
    'SA1: the seaborn loader is sns.load_dataset("iris"), not sns.load or sns.load_data.',
    "Past fill-in instructions ask for answers typed in CAPITAL LETTERS. That is an exam-entry convention only: Python code and the exact keys here retain their source casing.",
]

# {{correct|wrong|wrong|wrong}} marks one exam blank and its four choices.
SNIPPETS = [
    (
        "Snippet A: M1/M2 preprocessing and regression",
        ["M1_DataPreprocessing.ipynb", BLOCKS, QUIZZES],
        "Copy the M1 imputation/scaling sequence, then the M2 wave-data regression sequences. "
        "The wave datasets deliberately replace the preprocessing data; these are separate taught examples, not a claim that diabetes data becomes wave data.",
        r'''import numpy as np
import pandas as pd
from sklearn.impute import {{SimpleImputer|MeanImputer|StandardScaler|simpleimputer}}
df = pd.read_csv('diabetes_NaN_age 3.csv')
missing_values_summary = df.isnull().sum()
imputer_mean = SimpleImputer(strategy='mean', missing_values=np.nan)
df['Age'] = imputer_mean.fit_transform(df[['Age']]).ravel()
from sklearn.preprocessing import StandardScaler
scaler = StandardScaler()
numeric_cols = df.select_dtypes(include='number').columns
df[numeric_cols] = scaler.{{fit_transform|FitTransform|fit|predict}}(df[numeric_cols])
import mglearn
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsRegressor
X, y = mglearn.datasets.make_wave(n_samples=40)
X_train, X_test, y_train, y_test = train_test_split(X, y, random_state=0)
reg = KNeighborsRegressor({{n_neighbors|neighbors|k_neighbor|k}}=3)
reg.fit(X_train, y_train)
print("Test set R^2: {:.2f}".format(reg.score(X_test, y_test)))
from sklearn.{{linear_model|metrics|model_selection|preprocessing}} import LinearRegression
X, y = mglearn.datasets.make_wave(n_samples=60)
X_train, X_test, y_train, y_test = train_test_split(X, y, random_state=42)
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
        "Use the class heart-data split, followed by the taught import/create/fit/evaluate sequences. "
        "Tree and SVC lines are reused from the permitted ml_code_blocks.py; boosting lines come from the learning-rate PDF.",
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
svc = {{SVC|SVR|LinearSVC|svc}}()
svc.fit(X_train, y_train)
min_on_training = X_train.min(axis=0)
range_on_training = (X_train - min_on_training).max(axis=0)
X_train_scaled = (X_train - min_on_training) / range_on_training
X_test_scaled = (X_test - min_on_training) / range_on_training
svc = SVC(C=1000)
svc.fit(X_train_scaled, y_train)''',
    ),
    (
        "Snippet C: M3 K-means and the elbow loop",
        ["K-means2.ipynb", "k-means4.ipynb"],
        "Generate blobs, fit every candidate k, plot inertia, then fit the selected three-cluster model and inspect its outputs. "
        "The one-line blob generation is from k-means4.ipynb; the elbow and final model are from K-means2.ipynb.",
        r'''from sklearn.{{cluster|clusters|neighbors|decomposition}} import KMeans
from sklearn.datasets import make_blobs
import matplotlib.pyplot as plt
X, y = make_blobs(random_state=1)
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
plt.figure(figsize=(8, 5))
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
        "Snippet D: M5 KFold, StratifiedKFold and ShuffleSplit",
        [TUNING, "class.ipynb", BLOCKS],
        "The M5S1 PDF has code screenshots on pages 26, 29 and 33. Compare the same iris data with ordinary and stratified folds; "
        "then use the taught logistic-regression fit and ShuffleSplit sequence. Print each score array before replacing it.",
        r'''from sklearn import datasets
from sklearn.model_selection import {{KFold|Kfold|StratifiedKFold|ShuffleSplit}}, cross_val_score
from sklearn.ensemble import RandomForestClassifier
iris = datasets.load_iris()
X = iris.data
y = iris.target
model = RandomForestClassifier(random_state=42)
kf = KFold({{n_splits|n_split|cv|n_folds}}=5, shuffle=True, random_state=42)
scores = {{cross_val_score|cross_validate_score|cross_val_scores|Cross_val_score}}(model, X, y, cv=kf, scoring='accuracy')
print("Cross-validation scores:\n{}".format(scores))
from sklearn.model_selection import {{StratifiedKFold|StratifiedKfold|KFold|StratifiedShuffleSplit}}, cross_val_score
skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
scores = cross_val_score(model, X, y, {{cv|CV|n_splits|scoring}}=skf, scoring='accuracy')
print("Cross-validation scores:\n{}".format(scores))
from sklearn.model_selection import train_test_split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42)
from sklearn.linear_model import LogisticRegression
logreg = LogisticRegression().fit(X_train, y_train)
from sklearn.model_selection import {{ShuffleSplit|ShuffledSplit|Shuffle_Split|KFold}}
shuffle_split = ShuffleSplit(test_size=.5, train_size=.5, {{n_splits|n_iter|n_folds|cv}}=10)
scores = cross_val_score(logreg, iris.data, iris.target, cv={{shuffle_split|skf|kf|ShuffleSplit}})
print("Cross-validation scores:\n{}".format(scores))''',
    ),
    (
        "Snippet E: M5 grid search and test accuracy",
        [TUNING, "class.ipynb"],
        "The iris setup and best-parameter/test evaluation lines are from M5S1 page 13. "
        "The forest grid definition and four-fold search are from class.ipynb. Fit the search before inspecting fitted attributes, "
        "then evaluate its best estimator on the held-out test set.",
        r'''from sklearn import datasets
iris = datasets.load_iris()
X = iris.data
y = iris.target
from sklearn.model_selection import train_test_split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42)
from sklearn.ensemble import RandomForestClassifier
rf = RandomForestClassifier(random_state=42, n_jobs=-1)
params = {
    'max_depth': [2,3,5,10,20],
    'min_samples_leaf': [5,10,20,50,100,200],
    '{{n_estimators|max_estimators|n_estimator|estimators_}}': [10,25,30,50,100,200]
}
from sklearn.model_selection import {{GridSearchCV|GridSearchCv|RandomizedSearchCV|GridSearch}}
grid_search = GridSearchCV({{estimator|model|classifier|estimator_}}=rf,
                           {{param_grid|params|parameter_grid|grid_params}}=params,
                           cv = 4,
                           n_jobs=-1, verbose=1, {{scoring|score|metric|accuracy_score}}="accuracy")   #verbose parameter controls the level of detail
grid_search.fit(X_train, y_train)
grid_search.{{best_score_|best_score|score_|oob_score_}}
print(f'Best Parameters: {grid_search.{{best_params_|best_params|params_|best_parameters_}}}')
best_model = grid_search.{{best_estimator_|best_estimator|estimator_|best_model_}}
test_predictions = best_model.predict(X_test)
from sklearn.metrics import accuracy_score
test_accuracy = accuracy_score(y_test, test_predictions)
print(f'Test Accuracy: {test_accuracy * 100:.2f}%')''',
    ),
]

NO_CODE = [
    "M4 get_dummies, binning, scaling and polynomial features: no module code in the supplied M4 PDF (scaling is practiced using M1 code instead).",
    "M3 association-rule algorithms: no module code in the supplied M3 materials.",
]


def normalize(text):
    return re.sub(r"\s+", "", text)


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
    filled = [BLANK.sub(lambda match: key[match[1]], line) for line in lines]
    section = {
        "heading": heading,
        "summary": "Sources: " + "; ".join(sources) + ". " + summary,
        "key_terms": [],
        "properties": [],
        "worked_examples": [
            {
                "problem": "Fill each numbered blank with the exact code used in the module.",
                "steps": lines,
                "answer": "Try the entire snippet before opening the full answer key.",
            },
            {
                "problem": "Full answer key and completed snippet",
                "steps": filled,
                "answer": "\n".join(f"____({number}): {answer}" for number, answer in key.items()),
            },
        ],
        "common_mistakes": MISTAKES,
        "source_refs": sources,
        "memory_aids": [],
        "comparisons": [],
    }
    cards = []
    for i, options in enumerate(answers, 1):
        marker = f"____({i})"
        line = next(line for line in lines if marker in line)
        # Rotate deterministically so the correct choice is not always first.
        offset = (i + ord(heading[8])) % 4
        choices = options[offset:] + options[:offset]
        cards.append({
            "type": "multiple_choice",
            "question": f"{heading}, blank ({i}). Supply the exact module code:\n{line}",
            "correct_answer": options[0],
            "options": json.dumps(choices),
            "times_missed": 0,
        })
    return section, cards


def build_payload():
    sections = []
    cards = []
    for snippet in SNIPPETS:
        section, new_cards = make_section(*snippet)
        sections.append(section)
        cards.extend(new_cards)
    return {
        "notes": [{
            "title": TITLE,
            "subject": SUBJECT,
            "module_ids": [],
            "content": {
                "sections": sections,
                "formula_sheet": [],
                "self_check": [],
                "cram_sheet": [{"topic": "Source coverage", "remember": topic} for topic in NO_CODE],
            },
        }],
        "decks": [{
            "name": TITLE,
            "subject": SUBJECT,
            "modules_included": "Finals code: M1, M2, M2S3, M3 and M5; M4 has no module code",
            "cards": cards,
        }],
    }


def read_sources():
    notebooks = [
        "M1_DataPreprocessing.ipynb", "M2.ipynb", "class.ipynb",
        "K-means1.ipynb", "K-means2.ipynb", "k-means3.ipynb", "k-means4.ipynb",
    ]
    sources = {}
    for name in notebooks:
        notebook = json.loads((ML / name).read_text(encoding="utf-8"))
        sources[name] = "\n".join(
            "".join(cell["source"]) for cell in notebook["cells"] if cell["cell_type"] == "code"
        )
    pdfs = sorted((ML / FINALS).glob("*.pdf"))
    pdfs += sorted((ML / FINALS / "M2S3 drive notes").glob("*.pdf"))
    for path in pdfs:
        with fitz.open(path) as document:
            sources[path.relative_to(ML).as_posix()] = "\n".join(page.get_text() for page in document)
    for name in [BLOCKS, QUIZZES]:
        tree = ast.parse((ML / name).read_text(encoding="utf-8"))
        sources[name] = "\n".join(
            node.value for node in ast.walk(tree) if isinstance(node, ast.Constant) and isinstance(node.value, str)
        )
    return sources


def screenshot_text(name, pages):
    executable = shutil.which("tesseract")
    if not executable:
        executable = str(Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Tesseract-OCR" / "tesseract.exe")
    if not Path(executable).is_file():
        raise RuntimeError("Tesseract is required to verify the M5 code screenshots; install it or put it on PATH.")
    alphabet = string.ascii_letters + string.digits + "_.,=:()[]{}'\"#%+-*/\\"
    texts = []
    with fitz.open(ML / name) as document:
        for number in pages:
            page = document[number - 1]
            for image in page.get_images(full=True):
                rects = page.get_image_rects(image[0])
                if not rects or rects[0].get_area() > page.rect.get_area() * 0.9:
                    continue  # The repeated full-slide background has no code.
                with Image.open(io.BytesIO(document.extract_image(image[0])["image"])) as original:
                    gray = original.convert("L")
                    for scale, threshold in [(2, 160), (3, 200), (4, 240), (3, 120)]:
                        pixels = gray.resize((gray.width * scale, gray.height * scale))
                        pixels = pixels.point(lambda value: 255 if value > threshold else 0)
                        buffer = io.BytesIO()
                        pixels.save(buffer, format="PNG")
                        result = subprocess.run(
                            [executable, "stdin", "stdout", "--psm", "6", "-c", "tessedit_char_whitelist=" + alphabet],
                            input=buffer.getvalue(), capture_output=True, check=True,
                        )
                        texts.append(result.stdout.decode("utf-8"))
    return "\n".join(texts)


def check_snippets(sections, sources):
    if not 3 <= len(sections) <= 5:
        raise ValueError("Expected 3 to 5 snippets")
    missing = []
    for section in sections:
        exercise, solution = section["worked_examples"]
        lines = exercise["steps"]
        keys = {}
        for entry in solution["answer"].splitlines():
            match = re.fullmatch(r"____\((\d+)\): (.+)", entry)
            if not match or match[1] in keys:
                raise ValueError(f"Invalid or duplicate key: {entry}")
            keys[match[1]] = match[2]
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
        texts = [normalize(sources[name]) for name in section["source_refs"]]
        for i, line in enumerate(filled, 1):
            if not any(normalize(line) in text for text in texts):
                missing.append((section["heading"], i, line))
        print(f"{section['heading']}: {len(lines)} lines, {len(blanks)} blanks")
    if missing:
        for heading, number, line in missing:
            print(f"LINE NOT FOUND: {heading}, line {number}: {line}")
        raise ValueError(f"{len(missing)} code lines not found in cited sources")


def check_deck(cards, sections):
    expected = {}
    for section in sections:
        exercise, solution = section["worked_examples"]
        keys = dict(re.findall(r"____\((\d+)\): ([^\n]+)", solution["answer"]))
        for line in exercise["steps"]:
            for number in BLANK.findall(line):
                question = f"{section['heading']}, blank ({number}). Supply the exact module code:\n{line}"
                expected[question] = keys[number]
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


def check_payload(payload):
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
    sources = read_sources()
    sources[TUNING] += "\n" + screenshot_text(TUNING, [13, 26, 29, 33])
    sections = note["content"]["sections"]
    check_snippets(sections, sources)
    check_deck(deck["cards"], sections)
    for topic in NO_CODE:
        print("Omitted:", topic)
    print("NoteContent, source lines, blank keys, deck and text checks passed.")


def main():
    payload = build_payload()
    OUTPUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    check_payload(json.loads(OUTPUT.read_text(encoding="utf-8")))
    print("Wrote", OUTPUT.relative_to(ML.parent))


if __name__ == "__main__":
    main()
