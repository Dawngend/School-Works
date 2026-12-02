# ML Finals Code Fill-ins

Same content as the AndyHub note, with real code formatting. Code is from the module only.

## Snippet A: M1/M2 preprocessing and regression

Sources: M1_DataPreprocessing.ipynb; ML Exam Prep/ml_code_blocks.py; ML Exam Prep/ml_past_quizzes.py. Independent M1 preprocessing warm-up, then one wave-data regression split shared by KNN and the linear models. The permitted code blocks supply the taught regression sequences; the correct SA1 answer supplies isnull().sum().

```python
import numpy as np
import pandas as pd
from sklearn.impute import ____(1)
df = pd.read_csv('diabetes_NaN_age 3.csv')
missing_values_summary = df.____(2)().sum()
imputer_mean = SimpleImputer(strategy='mean', missing_values=np.nan)
df['Age'] = imputer_mean.fit_transform(df[['Age']]).ravel()
from sklearn.preprocessing import StandardScaler
scaler = StandardScaler()
numeric_cols = df.select_dtypes(include='number').columns
df[numeric_cols] = scaler.____(3)(df[numeric_cols])
import mglearn
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsRegressor
X, y = mglearn.datasets.make_wave(n_samples=60)
X_train, X_test, y_train, y_test = train_test_split(X, y, random_state=0)
reg = KNeighborsRegressor(____(4)=3)
reg.fit(X_train, y_train)
print("Test set R^2: {:.2f}".format(reg.score(X_test, y_test)))
from sklearn.____(5) import LinearRegression
lr = LinearRegression().fit(X_train, y_train)
print("lr.coef_: {}".format(lr.____(6)))
print("lr.intercept_: {}".format(lr.____(7)))
print("Training set score: {:.2f}".format(lr.score(X_train, y_train)))
print("Test set score: {:.2f}".format(lr.score(X_test, y_test)))
from sklearn.linear_model import Ridge
ridge = ____(8)().fit(X_train, y_train)
print("Test set score: {:.2f}".format(ridge.score(X_test, y_test)))
from sklearn.linear_model import Lasso
lasso = ____(9)().fit(X_train, y_train)
lasso001 = Lasso(alpha=0.01, max_iter=100000).fit(X_train, y_train)
```

<details><summary>Answer key</summary>

```text
____(1): SimpleImputer
____(2): isnull
____(3): fit_transform
____(4): n_neighbors
____(5): linear_model
____(6): coef_
____(7): intercept_
____(8): Ridge
____(9): Lasso
```

</details>

**Traps:**

- SA1: coef_ stores feature weights; intercept_ stores the offset. Keep the trailing underscore.
- SA1 keyed isna() wrong: use isnull().sum() for its missing-value question.
- SA1: LinearRegression, Ridge and Lasso come from sklearn.linear_model.
- SA1: the KNN parameter is n_neighbors, not k or neighbors.
- Fill-in answers must be typed in CAPITAL LETTERS.

## Snippet B: M2S3 tree, forest, boosting and SVC

Sources: class.ipynb; ML Exam Prep/ml_code_blocks.py; ML Exam Prep/sources/finals/M2S3 drive notes/GB Machines - learning_rate.pdf. Use the class heart-data split for each classifier, with scaling before SVC fitting. Tree/SVC sequences come from the permitted code blocks; boosting comes from the learning-rate PDF.

```python
import pandas as pd, numpy as np
df = pd.read_csv('heart_v2.csv')  # Load the dataset
X = df.drop('heart disease',axis=1)
y = df['heart disease']
from sklearn.model_selection import train_test_split
X_train, X_test, y_train, y_test = train_test_split(X, y, train_size=0.7, random_state=42)
from sklearn.tree import ____(1)
tree = DecisionTreeClassifier(max_depth=4, random_state=0)
tree.fit(X_train, y_train)
print("Accuracy on test set: {:.3f}".format(tree.score(X_test, y_test)))
from sklearn.____(2) import RandomForestClassifier
classifier_rf = RandomForestClassifier(random_state=42, n_jobs=-1, max_depth=5,
                                       n_estimators=100, ____(3)=True)
classifier_rf.fit(X_train, y_train)
print("Training Accuracy:", classifier_rf.score(X_train, y_train))
classifier_rf.____(4)
predictions = classifier_rf.predict(X_test)
from sklearn.metrics import accuracy_score
accuracy = accuracy_score(y_test, predictions)
print(f'Accuracy: {accuracy * 100:.2f}%')
from sklearn.ensemble import ____(5)
clf = GradientBoostingClassifier(____(6)=0.1, n_estimators=100, random_state=42)
clf.fit(X_train, y_train)
predictions = clf.____(7)(X_test)
accuracy = accuracy_score(y_test, predictions)
print(f'Accuracy with learning_rate=0.1: {accuracy * 100:.2f}%')
from sklearn.svm import SVC
min_on_training = X_train.min(axis=0)
range_on_training = (X_train - min_on_training).max(axis=0)
X_train_scaled = (X_train - min_on_training) / range_on_training
X_test_scaled = (X_test - min_on_training) / range_on_training
svc = ____(8)(C=1000)
svc.fit(X_train_scaled, y_train)
```

<details><summary>Answer key</summary>

```text
____(1): DecisionTreeClassifier
____(2): ensemble
____(3): oob_score
____(4): oob_score_
____(5): GradientBoostingClassifier
____(6): learning_rate
____(7): predict
____(8): SVC
```

</details>

**Traps:**

- SA3: oob_score=True enables the estimate; oob_score_ reads the fitted estimate.
- Fill-in answers must be typed in CAPITAL LETTERS.

## Snippet C: M3 K-means and the elbow loop

Sources: K-means2.ipynb. Follow K-means2.ipynb in cell order: generate blobs, collect and plot inertia, then fit and inspect the chosen model.

```python
from sklearn.____(1) import KMeans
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
    model = ____(2)(
        ____(3)=k,
        tol=1e-2,
        random_state=42,
        n_init=5
    )
    model.fit(X)
    inertias.append(model.____(4))
plt.plot(k_values, inertias, marker="o")
plt.show()
kmeans = KMeans(
    n_clusters=3,
    ____(5)=1e-4,
    max_iter=300,
    random_state=42,
    ____(6)=10
)
kmeans.fit(X)
print("Centroids:\n", kmeans.____(7))
print("Cluster labels:\n", kmeans.____(8))
print("Iterations used:", kmeans.n_iter_)
print("Inertia:", kmeans.inertia_)
```

<details><summary>Answer key</summary>

```text
____(1): cluster
____(2): KMeans
____(3): n_clusters
____(4): inertia_
____(5): tol
____(6): n_init
____(7): cluster_centers_
____(8): labels_
```

</details>

**Traps:**

- Fill-in answers must be typed in CAPITAL LETTERS.

## Snippet D: M5 cross-validation and grid search

Sources: ML Exam Prep/sources/finals/M5S1 - Model Tuning.pdf; class.ipynb; ML Exam Prep/ml_code_blocks.py. Compare KFold, StratifiedKFold and ShuffleSplit on iris, then fit the class notebook's forest grid on the same split. PDF screenshot pages are discovered during the complete scan, not selected by page number.

```python
from sklearn import datasets
from sklearn.model_selection import ____(1), cross_val_score
from sklearn.ensemble import RandomForestClassifier
iris = datasets.load_iris()
X = iris.data
y = iris.target
model = RandomForestClassifier(random_state=42)
kf = KFold(____(2)=5, shuffle=True, random_state=42)
scores = ____(3)(model, X, y, cv=kf, scoring='accuracy')
from sklearn.model_selection import ____(4), cross_val_score
skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
scores = cross_val_score(model, X, y, ____(5)=skf, scoring='accuracy')
from sklearn.model_selection import train_test_split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42)
from sklearn.linear_model import LogisticRegression
logreg = LogisticRegression().fit(X_train, y_train)
from sklearn.model_selection import ____(6)
shuffle_split = ShuffleSplit(test_size=.5, train_size=.5, ____(7)=10)
scores = cross_val_score(logreg, iris.data, iris.target, cv=____(8))
print("Cross-validation scores:\n{}".format(scores))
rf = RandomForestClassifier(random_state=42, n_jobs=-1)
params = {
    'max_depth': [2,3,5,10,20],
    'min_samples_leaf': [5,10,20,50,100,200],
    'n_estimators': [10,25,30,50,100,200]
}
from sklearn.model_selection import ____(9)
grid_search = GridSearchCV(estimator=rf,
                           ____(10)=params,
                           cv = 4,
                           n_jobs=-1, verbose=1, ____(11)="accuracy")   #verbose parameter controls the level of detail
grid_search.fit(X_train, y_train)
grid_search.____(12)
print(f'Best Parameters: {grid_search.best_params_}')
```

<details><summary>Answer key</summary>

```text
____(1): KFold
____(2): n_splits
____(3): cross_val_score
____(4): StratifiedKFold
____(5): cv
____(6): ShuffleSplit
____(7): n_splits
____(8): shuffle_split
____(9): GridSearchCV
____(10): param_grid
____(11): scoring
____(12): best_score_
```

</details>

**Traps:**

- Fill-in answers must be typed in CAPITAL LETTERS.

## Snippet E: M5 classification and regression metrics

Sources: ML Exam Prep/sources/finals/M5S1 - Model Tuning.pdf; ML Exam Prep/sources/finals/M5S2 - Evaluation Metrics.pdf; class.ipynb; ML Exam Prep/sources/finals/M2S3 drive notes/GB Machines - learning_rate.pdf. Use the taught iris split and forest, then compute precision/recall, a confusion matrix and a classification report. The final fixed true/predicted arrays are the PDF's separate regression-metrics example, not iris predictions.

```python
from sklearn import datasets
iris = datasets.load_iris()
X = iris.data
y = iris.target
from sklearn.model_selection import train_test_split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42)
from sklearn.ensemble import RandomForestClassifier
model = RandomForestClassifier(random_state=42)
model.fit(X_train, y_train)
predictions = model.predict(X_test)
from sklearn.____(1) import precision_score, recall_score, f1_score
precision = ____(2)(y_test, predictions, average='macro')
y_pred = model.predict(X_test)
recall = ____(3)(y_test, y_pred)
from sklearn.metrics import confusion_matrix, ConfusionMatrixDisplay
cm = ____(4)(y_test, y_pred)
disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=iris.target_names)
from sklearn.metrics import ____(5)
report = classification_report(y_test, y_pred, target_names=iris.target_names)
print(report)
from sklearn.metrics import mean_squared_error
true_values = [2.5, 3.7, 1.8, 4.0, 5.2]
predicted_values = [2.1, 3.9, 1.7, 3.8, 5.0]
mse = ____(6)(true_values, predicted_values)
from sklearn.metrics import ____(7)
r2 = r2_score(true_values, predicted_values)
print('R-squared (R2) Score: ', round(r2,____(8)))
```

<details><summary>Answer key</summary>

```text
____(1): metrics
____(2): precision_score
____(3): recall_score
____(4): confusion_matrix
____(5): classification_report
____(6): mean_squared_error
____(7): r2_score
____(8): 2
```

</details>

**Traps:**

- SA1: r2_score and mean_squared_error come from sklearn.metrics, not sklearn.linear_model.
- Fill-in answers must be typed in CAPITAL LETTERS.
