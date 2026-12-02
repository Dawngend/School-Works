# ML Finals Code Fill-ins (Quick Set, Dec 2)

Every line is copied from the class code: M1_DataPreprocessing.ipynb, M2.ipynb (via ml_code_blocks.py), class.ipynb and K-means2.ipynb. M4 and M5 PDFs not checked for code yet in this quick set.

## Snippet A: M1 Preprocessing and M2 KNN / Linear Models

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.____(1) import SimpleImputer
df_missing = pd.read_csv('diabetes_NaN_age 3.csv')
df_method2 = df_missing.copy()
imputer_mean = ____(2)(strategy='____(3)', missing_values=np.____(4))
df_method2['Age'] = imputer_mean.____(5)(df_method2[['Age']]).ravel()
from sklearn.____(6) import StandardScaler
scaler = StandardScaler()
numeric_cols = df.select_dtypes(include='number').columns
df[numeric_cols] = scaler.fit_transform(df[numeric_cols])
from sklearn.datasets import ____(7)
iris_dataset = load_iris()
from sklearn.____(8) import train_test_split
X_train, X_test, y_train, y_test = train_test_split(
    iris_dataset['data'], iris_dataset['target'], random_state=0)
from sklearn.____(9) import KNeighborsClassifier
knn = KNeighborsClassifier(____(10)=3)
knn.____(11)(X_train, y_train)
prediction = knn.____(12)(X_test)
print("Test set score: {:.2f}".format(knn.____(13)(X_test, y_test)))
from sklearn.____(14) import LinearRegression
X, y = mglearn.datasets.make_wave(n_samples=60)
X_train, X_test, y_train, y_test = train_test_split(X, y, random_state=42)
lr = LinearRegression().fit(X_train, y_train)
print("lr.coef_: {}".format(lr.____(15)))
print("lr.intercept_: {}".format(lr.____(16)))
from sklearn.linear_model import ____(17)
ridge = Ridge().fit(X_train, y_train)
lasso001 = Lasso(____(18)=0.01, max_iter=100000).fit(X_train, y_train)
```

Key: 1 impute, 2 SimpleImputer, 3 mean, 4 nan, 5 fit_transform, 6 preprocessing, 7 load_iris, 8 model_selection, 9 neighbors, 10 n_neighbors, 11 fit, 12 predict, 13 score, 14 linear_model, 15 coef_, 16 intercept_, 17 Ridge, 18 alpha

## Snippet B: Random Forest, GridSearchCV, Boosting, SVM (class.ipynb, heart_v2)

```python
import pandas as pd, numpy as np
from sklearn.metrics import ____(1)
df = pd.read_csv('heart_v2.csv')
X = df.____(2)('heart disease',axis=____(3))
y = df['heart disease']
from sklearn.model_selection import train_test_split
X_train, X_test, y_train, y_test = train_test_split(X, y, ____(4)=0.7, random_state=42)
from sklearn.____(5) import RandomForestClassifier
classifier_rf = RandomForestClassifier(random_state=42, ____(6)=-1, max_depth=5,
                                       ____(7)=100, ____(8)=True)
classifier_rf.fit(X_train, y_train)
classifier_rf.____(9)
rf = RandomForestClassifier(random_state=42, n_jobs=-1)
params = {
    'max_depth': [2,3,5,10,20],
    'min_samples_leaf': [5,10,20,50,100,200],
    'n_estimators': [10,25,30,50,100,200]
}
from sklearn.model_selection import ____(10)
grid_search = GridSearchCV(estimator=rf,
                           ____(11)=params,
                           cv = 4,
                           n_jobs=-1, verbose=1, scoring="____(12)")
grid_search.fit(X_train, y_train)
grid_search.____(13)
rf_best = grid_search.____(14)
rf_best.____(15)
predictions = classifier_rf.predict(X_test)
accuracy = accuracy_score(y_test, predictions)
from sklearn.ensemble import ____(16)
gbrt = GradientBoostingClassifier(random_state=0, ____(17)=0.01)
from sklearn.____(18) import SVC
svm = SVC(____(19)='rbf', C=10, gamma=0.1).fit(X, y)
```

Key: 1 accuracy_score, 2 drop, 3 1, 4 train_size, 5 ensemble, 6 n_jobs, 7 n_estimators, 8 oob_score, 9 oob_score_, 10 GridSearchCV, 11 param_grid, 12 accuracy, 13 best_score_, 14 best_estimator_, 15 feature_importances_, 16 GradientBoostingClassifier, 17 learning_rate, 18 svm, 19 kernel

## Snippet C: K-means (K-means2.ipynb)

```python
from sklearn.____(1) import KMeans
from sklearn.datasets import ____(2)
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
    model = KMeans(
        ____(3)=k,
        tol=1e-2,
        random_state=42,
        n_init=5
    )
    model.fit(X)
    inertias.append(model.____(4))
plt.plot(k_values, inertias, marker="o")
plt.title("____(5) Method for Choosing k")
kmeans = KMeans(
    n_clusters=3,
    ____(6)=1e-4,
    ____(7)=300,
    random_state=42,
    ____(8)=10
)
kmeans.fit(X)
print("Centroids:\n", kmeans.____(9))
print("Cluster labels:\n", kmeans.____(10))
print("Iterations used:", kmeans.____(11))
from sklearn.metrics import ____(12)
for k in range(2, 11):
    model = KMeans(n_clusters=k, random_state=42, n_init=10)
    labels = model.____(13)(X)
    scores[k] = silhouette_score(X, labels)
best_k = max(scores, key=scores.get)
```

Key: 1 cluster, 2 make_blobs, 3 n_clusters, 4 inertia_, 5 Elbow, 6 tol, 7 max_iter, 8 n_init, 9 cluster_centers_, 10 labels_, 11 n_iter_, 12 silhouette_score, 13 fit_predict
