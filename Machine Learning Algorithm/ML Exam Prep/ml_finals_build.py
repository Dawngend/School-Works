"""Builds the CS0075 ML finals reviewer (AndyHub note, Word, PDF) and the 200-card finals deck, then checks them.

Run: python ml_finals_build.py   (rebuilds everything, exits non-zero if any check fails)
"""
import sys

sys.dont_write_bytecode = True

import json
import math
import os
import random
import re
from collections import Counter
from xml.sax.saxutils import escape

import fitz
from docx import Document
from docx.oxml.ns import qn
from docx.shared import Pt
from docx.table import Table as DocxTable
from docx.text.paragraph import Paragraph as DocxParagraph
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

HERE = os.path.dirname(os.path.abspath(__file__))
SUBJECT_DIR = os.path.dirname(HERE)
ROOT = os.path.dirname(SUBJECT_DIR)
sys.path.insert(0, HERE)
sys.path.insert(0, r"D:\Personal Projects\All In One Reviewer")

from andyhub_api.schemas import NoteContent
from ml_past_quizzes import SA1, SA3, build_deck
from notes_lib import Notes

TITLE = "ML Finals Reviewer"
SUBTITLE = "CS0075 Machine Learning Algorithms Final Exam | Wednesday, December 2, 3 PM | Canvas | M1 to M5"
SUBJECT = "Machine Learning Algorithm"
DECK_NAME = "ML Finals Flashcards"
MODULES = "Finals: M1 to M5"
PAYLOAD = os.path.join(ROOT, "AndyHub Export", "payload_ml_finals.json")
DOCX = os.path.join(SUBJECT_DIR, "PAMESA - ML Finals Reviewer.docx")
PDF = os.path.splitext(DOCX)[0] + ".pdf"
EM_DASH = "\u2014"

REF_M1 = ["ml_past_quizzes.py (real SA1 items)", "andyhub_ml_notes.json", "M1-MAIN-1.pdf", "M2 - Supervised Learning - Main.pdf"]
REF_M2S3 = ["ml_past_quizzes.py (real SA3 items)", "M2S3 drive notes/Decision Tree - notes.pdf", "M2S3 drive notes/Decision Tree.pdf",
            "M2S3 drive notes/Entropy vs Log_loss.pdf", "M2S3 drive notes/Ensemble of Trees - Notes.pdf",
            "M2S3 drive notes/RANDOM FOREST -oob_score.pdf", "M2S3 drive notes/Gradient Boosting.pdf",
            "M2S3 drive notes/GB Machines - learning_rate.pdf", "M2S3 drive notes/Gradient Boosting Model - Prediction.pdf",
            "M2S3 drive notes/Support Vector Machine - Notes.pdf"]
REF_M3 = ["M3S1 - Understanding Unsupervised Learning.pdf"]
REF_KMEANS = ["K-means notes.pdf", "K-means1.ipynb to k-means4.ipynb (class notebooks)"]
REF_APRIORI = ["videos/guVvtZ7ZClw.txt (Edureka: Apriori Algorithm Explained)",
               "videos/rI_T8BVMwPI.txt (Market Basket Analysis Using Apriori in Python)",
               "M3S1 - Understanding Unsupervised Learning.pdf"]
REF_M4 = ["M4 - Representing Data and Engineering Features - Main.pdf"]
REF_M4_READING = ["developers.google.com/machine-learning/crash-course/categorical-data",
                  "ibm.com/think/topics/feature-engineering",
                  "towardsdatascience.com: 3 Key Encoding Techniques for Machine Learning"]
REF_M5S1 = ["M5 - Model Evaluation Improvement - Main.pdf", "M5S1 - Model Tuning.pdf"]
REF_M5S2 = ["M5 - Model Evaluation Improvement - Main.pdf", "M5S2 - Evaluation Metrics.pdf"]

# ---------------------------------------------------------------- new flashcards
# (topic, question, correct answer, wrong choices). Topic stays here; the payload has no topic field.
NEW_CARDS = [
    # M3: unsupervised learning
    ("M3", "Unsupervised learning operates without labeled data.", "True", ["False"]),
    ("M3", "Which of the following is listed in the slides as an application of unsupervised learning?",
     "Genetics", ["Spam filtering with labeled emails", "House price prediction from labeled sales", "Loan approval with known past defaults"]),
    ("M3", "A model is shown images labeled 'dogs' and 'cars', then asked what a new image is. This is an example of:",
     "Supervised learning", ["Unsupervised learning", "Association", "Dimensionality reduction"]),
    ("M3", "This type of unsupervised learning classifies objects into clusters on the basis of similarities.",
     "Clustering", ["Association", "Dimensionality Reduction", "Classification"]),
    ("M3", "This type of unsupervised learning is used to find the relationships between variables in a large database and determines the set of items that occur together.",
     "Association", ["Clustering", "Dimensionality Reduction", "Regression"]),
    ("M3", "A typical example of an Association rule is:",
     "Market Basket Analysis", ["Customer Segmentation", "Principal Component Analysis", "Anomaly Detection"]),
    ("M3", "In the slides, dimensionality reduction uses which two algorithms to reduce the number of data inputs?",
     "PCA and SVD", ["K-Means and Apriori", "ID3 and CART", "Eclat and FP-Growth"]),
    ("M3", "What is the full form of PCA?",
     "Principal Component Analysis", ["Principal Cluster Analysis", "Primary Component Analysis", "Partial Component Analysis"]),
    ("M3", "Which algorithm is listed under Association (Data Mining) in the unsupervised learning algorithms chart?",
     "FP-Growth Algorithm", ["Fuzzy C-Means", "Hierarchical", "Kernel Principal Component Analysis"]),
    ("M3", "Which is a disadvantage of unsupervised learning?",
     "The result might be less accurate because the algorithm does not know the exact output in advance",
     ["It requires every training example to be labeled", "Unlabeled data is harder to get than labeled data",
      "It cannot organize large datasets into clusters"]),
    # M3: K-means
    ("M3", "In KMeans(n_clusters=3, tol=1e-4, max_iter=300, random_state=42, n_init=10), what does n_clusters=3 do?",
     "Tells K-means to divide the data into 3 groups",
     ["Runs K-means 3 times with different centroids", "Stops K-means after 3 iterations", "Keeps the 3 closest points to each centroid"]),
    ("M3", "This K-means hyperparameter forces the algorithm to stop after that many update cycles even if it has not converged.",
     "max_iter", ["tol", "n_init", "n_clusters"]),
    ("M3", "Increasing tol from 1e-4 to 1e-2 may make K-means:",
     "Stop sooner", ["Take more iterations", "Use more clusters", "Ignore max_iter"]),
    ("M3", "What does n_init=10 do in KMeans?",
     "Runs K-means 10 times with different initial centroids and keeps the run with the lowest inertia",
     ["Limits each run to 10 iterations", "Divides the data into 10 clusters", "Fixes the random starting conditions to 10"]),
    ("M3", "In the K-means notes, what is the default value of max_iter?", "300", ["100", "10", "1000"]),
    ("M3", "After kmeans.fit(X), which attribute contains each data point's cluster number?",
     "kmeans.labels_", ["kmeans.cluster_centers_", "kmeans.inertia_", "kmeans.n_iter_"]),
    ("M3", "Which code will display the final centroid coordinates of a fitted K-means model?",
     "print(kmeans.cluster_centers_)", ["print(kmeans.centroids_)", "print(kmeans.cluster_centers)", "print(kmeans.labels_)"]),
    ("M3", "Inertia is a hyperparameter of K-means.", "False", ["True"]),
    ("M3", "Inertia in K-means measures:",
     "The total squared distance from every data point to the centroid of its assigned cluster",
     ["The distance between the two farthest centroids", "The number of iterations used before convergence",
      "The percentage of points that changed cluster"]),
    ("M3", "In the elbow method, which k do you choose?",
     "The k where adding more clusters no longer produces a large drop in inertia",
     ["The k with the highest inertia", "The k where inertia reaches exactly 0", "The largest k tested"]),
    ("M3", "In practice, the most common rule for when K-means stops is:",
     "When updating the centroids no longer changes which cluster each data point belongs to",
     ["When inertia reaches 0", "When every cluster has the same number of points", "When all n_init runs are used up"]),
    ("M3", "Using Euclidean distance, how far is point (4, 3) from centroid (1, 1)?", "3.61", ["5.00", "2.24", "13.00"]),
    ("M3", "A cluster contains the points (1, 1) and (2, 1). Where does K-means move its centroid in the update step?",
     "(1.5, 1)", ["(1, 1)", "(3, 2)", "(1.5, 1.5)"]),
    ("M3", "Cluster 1 has centroid (1.5, 1) with points (1, 1) and (2, 1). Cluster 2 has centroid (4.5, 3.5) with points (4, 3) and (5, 4). What is the inertia?",
     "1.5", ["1.0", "3.0", "0.5"]),
    # M3: association rules and Apriori
    ("M3", "The Apriori algorithm is based on the concept that a subset of a frequent itemset must also be a frequent itemset.", "True", ["False"]),
    ("M3", "In Apriori, a frequent itemset is an itemset whose support value is:",
     "Greater than or equal to the minimum support threshold", ["Lower than the minimum confidence", "Equal to the lift", "Greater than 1"]),
    ("M3", "In the association rule A → B (if A then B), A is called the:", "Antecedent", ["Consequent", "Itemset", "Lift"]),
    ("M3", "Which formula gives the confidence of the rule A → B?",
     "Support(A and B) / Support(A)",
     ["Support(A and B) / Support(B)", "Support(A and B) / (Support(A) × Support(B))", "Support(A) / Support(B)"]),
    ("M3", "A lift value less than 1 indicates that the two items are:",
     "Negatively correlated", ["Positively correlated", "Independent of each other", "A frequent itemset"]),
    ("M3", "Transactions: T1 {1, 3, 4}, T2 {2, 3, 5}, T3 {1, 2, 3, 5}, T4 {2, 5}, T5 {1, 3, 5}. With a minimum support count of 2, which single item is eliminated in the first Apriori step?",
     "Item 4", ["Item 1", "Item 2", "Item 5"]),
    ("M3", "Using T1 {1, 3, 4}, T2 {2, 3, 5}, T3 {1, 2, 3, 5}, T4 {2, 5}, T5 {1, 3, 5}, what is the confidence of the rule {1, 3} → 5?",
     "66.67%", ["50%", "100%", "40%"]),
    ("M3", "With a minimum support count of 2, which two 3-itemsets are frequent in T1 {1, 3, 4}, T2 {2, 3, 5}, T3 {1, 2, 3, 5}, T4 {2, 5}, T5 {1, 3, 5}?",
     "{1, 3, 5} and {2, 3, 5}", ["{1, 2, 3} and {1, 2, 5}", "{1, 3, 5} and {1, 2, 5}", "{1, 2, 3} and {2, 3, 5}"]),
    ("M3", "Transactions: T1 {A, B, C}, T2 {A, C, D}, T3 {B, C, D}, T4 {A, D, E}, T5 {B, C, E}. What is the lift of the rule A → D?",
     "1.11", ["0.40", "0.67", "0.83"]),
    ("M3", "Which code imports the Apriori functions used in the market basket videos?",
     "from mlxtend.frequent_patterns import apriori, association_rules",
     ["from sklearn.cluster import apriori, association_rules", "from mlxtend.apriori import frequent_patterns, association_rules",
      "from pandas import apriori, association_rules"]),
    ("M3", "Which code finds the itemsets that have at least 5 percent support?",
     "frequent_items = apriori(df, min_support=0.05, use_colnames=True)",
     ["frequent_items = apriori(df, min_support=5, use_colnames=True)", "frequent_items = association_rules(df, min_support=0.05)",
      "frequent_items = apriori(df, min_threshold=0.05, use_colnames=True)"]),
    ("M3", "Which code builds association rules from frequent_items that have a lift of at least 1?",
     'rules = association_rules(frequent_items, metric="lift", min_threshold=1)',
     ['rules = association_rules(frequent_items, metric="lift", min_support=1)',
      'rules = apriori(frequent_items, metric="lift", min_threshold=1)', "rules = association_rules(frequent_items, lift=1)"]),
    ("M3", "In the retail market basket video, bread → butter has a lift of 2.4. What does this mean?",
     "Customers who bought bread buy butter 2.4 times as often as customers overall",
     ["A customer who bought bread is 2.4 times more likely to buy butter than a customer who did not buy bread",
      "2.4 percent of all transactions contain bread and butter", "Bread appears in 2.4 times more transactions than butter"]),
    ("M3", "A limitation of Market Basket Analysis is that it:",
     "Cannot identify causality or the reasons behind the relationships",
     ["Can only be used in retail stores", "Requires labeled training data", "Works best with very few products and transactions"]),
    # M4: features, labels, data types
    ("M4", "A feature in machine learning refers to an individual ________ property or characteristic of a phenomenon being observed.",
     "measurable", ["predicted", "dependent", "labeled"]),
    ("M4", "Features are also known as:",
     "Independent variables, predictors, or attributes",
     ["Dependent variables, outcomes, or targets", "Labels, classes, or answers", "Observations, records, or rows"]),
    ("M4", "This feature engineering technique can involve dimensionality reduction, which reduces the number of features while preserving the most important information.",
     "Feature Extraction", ["Feature Selection", "Feature Creation", "Feature Scaling"]),
    ("M4", "Each feature should ideally be ________ of the others, providing unique information to the model.",
     "independent", ["dependent", "a copy", "the label"]),
    ("M4", "A table has the columns size, edge, and color, and the model predicts color. In this table, color is the:",
     "Label", ["Feature", "Observation", "Dimension"]),
    ("M4", "True numerical data is data that can be meaningfully:",
     "Multiplied", ["Sorted alphabetically", "Grouped into a fixed set of values", "Used only as a label"]),
    ("M4", "Postal codes are integers. How should a postal code feature be represented?",
     "As categorical data", ["As numerical data", "As a continuous label"]),
    # M4: feature engineering
    ("M4", "Feature engineering is the pre-processing step of machine learning used to transform ________ into features.",
     "raw data", ["predictions", "labels", "trained models"]),
    ("M4", "In the feature engineering diagram, which step sits between Raw Data and Features?",
     "Clean and transform", ["Select and merge", "Modeling", "Insights"]),
    ("M4", "This feature engineering technique standardizes the range of numerical features so that no single feature dominates the analysis.",
     "Feature Scaling", ["Feature Encoding", "Feature Creation", "Feature Selection"]),
    ("M4", "Feature encoding converts categorical features into numerical values. Which two common techniques do the slides name?",
     "One-hot encoding and label encoding", ["Binning and scaling", "PCA and SVD", "Imputation and normalization"]),
    ("M4", "Deriving new features from existing ones by combining or transforming them is called:",
     "Feature Creation", ["Feature Selection", "Feature Extraction", "Data Cleaning"]),
    ("M4", "Which feature engineering technique reduces model complexity by eliminating irrelevant or redundant features?",
     "Feature Selection", ["Feature Creation", "Feature Encoding", "Feature Scaling"]),
    ("M4", "Which benefit of feature engineering means well-chosen features make a model easier to understand?",
     "Interpretability", ["Computational efficiency", "Generalization", "Model performance"]),
    # M4: encoding
    ("M4", "Which pandas code creates dummy (indicator) variables, one 0 or 1 column per category?",
     "pd.get_dummies(df)", ["pd.dummies(df)", "pd.get_dummy(df)", "df.one_hot()"]),
    ("M4", "Which code imports the scikit-learn one-hot encoder?",
     "from sklearn.preprocessing import OneHotEncoder",
     ["from sklearn.metrics import OneHotEncoder", "from sklearn.preprocessing import OneHotEncoding", "from sklearn.encoders import OneHotEncoder"]),
    ("M4", "A car_color feature has 8 possible colors. How many columns does one-hot encoding create for it?", "8", ["1", "3", "16"]),
    ("M4", "Which encoding suits the ordered categories kindergarten, elementary school, middle school, high school, college?",
     "Ordinal encoding", ["One-hot encoding", "Binning", "Feature crossing"]),
    ("M4", "What is the main risk of label encoding a category without order, such as favorite subject?",
     "It introduces an order where none exists", ["It creates too many columns", "It turns numbers into text", "It deletes the categorical feature"]),
    ("M4", "Which code drops one category column to avoid perfect multicollinearity in linear regression?",
     'OneHotEncoder(drop="first")', ["OneHotEncoder(drop=True)", 'OneHotEncoder(sparse_output="first")', 'LabelEncoder(drop="first")']),
    # M4: binning, interactions, polynomials, scaling
    ("M4", "This technique transforms continuous numerical values into categorical features, for example ages grouped into 18-25 and 25-30.",
     "Binning", ["One-hot encoding", "Scaling", "Imputation"]),
    ("M4", "Crossing a 100-element sparse feature with a 200-element sparse feature creates a feature cross with how many elements?",
     "20,000", ["300", "200", "100"]),
    ("M4", "Polynomial transforms typically combine ________ data, while feature crosses combine categorical data.",
     "numerical", ["categorical", "text", "labeled"]),
    ("M4", "Using min-max scaling, what is the scaled value of x = 30 if the feature minimum is 10 and the maximum is 60?",
     "0.4", ["0.5", "0.6", "30"]),
    ("M4", "Using z-score scaling (StandardScaler), what is the scaled value of x = 70 if the mean is 50 and the standard deviation is 10?",
     "2.0", ["0.2", "20", "1.4"]),
    # M5: evaluation and tuning
    ("M5", "Which type of evaluation puts your ML models in production or in a KPI dashboard?",
     "Online Evaluation", ["Offline Evaluation", "Cross-Validation", "Hold-out Validation"]),
    ("M5", "These are settings that control the learning process of the model.", "Hyperparameters", ["Parameters", "Features", "Labels"]),
    ("M5", "This hyperparameter optimization technique defines a grid of possible values and evaluates the model's performance for each combination.",
     "Grid Search", ["Random Search", "Manual Search", "Bayesian Optimization"]),
    ("M5", "param_grid = {'n_estimators': [50, 100, 200], 'max_depth': [None, 10, 20, 30], 'min_samples_split': [2, 5, 10]}. How many hyperparameter combinations does grid search evaluate?",
     "36", ["10", "9", "180"]),
    ("M5", "After grid_search.fit(X_train, y_train), which code shows the best hyperparameter combination?",
     "grid_search.best_params_", ["grid_search.best_score_", "grid_search.best_estimator_", "grid_search.params_"]),
    ("M5", "Which code imports the class used for random search?",
     "from sklearn.model_selection import RandomizedSearchCV",
     ["from sklearn.model_selection import RandomSearchCV", "from sklearn.metrics import RandomizedSearchCV", "from sklearn.ensemble import RandomizedSearchCV"]),
    ("M5", "The slides say Bayesian optimization, unlike grid search or random search, must be computed sequentially. Why?",
     "Each next combination depends on the earlier results",
     ["It must test every combination in the grid", "It samples combinations completely at random", "It cannot use cross-validation"]),
    # M5: splitting and cross-validation
    ("M5", "Iris (150 samples) is split with test_size=0.2, then the remaining training data is split again with test_size=0.25. How many samples are in the validation set?",
     "30", ["24", "40", "96"]),
    ("M5", "In 5-fold cross-validation, how many folds are used for training in each round?", "4", ["5", "1", "10"]),
    ("M5", "This cross-validation technique ensures that each fold maintains the same class distribution as the entire dataset.",
     "Stratified cross-validation", ["Leave-one-out cross-validation", "Shuffle-split cross-validation", "Hold-out validation"]),
    ("M5", "LOOCV uses as many folds as there are data points. How many times is the model trained on the 150-sample Iris dataset?",
     "150", ["149", "5", "1"]),
    ("M5", "Which code performs 5-fold cross-validation on model?",
     "kf = KFold(n_splits=5, shuffle=True, random_state=42)\nscores = cross_val_score(model, X, y, cv=kf, scoring='accuracy')",
     ["kf = KFold(n_folds=5, shuffle=True, random_state=42)\nscores = cross_val_score(model, X, y, cv=kf, scoring='accuracy')",
      "kf = KFold(n_splits=5, shuffle=True, random_state=42)\nscores = cross_val_score(model, X, y, kf=5, scoring='accuracy')",
      "kf = KFold(n_splits=5, shuffle=True, random_state=42)\nscores = cross_validate_score(model, X, y, cv=kf, scoring='accuracy')"]),
    # M5: classification metrics
    ("M5", "In a confusion matrix, a False Positive is also called a:", "Type I error", ["Type II error", "True Negative", "Specificity error"]),
    ("M5", "It is recommended not to use the Accuracy measure when:",
     "The target variable majorly belongs to one class",
     ["The classes are approximately balanced", "The model is a random forest", "The test set has more than 100 rows"]),
    ("M5", "A confusion matrix has TP = 5600, FP = 600, FN = 500, and TN = 3300. What is the precision?", "0.90", ["0.92", "0.89", "0.85"]),
    ("M5", "With TP = 5600, FP = 600, FN = 500 and TN = 3300, what is the recall?", "0.92", ["0.90", "0.89", "0.15"]),
    ("M5", "Precision is 0.5 and recall is 1.0. What is the F1-score?", "0.67", ["0.75", "0.50", "1.00"]),
    ("M5", "The precision and recall trade-off is managed by adjusting the classifier's:",
     "Decision threshold", ["Number of folds", "Learning rate", "Random state"]),
    ("M5", "From the slide code, y_true = [0, 0, 1, 1, 0, 1, 0, 0, 1, 0] and y_pred = [0, 0, 1, 0, 0, 1, 0, 1, 1, 0]. What is the specificity?",
     "0.83", ["0.75", "0.80", "0.60"]),
    ("M5", "The user_data code printed the confusion matrix [[65 3]\n [4 28]]. How many correct predictions are there?", "93", ["92", "7", "100"]),
    ("M5", "On the ROC curve, which rate is plotted on the x-axis?",
     "False Positive Rate", ["True Positive Rate", "Precision", "Specificity"]),
    ("M5", "An AUC of 0.5 means the model is:",
     "No better than random guessing", ["A perfect classifier", "Worse than random guessing", "Correct on exactly half of the positives only"]),
    ("M5", "Which code from the slides gives the positive-class probabilities passed to roc_auc_score?",
     "y_probs = model.predict_proba(X_test)[:, 1]",
     ["y_probs = model.predict(X_test)[:, 1]", "y_probs = model.predict_proba(X_test)[:, 0]", "y_probs = model.score(X_test)[:, 1]"]),
    # M5: regression metrics
    ("M5", "true_values = [2.5, 3.7, 1.8, 4.0, 5.2] and predicted_values = [2.1, 3.9, 1.7, 3.8, 5.0]. What is the Mean Absolute Error?",
     "0.22", ["0.06", "0.24", "1.10"]),
    ("M5", "The RMSE slide says RMSE is also known as Coefficient of Determination. Which metric is actually the Coefficient of Determination?",
     "R2 Score", ["RMSE", "MSE", "MAE"]),
    ("M5", "Which code computes the RMSE of true_prices and predicted_prices?",
     "rmse = np.sqrt(mean_squared_error(true_prices, predicted_prices))",
     ["rmse = mean_squared_error(np.sqrt(true_prices), predicted_prices)", "rmse = np.sqrt(mean_absolute_error(true_prices, predicted_prices))",
      "rmse = root_mean_squared(true_prices, predicted_prices)"]),
    ("M5", "An R2 score of 0.75 means:",
     "75% of the variance is explained by the model and 25% is unexplained",
     ["The model is correct on 75% of the rows", "The mean absolute error is 0.25", "The model is 25% worse than predicting the mean"]),
    # Gap: M2S3 and M1 facts the real quizzes did not ask
    ("Gap", "The ID3 algorithm was developed by:", "Ross Quinlan", ["Leo Breiman", "Gordon Kass", "Jerome Friedman"]),
    ("Gap", "C4.5, the successor of ID3, uses which metric instead of information gain?",
     "Gain ratio", ["Gini impurity", "Chi-square test", "Mean squared error"]),
    ("Gap", "What is the full form of CHAID?",
     "Chi-square Automatic Interaction Detection",
     ["Chi-square Automatic Iterative Dichotomiser", "Classification Hierarchical Automatic Interaction Detection", "Chi-square Adaptive Interaction Decision"]),
    ("Gap", "For regression, the CART algorithm chooses the split with the lowest weighted:",
     "Mean squared error", ["Gini impurity", "Entropy", "Chi-square value"]),
    ("Gap", "In Random Forest bootstrap sampling, about what percentage of the training samples are NOT selected for a particular tree (the out-of-bag samples)?",
     "37%", ["63%", "50%", "10%"]),
    ("Gap", "Why is Gini slightly faster than entropy?",
     "Gini does not require logarithmic calculations",
     ["Gini only works on two classes", "Gini uses fewer training samples", "Gini skips the weighted average of the children"]),
    ("Gap", "In a decision tree, this is the opposite of splitting: it reduces the tree to the most important nodes.",
     "Pruning", ["Bagging", "Bootstrapping", "Boosting"]),
    ("Gap", "A dataset has 9 Yes and 5 No examples. What is its entropy?", "0.94", ["1.00", "0.50", "0.36"]),
    ("Gap", "In a three-dimensional feature space, how many dimensions does the SVM hyperplane have?", "2", ["3", "1", "4"]),
    ("Gap", "Which code returns the four train_test_split outputs in the correct order?",
     "X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42)",
     ["X_train, y_train, X_test, y_test = train_test_split(X, y, test_size=0.3, random_state=42)",
      "X_test, X_train, y_test, y_train = train_test_split(X, y, test_size=0.3, random_state=42)",
      "y_train, y_test, X_train, X_test = train_test_split(X, y, test_size=0.3, random_state=42)"]),
]

TOPIC_MINIMUM = {"M3": 30, "M4": 22, "M5": 26}

# ---------------------------------------------------------------- worked-example data (recomputed in the checks)
EDUREKA_NUMBERS = [{1, 3, 4}, {2, 3, 5}, {1, 2, 3, 5}, {2, 5}, {1, 3, 5}]
EDUREKA_LETTERS = [set("ABC"), set("ACD"), set("BCD"), set("ADE"), set("BCE")]
KMEANS_POINTS = [(1, 1), (2, 1), (4, 3), (5, 4)]
KMEANS_START = [(1, 1), (5, 4)]
CONFUSION = {"tp": 5600, "fp": 600, "fn": 500, "tn": 3300}
SPEC_TRUE = [0, 0, 1, 1, 0, 1, 0, 0, 1, 0]
SPEC_PRED = [0, 0, 1, 0, 0, 1, 0, 1, 1, 0]
REG_TRUE = [2.5, 3.7, 1.8, 4.0, 5.2]
REG_PRED = [2.1, 3.9, 1.7, 3.8, 5.0]
PRICES_TRUE = [250000, 300000, 200000, 400000, 350000]
PRICES_PRED = [240000, 310000, 210000, 380000, 340000]
TENNIS_SPLITS = {  # attribute: [(yes, no) per value], Play Tennis dataset from the Decision Tree notes
    "Outlook": [(2, 3), (3, 2), (4, 0)],
    "Temperature": [(2, 2), (4, 2), (3, 1)],
    "Humidity": [(3, 4), (6, 1)],
    "Wind": [(6, 2), (3, 3)],
}
GRID = {"n_estimators": [50, 100, 200], "max_depth": [None, 10, 20, 30], "min_samples_split": [2, 5, 10]}  # slide GridSearchCV


def sec(heading, summary, refs, terms=(), facts=(), examples=(), mistakes=(), aids=(), tables=()):
    """One note section in the AndyHub layout (same keys as andyhub_ml_notes.json)."""
    return {
        "heading": heading,
        "summary": summary,
        "key_terms": [{"term": t, "definition": d} for t, d in terms],
        "properties": [{"name": n, "statement": s} for n, s in facts],
        "worked_examples": [{"problem": p, "steps": list(s), "answer": a} for p, s, a in examples],
        "common_mistakes": list(mistakes),
        "source_refs": list(refs),
        "memory_aids": [{"label": l, "text": t} for l, t in aids],
        "comparisons": [{"title": t, "columns": c, "rows": r} for t, c, r in tables],
    }


def code(text):
    """Code lines for a worked example (one line per step); blank lines dropped."""
    return [line for line in text.strip("\n").split("\n") if line.strip()]


# ---------------------------------------------------------------- note sections
SECTIONS = [
    sec("M1 and M2 Recap: What SA1 Tested",
        "SA1 (50 items) covered Module 1 and Module 2 up to linear models. Doc Fanny copies slide wording word for word, mixes "
        "true or false statements with code items, and asks full forms, parameter names and small calculations. Machine learning "
        "gives computers the ability to learn without being explicitly programmed (Arthur Samuel, 1959) and sits at the "
        "intersection of statistics, artificial intelligence and computer science. Every model in the course follows the same "
        "code pattern: import, create, fit on the training set, predict, then score on the test set.",
        REF_M1,
        terms=[("Generalization", "The model makes accurate predictions on previously unseen data."),
               ("Overfit", "The model fits too closely to the training dataset: very accurate on training, much worse on test."),
               ("Underfit", "The model does not capture the underlying relationship in the data it is trained on."),
               ("Variance", "Error from sensitivity to the noise in the training data (SA1 keyed this as 'Not in the options')."),
               ("Regularization", "Explicitly restricting a model to avoid overfitting."),
               ("OLS", "Ordinary Least Squares, the other name of linear regression (not Ordinal)."),
               ("Weight (coefficient)", "The slope parameter; stored in coef_."),
               ("Intercept (offset)", "The offset parameter; stored in intercept_.")],
        facts=[("Data types", "Continuous data is quantitative. Number of students in a class is discrete data. Letters, symbols, "
                              "words and gender are nominal data."),
               ("k-NN", "Euclidean distance is the default. k is an arbitrary number of neighbors (n_neighbors in scikit-learn). "
                        "A small k such as k=1 makes the model more complex. Classification votes; there is also a regression variant."),
               ("Model complexity", "High model complexity is overfitting; low model complexity is underfitting. The larger the "
                                    "variety of data points, the more complex a model you can use without overfitting."),
               ("Ridge and Lasso", "Ridge uses L2 and Lasso uses L1 regularization. A larger alpha gives a larger penalty."),
               ("R2", "Predicting worse than the average gives a negative R2."),
               ("SA1 code answers", "df.isnull().sum(); SimpleImputer(strategy='mean', missing_values=np.nan); "
                                    "scaler.fit_transform(column_to_scale); from sklearn.linear_model import LinearRegression; "
                                    "from sklearn.metrics import r2_score, mean_squared_error; sns.load_dataset(\"iris\").")],
        examples=[("Worked Example: Columns In A Slice",
                   ["X = df_array[:, 1:14] keeps columns 1 up to, but not including, 14.", "14 - 1 = 13 columns."],
                   "13 columns")],
        mistakes=["Supervised classification has a categorical DEPENDENT (target) variable, not independent.",
                  "The method is fit_transform, never FitTransform; fit alone does not return the scaled column.",
                  "isnull(), not is_null() or is_NaN(); SimpleImputer, not MeanImputer; np.nan, not np.null."],
        aids=[("OLS", "Ordinary Least Squares: O for Ordinary, never Ordinal."),
              ("Lasso and Ridge", "Lasso = L1 (one letter L starts Lasso); Ridge = L2.")],
        tables=[("ML Application Scenario Chart", ["Rule Complexity", "Small Problem Scale", "Large Problem Scale"],
                 [["Complex", "Manual Rules", "ML Algorithms"], ["Simple", "Simple Problem", "Rule-based Algorithms"]]),
                ("k-NN Complexity", ["Setting", "Model", "Risk"],
                 [["Small k (k = 1)", "More complex, jagged boundary", "Overfitting"],
                  ["Large k", "Simpler, smoother boundary", "Underfitting"]])]),

    sec("M2S3 Recap: Decision Trees, Ensembles and SVM",
        "SA3 (50 items) covered M2S3. A decision tree: each node represents a feature (attribute), each branch a decision (rule), "
        "each leaf an outcome. Classification trees have a categorical outcome; regression trees a continuous one. Entropy "
        "measures how mixed a node is; information gain measures how much a split reduces it. Random Forest applies bagging "
        "(bootstrap aggregation) to reduce overfitting due to high variance. Boosting trains models sequentially to reduce bias; "
        "Gradient Boosting fits each new tree to the residual errors and sums the contributions. An SVM finds the hyperplane that "
        "best separates the classes and maximizes the margin to the support vectors.",
        REF_M2S3,
        terms=[("Root node", "Topmost node; represents the entire dataset or decision."),
               ("Leaf (terminal) node", "Has no child; the end result."),
               ("Pruning", "The opposite of splitting: reduces the tree to the most important nodes."),
               ("Entropy", "Impurity of a node. 0 = pure; 1 = maximum uncertainty for two classes."),
               ("Information gain", "Entropy(Parent) - Weighted Entropy(Children); ID3 splits on the highest gain."),
               ("Gini impurity", "How mixed the classes are; 0 = perfectly pure; CART picks the lowest weighted Gini. "
                                 "A node with 5 Yes and 5 No: 1 - (0.5^2 + 0.5^2) = 0.5."),
               ("Bagging", "Bootstrap Aggregation: subsets drawn with replacement, models trained independently (parallel)."),
               ("Out-of-bag (OOB) samples", "The roughly 37% of rows not drawn for a tree; used by oob_score."),
               ("Decision stump", "Shallow tree built by AdaBoost: one decision node and two leaf nodes."),
               ("Hyperplane", "The decision boundary; it has one less dimension than the feature space."),
               ("Support vectors", "Data points closest to the hyperplane; they decide its position."),
               ("Kernel trick", "Computes in a higher-dimensional space without explicitly transforming the data.")],
        facts=[("ID3", "Iterative Dichotomiser 3, by Ross Quinlan in 1986. Uses information gain. Classification only; prone to overfitting."),
               ("C4.5", "Successor of ID3 by Quinlan. Uses the gain ratio; handles categorical and continuous data; prunes trees."),
               ("CART", "Classification and Regression Tree, by Breiman, Friedman, Olshen and Stone. Gini impurity for "
                        "classification, mean squared error for regression. Binary tree: at most two children per node."),
               ("CHAID", "Chi-square Automatic Interaction Detection, by Gordon Kass. Chi-square tests; multiway splits."),
               ("MARS", "Multivariate Adaptive Regression Splines, by Jerome Friedman. Regression with piecewise linear fits."),
               ("Entropy vs log_loss", "Entropy uses log2; log loss usually uses ln. For DecisionTreeClassifier they usually give "
                                       "the same splits. Gini is slightly faster because it needs no logarithms."),
               ("Random Forest history", "Introduced by Leo Breiman and Adele Cutler in 2001. The first random decision forest "
                                         "algorithm was created by Tin Kam Ho in 1995 using the random subspace method."),
               ("Random Forest stages", "Bootstrapping stage considers all features to create different data samples; splitting "
                                        "stage considers a random subset, often sqrt(total features) for classification."),
               ("Random Forest hyperparameters", "Predictive power: n_estimators, max_features, min_samples_leaf (the notes "
                                                 "misspell it mini_sample_leaf), criterion (gini, entropy, log_loss), "
                                                 "max_leaf_nodes. Speed: n_jobs (-1 = all processors), random_state, oob_score."),
               ("oob_score", "Set oob_score=True; read rfc.oob_score_. About 63% of rows train a tree; the other 37% are OOB."),
               ("Gradient Boosting", "Fits new models to residual errors, minimizes a loss function with gradient descent. "
                                     "learning_rate controls each tree's contribution; a smaller learning_rate needs more "
                                     "n_estimators (default 100). Too high: faster convergence but may overfit."),
               ("SVM", "Hard margin: linearly separable data, no misclassifications. Soft margin: allows some misclassifications "
                       "for better generality. C trades off margin size against classification error. kernel: 'linear', "
                       "'rbf', 'poly'. gamma: kernel coefficient for 'rbf' and 'poly'; SVC default 'scale'. Polynomial degree "
                       "is usually kept between 2 and 5.")],
        examples=[("Worked Example: Entropy And Information Gain On Play Tennis",
                   ["Root: 9 Yes, 5 No out of 14.",
                    "E(S) = -(9/14) log2(9/14) - (5/14) log2(5/14) = 0.9403 (about 0.94).",
                    "Outlook: sunny (2 Yes, 3 No) = 0.971; rain (3 Yes, 2 No) = 0.971; overcast (4 Yes, 0 No) = 0.",
                    "I(Outlook) = (5/14)(0.971) + (5/14)(0.971) + (4/14)(0) = 0.6935 (the notes write 0.693).",
                    "Gain(Outlook) = 0.9403 - 0.6935 = 0.247.",
                    "Other gains: Humidity 0.152, Wind 0.048, Temperature 0.029."],
                   "Outlook has the highest information gain (0.247), so it is the root node."),
                  ("Worked Example: Weighted MSE For A Regression Split",
                   ["Node targets: 10, 12, 14, 50, 54. Mean = 28, MSE = 387.2.",
                    "Left node 10, 12, 14: mean 12, MSE = 2.67. Right node 50, 54: mean 52, MSE = 4.",
                    "Weighted MSE = (3/5)(2.67) + (2/5)(4) = 3.2."],
                   "The split drops the error from 387.2 to a weighted MSE of 3.2, so it is a good split."),
                  ("Worked Example: Gradient Boosting Prediction",
                   ["Regression: initial prediction 70, Tree 1 +8, Tree 2 +4, Tree 3 -2.",
                    "Final = 70 + 8 + 4 - 2 = 80 (added, not averaged).",
                    "Classification (binary, log loss): the trees add to a raw score in log-odds, not to the probability.",
                    "Initial raw score = log(0.50 / (1 - 0.50)) = 0, the log-odds of the starting probability 0.50.",
                    "Raw score = 0 + 0.20 + 0.10 - 0.05 = 0.25 (each tree output is already scaled by the learning rate).",
                    "Probability = 1 / (1 + e^-0.25) = 0.56 > 0.50 threshold, so At-Risk.",
                    "Slide says 0.50 + 0.20 + 0.10 - 0.05 = 0.75 > 0.50: that adds tree outputs straight to a probability, "
                    "which is not how the model predicts. The class (At-Risk) is the same here; if the exam copies the "
                    "slide, its final score is 0.75."],
                   "Regression 80; classification raw score 0.25, probability 0.56, At-Risk. Gradient Boosting sums the "
                   "scaled tree outputs; no voting occurs.")],
        mistakes=["Gradient Boosting does not use majority voting; Random Forest votes (classification) or averages (regression).",
                  "Binary Gradient Boosting classification adds the tree outputs to the log-odds raw score, then applies the "
                  "sigmoid to get the probability; it does not add tree outputs to a probability.",
                  "The attribute is rfc.oob_score_ (trailing underscore); the constructor parameter is oob_score=True.",
                  "SA3 keyed the SVC gamma default as 'scale' in two items, and keyed a third item 'What is the default value of "
                  "gamma?' as 1/n features. Answer each the way the quiz keyed it.",
                  "Training accuracy 99% with OOB score 84% suggests overfitting; 91% with 89% suggests the model generalizes well."],
        aids=[("Tree algorithm owners", "ID3 and C4.5 = Quinlan; CART = Breiman and friends; CHAID = Kass; MARS = Friedman."),
              ("Bagging vs Boosting", "Bags sit side by side (parallel, cut variance); boosts come one after another (sequential, cut bias)."),
              ("Hyperplane size", "n features means an (n - 1)-dimensional hyperplane: a line in 2-D, a 2-dimensional plane in 3-D.")],
        tables=[("Bagging vs Boosting", ["", "Bagging", "Boosting"],
                 [["Training", "Parallel, independent models", "Sequential, each fixes the previous errors"],
                  ["Reduces", "Variance (overfitting)", "Bias"],
                  ["Data", "Bootstrap samples with replacement", "AdaBoost raises the weight of misclassified points; Gradient Boosting fits the residual errors of the previous trees"],
                  ["Combine", "Majority vote or average", "Weighted combination or sum"],
                  ["Examples", "Random Forest", "AdaBoost, Gradient Boosting, XGBoost"]]),
                ("Kernel Trick vs Kernel Method vs Kernel Function", ["Term", "Meaning"],
                 [["Kernel trick", "Works in the high-dimensional space without computing the coordinates there"],
                  ["Kernel method", "A class of algorithms that use kernels (SVM, Kernel PCA, Gaussian Processes)"],
                  ["Kernel function", "Computes the similarity between two points in the transformed space (linear, polynomial, RBF, sigmoid)"]]),
                ("Training Accuracy vs OOB Score vs Test Accuracy", ["Metric", "Data Used"],
                 [["Training accuracy", "Data used to train the trees"],
                  ["OOB score", "Samples left out during bootstrap sampling"],
                  ["Test accuracy", "Completely unseen data"]])]),

    sec("M3: Unsupervised Learning Concepts",
        "Unsupervised learning operates without labeled data. The algorithm is given unlabeled data and discovers hidden "
        "patterns, structures or relationships on its own; the training model has only input parameter values. Working: "
        "unlabeled input is fed to the model, which first interprets the raw data to find hidden patterns, then applies a "
        "suitable algorithm that divides the data objects into groups according to their similarities and differences. "
        "Example from the slides: a weather dataset grouped by temperature; you then interpret the groups yourself (for example "
        "as the four seasons).",
        REF_M3,
        terms=[("Clustering", "Classifies objects into clusters on the basis of similarities (presence or absence of commonalities)."),
               ("Dimensionality Reduction (DR)", "Reduces the number of features (dimensions) while keeping the integrity of the "
                                                 "original data; uses PCA and SVD."),
               ("Association", "Finds relationships between variables in a large database; the set of items that occur together. "
                               "Typical example: Market Basket Analysis."),
               ("PCA", "Principal Component Analysis (the slide spells it 'principle')."),
               ("SVD", "Singular Value Decomposition.")],
        facts=[("Algorithms chart", "Clustering: K-Means, Polynomial, Hierarchical, Fuzzy C-Means. Dimensionality Reduction: "
                                    "Principal Component Analysis, Kernel Principal Analysis. Association (Data Mining): "
                                    "Apriori, Eclat, FP-Growth."),
               ("Applications", "Natural Language Processing, Image and Video Analysis, Anomaly Detection, Customer "
                                "Segmentation, Recommendation Engines, Genetics."),
               ("Advantages", "Used for more complex tasks; it is easy to get unlabeled data in comparison to labeled data; "
                              "finds previously undetected patterns and features useful for categorizing data."),
               ("Disadvantages", "Intrinsically more difficult because there is no corresponding output; the result might be "
                                 "less accurate because the algorithm does not know the exact output in advance.")],
        mistakes=["Slide says 'principle component analysis': the correct name is Principal Component Analysis.",
                  "Slide chart says 'Kernel Principal Analysis': the full name is Kernel Principal Component Analysis (Kernel PCA).",
                  "The chart lists 'Polynomial' under clustering; learn it as written on the slide, but it is not a standard "
                  "clustering algorithm name like K-Means or Hierarchical."],
        aids=[("Three types", "C-D-A: Clustering groups, Dimensionality reduction shrinks, Association links."),
              ("Association algorithms", "A-E-F: Apriori, Eclat, FP-Growth.")],
        tables=[("Supervised vs Unsupervised Learning", ["", "Supervised", "Unsupervised"],
                 [["Data", "Labeled: inputs with the correct outputs", "Unlabeled: inputs only"],
                  ["Goal", "Predict a known output", "Discover hidden patterns, groups or relationships"],
                  ["Tasks", "Classification, regression", "Clustering, dimensionality reduction, association"],
                  ["Slide picture", "Images labeled dogs and cars; name the new image", "Mixed images; which one does not belong?"],
                  ["Accuracy check", "Compare with the known labels", "No corresponding output, so harder to judge"]])]),

    sec("M3: K-Means Clustering",
        "K-means divides the data into k groups (n_clusters). It places k centroids, assigns every point to its nearest "
        "centroid (Euclidean distance), moves each centroid to the mean of its assigned points, and repeats. It stops when the "
        "cluster assignments no longer change, the centroids no longer move (or move less than tol), the decrease in inertia "
        "becomes negligible, or max_iter is reached. In practice the most common rule is: stop when updating the centroids no "
        "longer changes which cluster each data point belongs to.",
        REF_KMEANS,
        terms=[("Centroid", "The center of a cluster; the mean of the points assigned to it. Read from kmeans.cluster_centers_."),
               ("Inertia", "Not a hyperparameter; an output metric: the total squared distance from every data point to the "
                           "centroid of its assigned cluster (kmeans.inertia_)."),
               ("Elbow method", "Plot inertia against k and choose the k where adding more clusters no longer produces a large "
                                "drop in inertia."),
               ("Silhouette score", "Class notebook metric for choosing k; higher (closer to 1) means better-separated clusters.")],
        facts=[("n_clusters=3", "Tells K-means to divide the data into 3 groups (k)."),
               ("tol=1e-4", "Convergence tolerance (0.0001). Increasing tol to 1e-2 may make K-means stop sooner; decreasing "
                            "it to 1e-6 requires tighter convergence and may take more iterations."),
               ("max_iter=300", "The default value. Limits each run to 300 iterations and forces K-means to stop even if it "
                                "has not converged."),
               ("random_state=42", "Fixes the random starting conditions so the result repeats; 42 is arbitrary, any fixed integer works."),
               ("n_init=10", "Runs K-means 10 times with different initial centroid positions and keeps the run with the "
                             "lowest inertia, avoiding a poor result from unlucky initial centroids."),
               ("Fitted attributes", "kmeans.labels_ = each point's cluster number; kmeans.cluster_centers_ = final centroids; "
                                     "kmeans.n_iter_ = iterations used; kmeans.inertia_ = inertia."),
               ("What changes inertia", "More clusters (n_clusters) usually lowers inertia; more n_init attempts can find a "
                                        "lower-inertia solution; max_iter and tol decide if the run converges."),
               ("Inertia range", "0 <= inertia, with no universal maximum. 0 means every point sits exactly on its centroid. "
                                 "Inertia always decreases as k increases, so never just pick the k with the lowest inertia."),
               ("Scaling", "Inertia depends on the number of points, the scale of the features (dollars vs normalized values), "
                           "n_clusters and the dataset. Compare inertia only between models trained on the same dataset with "
                           "the same feature scaling. The class wine notebook scales with StandardScaler first because "
                           "K-means uses distances.")],
        examples=[("Worked Example: One K-Means Iteration By Hand",
                   ["Points A(1, 1), B(2, 1), C(4, 3), D(5, 4); k = 2; start with C1 = (1, 1) and C2 = (5, 4).",
                    "B: distance to C1 = 1.00, to C2 = 4.24, so B joins C1.",
                    "C: distance to C1 = sqrt(3^2 + 2^2) = 3.61, to C2 = 1.41, so C joins C2.",
                    "Update: C1 = mean of A and B = (1.5, 1); C2 = mean of C and D = (4.5, 3.5).",
                    "Reassign with the new centroids: nobody changes cluster, so K-means stops.",
                    "Inertia = 0.25 + 0.25 + 0.5 + 0.5 = 1.5."],
                   "Clusters {A, B} and {C, D}, centroids (1.5, 1) and (4.5, 3.5), inertia 1.5."),
                  ("Code: K-Means Model From The Notes", code("""
from sklearn.cluster import KMeans
from sklearn.datasets import make_blobs
X, _ = make_blobs(n_samples=300, centers=3, cluster_std=1.0, random_state=42)
kmeans = KMeans(n_clusters=3, tol=1e-4, max_iter=300, random_state=42, n_init=10)
kmeans.fit(X)
print("Centroids:", kmeans.cluster_centers_)
print("Cluster labels:", kmeans.labels_)
print("Iterations used:", kmeans.n_iter_)
print("Inertia:", kmeans.inertia_)
for i, center in enumerate(kmeans.cluster_centers_):
    print(f"Cluster {i} center: {center}")
"""), "labels_ gives each point's cluster, cluster_centers_ the 3 centroids, inertia_ the tightness."),
                  ("Code: Elbow Method From The Class Notebook", code("""
inertias = []
k_values = range(1, 11)
for k in k_values:
    model = KMeans(n_clusters=k, tol=1e-2, random_state=42, n_init=5)
    model.fit(X)
    inertias.append(model.inertia_)
plt.plot(k_values, inertias, marker="o")
plt.xlabel("Number of clusters (k)")
plt.ylabel("Inertia")
"""), "Choose the k at the elbow, where the drop in inertia begins to slow significantly (around k = 3 for 3 blobs).")],
        mistakes=["Inertia is an output, not a hyperparameter; you cannot set it.",
                  "labels_ and cluster_centers_ end with an underscore because they exist only after fit.",
                  "Lower inertia means more compact clusters, but a bigger k always lowers it: use the elbow."],
        aids=[("KMeans knobs", "N-T-M-R-N: n_clusters (how many), tol (how precise), max_iter (how long), random_state (repeatable), n_init (how many restarts)."),
              ("Loop", "Assign, Average, Again: assign to nearest centroid, average to move it, again until nothing changes.")],
        tables=[("When K-Means Stops", ["Condition", "Controlled By"],
                 [["Assignments no longer change", "The algorithm itself (most common rule)"],
                  ["Centroids move less than a small tolerance", "tol"],
                  ["Decrease in inertia becomes negligible", "tol"],
                  ["Preset maximum number of iterations reached", "max_iter"]])]),

    sec("M3: Association Rules and the Apriori Algorithm",
        "Market Basket Analysis is a data mining technique that finds products frequently bought together, for example bread and "
        "butter, then eggs offered at a discount. An association rule is an if-then relationship A → B: the if part is the "
        "antecedent and the then part is the consequent. It shows co-occurrence, not causality. Three metrics measure an "
        "association: support, confidence and lift. The Apriori algorithm uses frequent itemsets to generate association rules "
        "and is based on the concept that a subset of a frequent itemset must also be a frequent itemset (the Apriori property). "
        "A frequent itemset is an itemset whose support value is greater than or equal to the minimum support threshold "
        "(the Edureka video says 'greater than', but its own example keeps {1, 5} and {2, 3} with a count equal to the minimum of 2).",
        REF_APRIORI,
        terms=[("Support", "Proportion of transactions that contain the item or itemset: frequency / total transactions."),
               ("Confidence", "How often A and B occur together given the number of times A occurs: Support(A and B) / Support(A)."),
               ("Lift", "Strength of a rule: Support(A and B) / (Support(A) × Support(B)). Greater than 1 = positively "
                        "correlated; less than 1 = negatively correlated."),
               ("Antecedent", "The if part of the rule (A in A → B)."),
               ("Consequent", "The then part of the rule (B in A → B)."),
               ("Minimum support", "Threshold that filters out itemsets bought too rarely (a count of 2 in the Edureka example)."),
               ("Pruning", "Dropping a candidate itemset when any of its subsets is not frequent."),
               ("Leverage", "Difference between how often A and B actually occur together and how often they would if independent."),
               ("Conviction", "Ratio of the expected frequency of A occurring without B to the actual frequency of A without B.")],
        facts=[("Apriori steps", "Build itemsets of size 1 and count their support; drop those below the minimum support; join "
                                 "the survivors into itemsets of size 2, count, drop; repeat with size 3 after pruning; stop when "
                                 "no candidate reaches the minimum; then generate rules s → (I - s) for each non-empty subset s "
                                 "of a frequent itemset I, keeping those with Support(I) / Support(s) >= minimum confidence."),
               ("Direction matters", "{1, 3} → 5 and 3 → {1, 5} look alike but have different confidence: it depends on what is "
                                     "left and right of the arrow."),
               ("Python library", "pandas for the data and mlxtend for apriori and association_rules "
                                  "(from mlxtend.frequent_patterns import apriori, association_rules)."),
               ("Truth table first", "Convert the raw transactions into 0 and 1 indicator columns (pd.get_dummies) before apriori; "
                                     "raw data fed directly gives errors."),
               ("Retail video results", "Bread support 0.35, fruits 0.18, juice 0.24, butter 0.24, bread and butter 0.21. "
                                        "Rule bread → butter: confidence 0.61 and lift 2.4 as printed by mlxtend; recomputing "
                                        "from the rounded supports gives 0.21 / 0.35 = 0.60 and 0.60 / 0.24 = 2.50."),
               ("Thresholds used", "Retail video: min_support=0.05, rules with lift >= 1, then strong rules with lift > 2, "
                                   "confidence > 0.6 and support > 0.2. Edureka online retail (France): min_support=0.07, "
                                   "then lift >= 6 and confidence >= 0.8."),
               ("Uses and limits", "Retail, telecommunication (calling patterns, cross-selling) and financial services "
                                   "(credit card usage). Limits: cannot identify causality, weak with few products or "
                                   "transactions, data sparsity.")],
        examples=[("Worked Example: Support, Confidence And Lift (Items A To E)",
                   ["Transactions: T1 {A, B, C}, T2 {A, C, D}, T3 {B, C, D}, T4 {A, D, E}, T5 {B, C, E}.",
                    "A → D: support 2/5 = 0.4, confidence 2/3 = 0.67, lift 0.4 / (0.6 × 0.6) = 1.11.",
                    "C → A: support 0.4, confidence 2/4 = 0.5, lift 0.4 / (0.8 × 0.6) = 0.83.",
                    "A → C: support 0.4, confidence 0.67, lift 0.83.",
                    "B, C → A: support 1/5 = 0.2, confidence 1/3 = 0.33, lift 0.56."],
                   "Only A → D has lift above 1 (1.11), so only it is a positive association."),
                  ("Worked Example: Apriori With Minimum Support Count 2",
                   ["T1 {1, 3, 4}, T2 {2, 3, 5}, T3 {1, 2, 3, 5}, T4 {2, 5}, T5 {1, 3, 5}.",
                    "C1 counts: 1 = 3, 2 = 3, 3 = 4, 4 = 1, 5 = 4. Item 4 (count 1) is eliminated, F1 = {1, 2, 3, 5}.",
                    "C2 counts: {1, 2} = 1, {1, 3} = 3, {1, 5} = 2, {2, 3} = 2, {2, 5} = 3, {3, 5} = 3. Drop {1, 2}.",
                    "C3: {1, 2, 3} and {1, 2, 5} are pruned because their subset {1, 2} is not frequent.",
                    "{1, 3, 5} = 2 and {2, 3, 5} = 2 survive. C4 {1, 2, 3, 5} has count 1, so stop.",
                    "Rules from {1, 3, 5} with minimum confidence 60%: {1, 3} → 5 = 2/3 = 66.67% selected; "
                    "{1, 5} → 3 = 2/2 = 100% selected; 3 → {1, 5} = 2/4 = 50% rejected; 5 → {1, 3} = 2/4 = 50% rejected."],
                   "Frequent itemsets {1, 3, 5} and {2, 3, 5}; rules with 50% confidence are rejected."),
                  ("Code: Market Basket Analysis In Python (Retail Video)", code("""
import pandas as pd
import mlxtend
from mlxtend.frequent_patterns import apriori, association_rules
df = pd.read_csv("retail_data.csv")
df.head()
# drop Transaction ID; stack so each product gets ONE 0/1 column wherever it was bought
basket = pd.get_dummies(df.iloc[:, 1:4].stack()).groupby(level=0).max()
frequent_items = apriori(basket, min_support=0.05, use_colnames=True)
rules = association_rules(frequent_items, metric="lift", min_threshold=1)
strong = rules[(rules["lift"] > 2) & (rules["confidence"] > 0.6) & (rules["support"] > 0.2)]
"""), "The rules table shows antecedents, consequents, support, confidence, lift, leverage and conviction.")],
        mistakes=["Confidence divides by the transactions that contain A (with or without B). The retail video says 'only A'; "
                  "that word is misleading.",
                  "Lift above 1 is what you take seriously; lift below 1 means having A does not raise the chance of B.",
                  "Lift compares Confidence(A → B) with Support(B), the chance of B among ALL customers. The retail video reads "
                  "lift 2.4 as 'John who bought bread vs Matthew who did not'; the correct reading is that bread buyers buy "
                  "butter 2.4 times as often as customers overall.",
                  "The video runs pd.get_dummies(df.iloc[:, 1:4]) directly. That makes one column per product per position "
                  "(Product 1_Bread, Product 2_Bread), so bread bought as the second item becomes a different feature. Stack "
                  "the product columns first, as in the code above, so each product has one column.",
                  "Caption fixes: 'a prairie', 'ebrary' and 'a Priory' mean Apriori; 'ml extend' means mlxtend; "
                  "'convection' means conviction; the Edureka minimum support of '0.7' is 7 percent, min_support=0.07."],
        aids=[("S-C-L", "Support = how popular; Confidence = how reliable A → B is; Lift = how much A boosts B."),
              ("Apriori property", "If a set is frequent, every piece of it is frequent. If a piece is rare, the whole set is rare, so prune it.")],
        tables=[("Association Metrics", ["Metric", "Formula", "Read It As"],
                 [["Support(A)", "Transactions with A / total transactions", "How popular A is"],
                  ["Confidence(A → B)", "Support(A and B) / Support(A)", "Of the baskets with A, how many also have B"],
                  ["Lift(A → B)", "Support(A and B) / (Support(A) × Support(B))", "> 1 positive, = 1 independent, < 1 negative"]])]),

    sec("M4: Features, Labels and Data Types",
        "Data is a key point in any machine learning technique: how you represent your features can have an enormous effect on "
        "model performance. A feature is an individual measurable property or characteristic of a phenomenon being observed. "
        "Features are the input variables the model uses to make predictions, also known as independent variables, predictors "
        "or attributes. One column of a dataset is one feature, and the more number of features are known as dimensions. "
        "Labels are the outcomes or answers the model aims to predict; in supervised learning they are provided with the "
        "training data.",
        REF_M4 + REF_M4_READING[:1] + REF_M1[1:2],
        terms=[("Feature", "Input variable: e.g. bedrooms, square footage and location for house prices; keywords, email "
                           "length and sender address for a spam classifier."),
               ("Label", "Output the model predicts. Dependent: it depends on the input features. Categorical (spam or not "
                         "spam) or numerical (price of a house)."),
               ("Dimensions", "The number of features in the dataset."),
               ("Categorical data", "Has a specific set of possible values: animal species, street names, house colors, binned numbers."),
               ("Numerical data", "Can be meaningfully multiplied: a 200 square meter house is worth roughly twice a 100 square meter one.")],
        facts=[("Characteristics of features", "Measurable (quantifiable), Independent (each gives unique information), "
                                               "Varied Types (numerical such as age and height, categorical such as gender "
                                               "and color, text such as reviews and comments)."),
               ("Characteristics of labels", "Dependent, and either categorical or numerical."),
               ("Integers can be categorical", "A postal code is an integer but should be categorical; numeric postal codes "
                                               "would make 20004 look twice as large a signal as 10002."),
               ("M1 data types", "Nominal: names without order (letters, words, gender). Ordinal: ordered categories. "
                                 "Discrete: countable (number of students). Continuous: any value on a scale (quantitative).")],
        mistakes=["Features are independent variables; labels are the dependent variable.",
                  "A number is not automatically numerical data: ask whether multiplying it means something."],
        aids=[("Feature traits", "M-I-V: Measurable, Independent, Varied."),
              ("Label traits", "Labels are the Dependent Answer: D for dependent, A for answer.")],
        tables=[("Features vs Labels (Slide Table)", ["size", "edge", "color"],
                 [["small", "dotted", "green"], ["big", "striped", "yellow"], ["medium", "normal", "green"],
                  ["Feature", "Feature", "Label"]])]),

    sec("M4: Feature Engineering Techniques and Benefits",
        "Feature engineering is the question of how to represent your data best for a particular application. It is the "
        "pre-processing step of machine learning used to transform raw data into features that can be used for creating a "
        "predictive model with machine learning or statistical modelling. It covers selecting relevant features, handling "
        "missing data, encoding the data and normalizing it. It is iterative and needs domain knowledge.",
        REF_M4 + REF_M4_READING[1:2],
        terms=[("Data Cleaning and Imputation", "Addresses missing values and inconsistencies so the training data is reliable."),
               ("Feature Scaling", "Standardizes the range of numerical features so all contribute equally and no single "
                                   "feature dominates."),
               ("Feature Encoding", "Converts categorical features (colors, names) into numerical values; common techniques "
                                    "are one-hot encoding and label encoding."),
               ("Feature Creation", "Derives new features from existing ones by combining or transforming them."),
               ("Feature Selection", "Keeps the most relevant features, removing irrelevant or redundant ones to cut complexity."),
               ("Feature Extraction", "Extracts features from raw data, e.g. dimensionality reduction that keeps the most "
                                      "important information (PCA).")],
        facts=[("Pipeline diagram", "Source 1 to Source n → Select and merge → Raw Data → Clean and transform → Features → "
                                    "Modeling → Insights."),
               ("Benefits", "Model performance (accuracy, precision, recall), computational efficiency (faster training), "
                            "interpretability (easier to understand), generalization (better on unseen data)."),
               ("IBM grouping", "Feature transformation changes the data type (binning, one-hot encoding); feature extraction "
                                "and feature selection are forms of dimensionality reduction; feature scaling changes range "
                                "and distribution but keeps the data type."),
               ("SA1 link", "SA1 keyed 'Data reduction is a feature engineering technique' as True.")],
        mistakes=["Feature extraction makes new (fewer) features; feature selection keeps a subset of the existing ones.",
                  "Feature scaling keeps the data type; feature transformation (binning, encoding) changes it."],
        aids=[("Six techniques", "Clean, Scale, Encode, then Create, Select, Extract."),
              ("Four benefits", "P-E-I-G: Performance, Efficiency, Interpretability, Generalization.")],
        tables=[("Which Technique Is It?", ["Clue In The Question", "Technique"],
                 [["Missing values, inconsistencies", "Data Cleaning and Imputation"],
                  ["Range of numbers, no feature dominates", "Feature Scaling"],
                  ["Colors or names to numbers", "Feature Encoding"],
                  ["New feature from old ones", "Feature Creation"],
                  ["Drop irrelevant or redundant features", "Feature Selection"],
                  ["Dimensionality reduction, keep important information", "Feature Extraction"]])]),

    sec("M4: Encoding Categorical Data",
        "Models can only train on numbers, so categorical values must be encoded. Mapping categories straight to index numbers "
        "makes the model treat them as continuous values (purple would look six times orange). One-hot encoding creates a "
        "separate 0 or 1 column for each category, also called dummy variables; it ignores order, so it is best for nominal "
        "categories. Label and ordinal encoding assign one integer per category: use ordinal encoding when the categories have "
        "a natural order. The M4 slides name one-hot encoding and label encoding; the code names below come from the market "
        "basket video (pd.get_dummies), the M1 notebook (ordinal encoding on Titanic) and the encoding reading.",
        REF_M4 + REF_M4_READING + REF_APRIORI[1:2],
        terms=[("One-hot encoding", "One binary column per category; the row has 1 in its category column and 0 elsewhere."),
               ("Dummy (indicator) variable", "A 0 or 1 column made by one-hot encoding; pd.get_dummies creates them."),
               ("Label encoding", "One integer per category; LabelEncoder assigns them in alphabetical order."),
               ("Ordinal encoding", "Integers that follow a real order, e.g. kindergarten < elementary < middle < high school < college."),
               ("Sparse feature", "A feature whose values are mostly zero, as one-hot columns usually are."),
               ("Out-of-vocabulary (OOV)", "A category that appears at prediction time but was not in the fitted vocabulary; often mapped to a single catch-all bucket.")],
        facts=[("pandas", "pd.get_dummies(df) creates the dummy columns; the retail video uses it to make the 0 and 1 truth table."),
               ("scikit-learn", "from sklearn.preprocessing import OneHotEncoder, LabelEncoder, OrdinalEncoder."),
               ("OneHotEncoder options", "OneHotEncoder(drop=\"first\") drops one column to avoid perfect multicollinearity in "
                                         "linear regression; sparse_output=False returns a normal array instead of a sparse matrix."),
               ("High cardinality", "Many categories make one-hot encoding create many sparse columns (the curse of "
                                    "dimensionality); options are grouping rare classes, hashing or embeddings."),
               ("Count the columns", "A car_color feature with 8 colors becomes 8 one-hot columns.")],
        examples=[("Code: Encoders In Python", code("""
import pandas as pd
dummies = pd.get_dummies(df)
from sklearn.preprocessing import OneHotEncoder, LabelEncoder, OrdinalEncoder
encoder = OneHotEncoder(drop="first", sparse_output=False)
x_ohe = encoder.fit_transform(df[["Subject"]])
le = LabelEncoder()
df["Subject_num"] = le.fit_transform(df["Subject"])
grade = ["kindergarten", "elementary school", "middle school", "high school", "college"]
ordinal = OrdinalEncoder(categories=[grade])
df["Category"] = ordinal.fit_transform(df[["Grade"]])
"""), "get_dummies and OneHotEncoder give 0/1 columns; LabelEncoder and OrdinalEncoder give one integer column.")],
        mistakes=["Label encoding a category without order (favorite subject) introduces an order where none exists.",
                  "One-hot encoding loses order information, so do not use it when the order matters."],
        aids=[("Pick the encoder", "Order matters? Ordinal. No order and few categories? One-hot. Hundreds of categories? Group, hash or embed.")],
        tables=[("Encoding Comparison", ["Encoding", "Output", "Best For", "Risk"],
                 [["One-hot (get_dummies, OneHotEncoder)", "One 0/1 column per category", "Nominal categories",
                   "Many sparse columns"],
                  ["Label (LabelEncoder)", "One integer column, alphabetical", "Simple, low memory",
                   "Fake order between categories"],
                  ["Ordinal (OrdinalEncoder)", "One integer column in a given order", "Ordered categories",
                   "Wrong if the order is not real"]])]),

    sec("M4: Binning, Interactions, Polynomials and Scaling",
        "Binning transforms continuous numerical values into categorical features, for example ages grouped into 18-25 and "
        "25-30; bins can then be smoothed by means, medians or boundaries. Feature crosses take the Cartesian product of two or "
        "more categorical or bucketed features and encode interactions between them. Like polynomial transforms, they let linear "
        "models handle nonlinearities; polynomial transforms typically combine numerical data. The SVM notes show the same idea: "
        "adding a nonlinear feature lets a linear model separate the classes with a plane in a three-dimensional space, and the "
        "kernel trick gets this without computing the expansion. Scaling changes the range of numerical features: min-max "
        "scaling maps the training data to 0 to 1 (MinMaxScaler) and z-score scaling, also called standardization, to mean 0 "
        "and standard deviation 1 (StandardScaler).",
        REF_M4 + REF_M4_READING[:2] + REF_M2S3[-1:] + REF_M1[1:2],
        terms=[("Binning", "Continuous values into bins (categories). It is not the inverse of one-hot encoding: binning turns numbers into categories, while one-hot encoding turns categories into 0/1 columns."),
               ("Feature cross", "Product of categorical features, e.g. edge (smooth, toothed, lobed) × arrangement (opposite, alternate)."),
               ("Polynomial transform", "New numerical feature from powers or products of numerical features."),
               ("Min-max scaling", "x' = (x - min) / (max - min); the fitted (training) data falls between 0 and 1. An unseen "
                                   "value below the training min or above the training max transforms below 0 or above 1."),
               ("Z-score scaling", "z = (x - mean) / standard deviation; mean 0, standard deviation 1.")],
        facts=[("Sparse crosses", "Crossing two sparse features gives an even sparser feature: 100 elements × 200 elements = "
                                  "20,000 elements."),
               ("Fit on training only", "Fit the scaler on the training set and transform the test set with the training "
                                        "minimum and range (or mean and standard deviation), never the test set's own."),
               ("Who needs scaling", "Distance-based models (k-NN, SVM, K-means) need scaling; trees and forests do not."),
               ("Code", "scaler = StandardScaler(); X_train_scaled = scaler.fit_transform(X_train); "
                        "X_test_scaled = scaler.transform(X_test). MinMaxScaler works the same way.")],
        examples=[("Worked Example: Min-Max And Z-Score Scaling",
                   ["Min-max: x = 30, min = 10, max = 60: (30 - 10) / (60 - 10) = 20 / 50 = 0.4.",
                    "Z-score: x = 70, mean = 50, standard deviation = 10: (70 - 50) / 10 = 2.0."],
                   "Min-max gives 0.4; the z-score is 2.0 (two standard deviations above the mean).")],
        mistakes=["Binning turns numbers into categories; encoding turns categories into numbers. Do not mix them up.",
                  "Calling fit_transform on the test set leaks test information; use transform."],
        aids=[("Scalers", "MinMax = Map the training data to 0 to 1; Standard = Shift to mean 0, Stretch to standard deviation 1.")],
        tables=[("Scaling Comparison", ["", "MinMaxScaler", "StandardScaler"],
                 [["Formula", "(x - min) / (max - min)", "(x - mean) / standard deviation"],
                  ["Result", "Training data between 0 and 1 (unseen values can fall outside)", "Mean 0, standard deviation 1"],
                  ["Other name", "Normalization", "Standardization (z-score, variance scaling)"]])]),

    sec("M5: Model Evaluation and Hyperparameter Tuning",
        "Evaluation is an important final step in any machine learning workflow: it identifies when you have succeeded and need "
        "to stop the experiment. Hyperparameters are settings that control the learning process of the model (n_neighbors, "
        "max_depth, C, learning_rate); parameters are what the model learns from the data (coef_, intercept_). Hyperparameter "
        "optimization is the process of selecting the optimal values for a model's hyperparameters. Note: the M5 slide decks are "
        "titled 'Module 4: Feature Engineering, Model Evaluation Improvement'; this reviewer files them under M5 as the course outline does.",
        REF_M5S1,
        terms=[("Offline evaluation", "Performance metrics such as cross validation, model evaluation and k-fold validation on historical data."),
               ("Online evaluation", "Putting your ML models in production, or in a KPI dashboard."),
               ("Manual search", "Manually trying out different hyperparameter values and evaluating the performance."),
               ("Grid search", "Defining a grid of possible hyperparameter values and evaluating every combination (GridSearchCV)."),
               ("Random search", "Randomly sampling combinations from a predefined search space (RandomizedSearchCV)."),
               ("Bayesian optimization", "A probabilistic model of the score, P(score | hyperparameters), picks the most promising "
                                         "combination next and finds a good one in relatively few iterations. In the slides' "
                                         "procedure each next combination depends on the earlier results, so it runs "
                                         "sequentially and the slides say it does not allow distributed processing. That limit "
                                         "belongs to this one-at-a-time procedure, not to every form of Bayesian optimization.")],
        facts=[("Why evaluate", "To determine when you have succeeded, how much you have succeeded, when to stop, and when to "
                                "update the model."),
               ("Basic questions", "When to evaluate? What metric to use? On what data?"),
               ("GridSearchCV results", "best_params_ (best combination), best_score_ (mean cross-validated score), "
                                        "best_estimator_ (refit model to use on the test set)."),
               ("RandomizedSearchCV", "param_distributions with randint(50, 200) and n_iter=100 sampled combinations."),
               ("Bayesian code", "from bayes_opt import BayesianOptimization; optimizer.maximize(init_points=5, n_iter=25); "
                                 "optimizer.max['params'].")],
        examples=[("Worked Example: Counting Grid Search Combinations",
                   ["n_estimators has 3 values, max_depth has 4, min_samples_split has 3.",
                    "Combinations = 3 × 4 × 3 = 36.",
                    "With cv=5 each combination is trained 5 times: 36 × 5 = 180 fits."],
                   "36 combinations (180 fits with 5-fold cross-validation)."),
                  ("Code: GridSearchCV On Iris", code("""
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.ensemble import RandomForestClassifier
model = RandomForestClassifier(random_state=42)
param_grid = {
    'n_estimators': [50, 100, 200],
    'max_depth': [None, 10, 20, 30],
    'min_samples_split': [2, 5, 10]
}
grid_search = GridSearchCV(estimator=model, param_grid=param_grid, cv=5, n_jobs=-1, scoring='accuracy')
grid_search.fit(X_train, y_train)
print(f'Best Parameters: {grid_search.best_params_}')
print(f'Best Score: {grid_search.best_score_:.2f}')
best_model = grid_search.best_estimator_
"""), "best_params_ shows the winning combination; best_estimator_ is evaluated on the test set."),
                  ("Code: RandomizedSearchCV On Iris", code("""
from sklearn.model_selection import RandomizedSearchCV
from scipy.stats import randint
param_dist = {
    'n_estimators': randint(50, 200),
    'max_depth': [None, 10, 20, 30],
    'min_samples_split': randint(2, 11)
}
random_search = RandomizedSearchCV(estimator=model, param_distributions=param_dist,
                                   n_iter=100, cv=5, n_jobs=-1, random_state=42, scoring='accuracy')
random_search.fit(X_train, y_train)
"""), "Same attributes as grid search: best_params_, best_score_, best_estimator_.")],
        mistakes=["GridSearchCV takes param_grid; RandomizedSearchCV takes param_distributions and n_iter.",
                  "Manual search in the slides scores each combination on the test set; grid and random search use cross-validation (cv=5)."],
        aids=[("Four searches", "Manual (by hand), Grid (every cell), Random (sample cells), Bayesian (learn which cell next)."),
              ("Hyper vs plain", "Hyperparameters are set Before training; parameters are learned During training.")],
        tables=[("Hyperparameter Search Comparison", ["Technique", "How", "scikit-learn"],
                 [["Manual Search", "Try values by hand", "Nested for loops"],
                  ["Grid Search", "Every combination in the grid", "GridSearchCV(param_grid=...)"],
                  ["Random Search", "Random combinations from a space", "RandomizedSearchCV(param_distributions=..., n_iter=...)"],
                  ["Bayesian Optimization", "Probabilistic model picks the next combination; sequential", "bayes_opt BayesianOptimization"]])]),

    sec("M5: Data Splitting and Cross-Validation",
        "Training, validation and test splits: hold-out validation, random sampling and cross-validation splitting (k-fold, "
        "stratified, LOOCV, shuffle split). The hold-out method splits the data into parts, one for training and the rest for "
        "validating and testing; for model selection it separates the data into three sets: training, validation and test. "
        "In k-fold cross-validation the dataset is randomly split into k groups (k is usually five or ten); each fold is used as "
        "the validation set in turn while the remaining k-1 folds train the model, the process repeats k times, and the metrics "
        "are averaged to estimate generalization performance.",
        REF_M5S1,
        terms=[("Random sampling", "Shuffle and assign samples by ratio; unbiased for class-balanced data but not a correct "
                                   "approach for imbalanced datasets."),
               ("Stratified cross-validation", "Each fold keeps the same class distribution as the entire dataset; essential "
                                               "for classification with imbalanced classes."),
               ("LOOCV", "Leave One Out Cross Validation: a special case of k-fold where the number of folds equals the "
                         "number of data points; each point is the test set once."),
               ("Shuffle-split", "Each split samples train_size points for training and test_size disjoint points for testing, "
                                 "repeated n_splits times (the slide text says n_iter, the older name)."),
               ("StratifiedShuffleSplit", "The stratified variant of ShuffleSplit; more reliable for classification.")],
        facts=[("Classes", "from sklearn.model_selection import KFold, StratifiedKFold, LeaveOneOut, ShuffleSplit, cross_val_score."),
               ("KFold code", "kf = KFold(n_splits=5, shuffle=True, random_state=42); "
                              "scores = cross_val_score(model, X, y, cv=kf, scoring='accuracy'); scores.mean()."),
               ("ShuffleSplit code", "ShuffleSplit(test_size=.5, train_size=.5, n_splits=10) gave 10 scores between 0.893 and "
                                     "0.973 for logistic regression on iris."),
               ("Uses", "K-fold is essential for model assessment, selection and hyperparameter tuning.")],
        examples=[("Worked Example: Split Sizes On Iris (150 Samples)",
                   ["train_test_split(X, y, test_size=0.2): test = 150 × 0.2 = 30, training = 120.",
                    "Second split of the 120 with test_size=0.25: validation = 120 × 0.25 = 30, training = 90.",
                    "Final split: 90 training, 30 validation, 30 test (60%, 20%, 20%).",
                    "5-fold CV: each round trains on 4 folds and validates on 1. LOOCV on iris trains 150 models."],
                   "90 / 30 / 30. The slide comment says '80% - 20% of the remaining 80%', but test_size=0.25 means 75% / 25% of it."),
                  ("Code: Cross-Validation Variants", code("""
from sklearn.model_selection import KFold, StratifiedKFold, LeaveOneOut, cross_val_score
model = RandomForestClassifier(random_state=42)
kf = KFold(n_splits=5, shuffle=True, random_state=42)
scores = cross_val_score(model, X, y, cv=kf, scoring='accuracy')
skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
scores = cross_val_score(model, X, y, cv=skf, scoring='accuracy')
loo = LeaveOneOut()
scores = cross_val_score(model, X, y, cv=loo, scoring='accuracy')
print(f'Mean cross-validation score: {scores.mean():.2f}')
"""), "Only the cv object changes; cross_val_score does the k rounds and returns one score per fold.")],
        mistakes=["Slide error: the split comment says '(80% - 20% of the remaining 80%)' but the code uses test_size=0.25.",
                  "KFold takes n_splits, not n_folds; cross_val_score takes cv=, not kf=.",
                  "LOOCV is k-fold with k = number of data points, so it is the slowest."],
        aids=[("k-fold rule", "k rounds, each trains on k - 1 folds and tests on 1."),
              ("Stratified", "Stratified = Same Shares: every fold has the same class proportions as the whole dataset.")],
        tables=[("Splitting Methods", ["Method", "Test Data Each Round", "Rounds"],
                 [["Hold-out (train/test)", "One fixed test set", "1"],
                  ["Hold-out (train/validation/test)", "Validation for selection, test for the final check", "1"],
                  ["K-fold", "One of k folds", "k (usually 5 or 10)"],
                  ["Stratified k-fold", "One fold with the same class mix", "k"],
                  ["LOOCV", "One data point", "Number of data points"],
                  ["Shuffle-split", "test_size random points", "n_splits"]])]),

    sec("M5: Detecting and Handling Overfitting",
        "Overfitting shows up as a model that predicts very accurately on the training set but much worse on new data. You "
        "detect it by comparing training and test scores, by cross-validation scores, or by the OOB score in a random forest. "
        "Evaluation on held-out data is what decides whether a fix worked; the test set is used once at the end, while the "
        "validation set or cross-validation guides the tuning.",
        REF_M5S1 + REF_M1[:2] + REF_M2S3[:1],
        facts=[("Detect", "Training R2 or accuracy much higher than test (SA1: a sign of overfitting); training accuracy 99% vs "
                          "OOB 84%; a cross-validation mean far below the training score."),
               ("Linear models", "Regularization: Ridge (L2) or Lasso (L1) with a larger alpha (larger penalty)."),
               ("k-NN", "Increase k (n_neighbors): k = 1 is the most complex model."),
               ("Decision trees and forests", "Limit max_depth, increase min_samples_leaf, limit max_leaf_nodes; use a Random "
                                              "Forest to average many trees."),
               ("Gradient Boosting", "Lower learning_rate (with more n_estimators) or limit the depth."),
               ("SVM", "Use a soft margin and tune C; keep the polynomial degree low (2 to 5)."),
               ("Features and data", "Feature selection removes irrelevant or redundant features; a larger variety of data points "
                                     "lets you use a more complex model without overfitting."),
               ("Tuning", "Choose hyperparameters with cross-validation (GridSearchCV, RandomizedSearchCV) or a validation set.")],
        mistakes=["Underfitting is the opposite: low scores on both training and test; fix it with a more complex model.",
                  "Do not tune on the test set: tuning on it makes the final score too optimistic."],
        aids=[("Gap = overfit", "Big train-test gap: overfit. Both low: underfit. Both high and close: generalizes.")],
        tables=[("Overfitting Fixes By Model", ["Model", "Make It Simpler By"],
                 [["Ridge / Lasso", "Larger alpha"], ["k-NN", "Larger n_neighbors"],
                  ["Decision Tree", "Smaller max_depth, larger min_samples_leaf"],
                  ["Random Forest", "Limit max_leaf_nodes or increase min_samples_leaf"],
                  ["Gradient Boosting", "Lower learning_rate, smaller max_depth"],
                  ["SVM", "Smaller C (softer margin), lower degree"]])]),

    sec("M5: Classification Metrics",
        "Evaluation metrics are quantitative measures used to assess the performance of a model and to compare models. For "
        "classification (discrete target) the slides list the confusion matrix, accuracy, precision, recall, F-score and AUC. "
        "A confusion matrix is a tabular representation of the prediction outcomes of a binary classifier on test data whose "
        "true values are known. True Positives (TP) are correctly classified as positive; False Positives (FP) are incorrectly "
        "classified as positive (Type I error); True Negatives (TN) are correctly classified as negative; False Negatives (FN) "
        "are incorrectly classified as negative (Type II error).",
        REF_M5S2,
        terms=[("Accuracy", "Correct predictions / total predictions = (TP + TN) / (TP + TN + FP + FN). Use it when the "
                            "classes are approximately balanced, not when the target majorly belongs to one class."),
               ("Precision", "TP / (TP + FP): of all positive predictions, how many were right."),
               ("Recall", "TP / (TP + FN), also known as sensitivity or true positive rate: of all actual positives, how many were caught."),
               ("F1-score", "Harmonic mean of precision and recall: 2 × Precision × Recall / (Precision + Recall)."),
               ("Specificity", "TN / (TN + FP): the ability to correctly reject negative cases.")],
        facts=[("Trade-off", "Improving precision typically reduces recall and vice versa; it is managed by adjusting the "
                             "decision threshold. High precision, low recall: confident but misses actual positives. High "
                             "recall, low precision: catches almost all positives but includes many false positives."),
               ("scikit-learn layout", "confusion_matrix(y_true, y_pred) puts true labels in rows and predictions in columns: "
                                       "[[TN, FP], [FN, TP]]; tn, fp, fn, tp = cm.ravel()."),
               ("Multiclass", "precision_score(y_test, predictions, average='macro') averages over the classes (iris)."),
               ("Report", "classification_report(y_test, y_pred, target_names=iris.target_names) prints precision, "
                          "recall, f1-score and support per class; ConfusionMatrixDisplay(confusion_matrix=cm).plot(cmap=plt.cm.Blues) draws it."),
               ("Other metrics on the slide", "Classification: precision-recall, ROC-AUC, accuracy, log-loss. Regression: "
                                              "MSPE, MSAE, R Square, Adjusted R Square. Unsupervised: Rand Index, Mutual "
                                              "Information. Others: CV error, heuristic methods to find K, BLEU score (NLP).")],
        examples=[("Worked Example: Metrics From The Slide Confusion Matrix",
                   ["TP = 5600, FP = 600, FN = 500, TN = 3300 (total 10000).",
                    "Accuracy = (5600 + 3300) / 10000 = 0.89.",
                    "Precision = 5600 / (5600 + 600) = 0.90.",
                    "Recall = 5600 / (5600 + 500) = 0.92.",
                    "F1 = 2 × 0.90 × 0.92 / (0.90 + 0.92) = 0.91.",
                    "Specificity = 3300 / (3300 + 600) = 0.85."],
                   "Accuracy 0.89, precision 0.90, recall 0.92, F1 0.91, specificity 0.85."),
                  ("Worked Example: Accuracy And Specificity From The Slides",
                   ["Accuracy example: TP 50, TN 40, FP 5, FN 5: (50 + 40) / 100 = 0.90.",
                    "user_data matrix [[65 3] [4 28]]: correct = 65 + 28 = 93, incorrect = 4 + 3 = 7.",
                    "Specificity code: y_true = [0, 0, 1, 1, 0, 1, 0, 0, 1, 0], y_pred = [0, 0, 1, 0, 0, 1, 0, 1, 1, 0].",
                    "cm = [[5 1] [1 3]] so TN = 5, FP = 1, FN = 1, TP = 3; specificity = 5 / 6 = 0.83."],
                   "0.90 accuracy; 93 correct predictions; specificity 0.83."),
                  ("Code: Specificity And The Report", code("""
from sklearn.metrics import confusion_matrix, classification_report
from sklearn.metrics import precision_score, recall_score, f1_score
cm = confusion_matrix(y_true, y_pred)
tn, fp, fn, tp = cm.ravel()
specificity = tn / (tn + fp)
print(f'Specificity: {specificity:.2f}')
precision = precision_score(y_test, predictions, average='macro')
recall = recall_score(y_test, predictions, average='macro')
f1 = f1_score(y_test, predictions, average='macro')
report = classification_report(y_test, y_pred, target_names=iris.target_names)
print(report)
"""), "Specificity has no direct sklearn function on the slides: compute it from cm.ravel().")],
        mistakes=["Slide error: the user_data slide says '64+28= 92 correct predictions', but the matrix shows 65, so 65 + 28 = 93.",
                  "Slide wording: 'accuracy by taking average of the values lying across the main diagonal' means the SUM of "
                  "the diagonal divided by the total. 'Predicated Class' on the slide means Predicted Class.",
                  "The user_data code comment says 'Decision Tree classifier' but the code builds RandomForestClassifier(n_estimators=10, criterion=\"entropy\").",
                  "FP is Type I (false alarm); FN is Type II (miss).",
                  "F1 is not the plain average: precision 0.5 and recall 1.0 give F1 = 2 × 0.5 × 1.0 / 1.5 = 0.67, not 0.75."],
        aids=[("P vs R", "Precision looks at the Predicted positives; Recall looks at the Real positives."),
              ("Type I vs II", "Type I = one wrong alarm (FP); Type II = two eyes closed, missed it (FN).")],
        tables=[("Confusion Matrix (Slide Layout)", ["", "Actual Positive", "Actual Negative"],
                 [["Predicted Positive", "TP", "FP (Type I)"], ["Predicted Negative", "FN (Type II)", "TN"]]),
                ("Classification Metrics", ["Metric", "Formula", "Question It Answers"],
                 [["Accuracy", "(TP + TN) / all", "How often is the model right?"],
                  ["Precision", "TP / (TP + FP)", "When it says positive, is it right?"],
                  ["Recall (sensitivity, TPR)", "TP / (TP + FN)", "Did it catch the actual positives?"],
                  ["Specificity", "TN / (TN + FP)", "Did it reject the actual negatives?"],
                  ["F1-score", "2PR / (P + R)", "Balance of precision and recall"]])]),

    sec("M5: ROC Curve and AUC",
        "AUC (Area Under the Curve) is the area under the Receiver Operating Characteristic (ROC) curve. The ROC curve shows the "
        "performance of a classification model at different threshold levels. It plots the True Positive Rate (y-axis: how many "
        "of the positive cases the model catches) against the False Positive Rate (x-axis: how often a negative instance is "
        "wrongly classified as positive). Why use ROC-AUC: it is threshold invariant, showing performance across all thresholds, "
        "which helps you choose the ideal threshold later.",
        REF_M5S2,
        terms=[("TPR", "TP / (TP + FN), the same as recall."),
               ("FPR", "FP / (FP + TN), equal to 1 - specificity."),
               ("AUC = 1", "Perfect classifier."),
               ("AUC = 0.5", "No better than random guessing (the diagonal line)."),
               ("0.5 < AUC < 1", "Has some ability to discriminate between classes (the slide plot shows AUC = 0.84)."),
               ("AUC < 0.5", "Worse than random guessing, not useful (the slide plot shows AUC = 0.31).")],
        facts=[("Scores, not classes", "Binary ROC-AUC needs continuous scores, not predicted class labels: either the "
                                       "positive-class probabilities, y_probs = model.predict_proba(X_test)[:, 1] (what the "
                                       "slides use), or decision scores such as an SVM's model.decision_function(X_test). "
                                       "Accuracy, precision, recall and F1 use y_pred = model.predict(X_test)."),
               ("Functions", "roc_auc_score(y_test, y_probs) gives the AUC; fpr, tpr, thresholds = roc_curve(y_test, y_probs) "
                             "gives the curve; auc(fpr, tpr) also gives the area."),
               ("Slide results", "Binary make_classification data with LogisticRegression: AUC-ROC 0.98, accuracy 0.97, "
                                 "precision 0.97, recall 0.96, F1 0.97. Random forest on iris: AUC 1.00."),
               ("Better and worse", "Curves toward the top-left corner are better; the perfect classifier is the point (0, 1).")],
        examples=[("Code: AUC And ROC Curve", code("""
from sklearn.metrics import roc_auc_score, roc_curve, auc
y_probs = model.predict_proba(X_test)[:, 1]
y_pred = model.predict(X_test)
roc_auc = roc_auc_score(y_test, y_probs)
fpr, tpr, thresholds = roc_curve(y_test, y_probs)
plt.plot(fpr, tpr, color='darkorange', lw=2, label=f'ROC curve (area = {roc_auc:.2f})')
plt.plot([0, 1], [0, 1], color='navy', lw=2, linestyle='--')
plt.xlabel('False Positive Rate')
plt.ylabel('True Positive Rate')
plt.title('Receiver Operating Characteristic')
plt.legend(loc="lower right")
plt.show()
"""), "The navy dashed diagonal is the random classifier (AUC 0.5).")],
        mistakes=["The x-axis is FPR and the y-axis is TPR, not the other way round.",
                  "Passing predict() output to roc_auc_score throws away the threshold information; pass predict_proba(X_test)[:, 1] "
                  "or decision_function(X_test) scores."],
        aids=[("Axes", "Y = Yes caught (TPR); X = eXtra false alarms (FPR)."),
              ("AUC scale", "1 perfect, 0.5 coin flip, below 0.5 worse than a coin.")],
        tables=[("AUC Interpretation", ["AUC", "Meaning"],
                 [["1", "Perfect classifier"], ["Between 0.5 and 1", "Some ability to discriminate"],
                  ["0.5", "No better than random guessing"], ["Below 0.5", "Worse than random guessing"]])]),

    sec("M5: Regression Metrics",
        "Popular metrics for regression models are the Mean Absolute Error (MAE), Mean Squared Error (MSE), Root Mean Squared "
        "Error (RMSE) and the R2 score. MAE is the average of the absolute differences between predicted and actual values; "
        "values closer to 0 are better. MSE is the average of the squared differences; because errors are squared it only takes "
        "non-negative values, and it is much preferred because it is differentiable and hence optimized better. RMSE = sqrt(MSE) "
        "and measures how well predictions align with actual values in the target's own units. R2, the coefficient of "
        "determination, compares the model with a constant baseline at the mean and shows how well the predictors explain the "
        "variance in the outcome.",
        REF_M5S2,
        terms=[("MAE", "(1/n) Σ |y - ŷ|; mean_absolute_error."),
               ("MSE", "(1/n) Σ (y - ŷ)^2; mean_squared_error."),
               ("RMSE", "sqrt(MSE); np.sqrt(mean_squared_error(y_true, y_pred))."),
               ("R2 score", "1 - SSres / SStot = 1 - Σ (y - ŷ)^2 / Σ (y - mean of y)^2; r2_score."),
               ("SSres", "Sum of squares of residuals (RSS)."),
               ("SStot", "Total sum of squares around the mean (TSS).")],
        facts=[("R2 = 1", "The model explains 100% of the variance."),
               ("R2 = 0", "No better than simply predicting the mean."),
               ("0 < R2 < 1", "Explains part of the variance: R2 = 0.75 means 75% of the variance is explained and 25% is unexplained."),
               ("R2 < 0", "Worse than predicting the mean. Slide example: a line forced through y = 150 at x = 0 gives "
                          "R2 = 1 - 11623 / 1320 = -7.8."),
               ("Imports", "from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score.")],
        examples=[("Worked Example: The Slide Regression Numbers",
                   ["true_values = [2.5, 3.7, 1.8, 4.0, 5.2]; predicted_values = [2.1, 3.9, 1.7, 3.8, 5.0].",
                    "Absolute errors 0.4, 0.2, 0.1, 0.2, 0.2: MAE = 1.1 / 5 = 0.22.",
                    "Squared errors 0.16, 0.04, 0.01, 0.04, 0.04: MSE = 0.29 / 5 = 0.058, printed as 0.06.",
                    "RMSE = sqrt(0.058) = 0.24.",
                    "Mean of y = 3.44, SStot = 7.052, R2 = 1 - 0.29 / 7.052 = 0.96.",
                    "House prices: errors 10000, 10000, 10000, 20000, 10000; MSE = 160,000,000; RMSE = 12649.11."],
                   "MAE 0.22, MSE 0.06, R2 0.96, house-price RMSE 12649.11."),
                  ("Code: Regression Metrics From The Slides", code("""
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import numpy as np
mae = mean_absolute_error(true_values, predicted_values)
mse = mean_squared_error(true_values, predicted_values)
rmse = np.sqrt(mean_squared_error(true_prices, predicted_prices))
r2 = r2_score(true_values, predicted_values)
print('Mean Absolute Error : ', round(mae, 2))
print('Root Mean Squared Error : ', round(rmse, 2))
"""), "The slide prints MAE 0.22, MSE 0.06, RMSE 12649.11 and R2 0.96.")],
        mistakes=["Slide error: the RMSE slide says RMSE is 'also known as Coefficient of Determination'. That name belongs to "
                  "the R2 score (the R2 slide says so correctly).",
                  "There is no rmse function on the slides: take np.sqrt of mean_squared_error.",
                  "The RMSE slide imports LinearRegression but never uses it."],
        aids=[("Error family", "MAE averages the gaps, MSE averages the squared gaps, RMSE takes the root to return to the original units."),
              ("R2", "R2 is a score (higher is better, max 1); MAE, MSE and RMSE are errors (lower is better, best 0).")],
        tables=[("Regression Metrics", ["Metric", "Formula", "Best Value", "sklearn"],
                 [["MAE", "(1/n) Σ |y - ŷ|", "0", "mean_absolute_error"],
                  ["MSE", "(1/n) Σ (y - ŷ)^2", "0", "mean_squared_error"],
                  ["RMSE", "sqrt(MSE)", "0", "np.sqrt(mean_squared_error(...))"],
                  ["R2", "1 - SSres / SStot", "1", "r2_score"]])]),
]

FORMULAS = [
    ("Entropy", "E(S) = -p1 log2(p1) - p2 log2(p2)", "Impurity of a node; 0 pure, 1 evenly mixed (two classes)."),
    ("Information gain", "Entropy(Parent) - Weighted Entropy(Children)", "ID3 picks the attribute with the highest gain."),
    ("Gini impurity", "1 - Σ p_i^2", "CART picks the split with the lowest weighted Gini."),
    ("Weighted MSE (CART regression)", "(nL / n) MSE_L + (nR / n) MSE_R", "Regression tree picks the smallest weighted MSE."),
    ("Euclidean distance", "sqrt((x1 - x2)^2 + (y1 - y2)^2)", "K-means and k-NN distance to a centroid or neighbor."),
    ("Inertia", "Σ (distance from each point to its centroid)^2", "K-means compactness; elbow method."),
    ("Support", "Transactions containing the itemset / total transactions", "Popularity of an itemset (Apriori)."),
    ("Confidence", "Support(A and B) / Support(A)", "Reliability of the rule A → B."),
    ("Lift", "Support(A and B) / (Support(A) × Support(B))", "Strength of A → B: above 1 positive, below 1 negative."),
    ("Min-max scaling", "(x - min) / (max - min)", "MinMaxScaler, training data between 0 and 1 (unseen values can fall outside)."),
    ("Z-score scaling", "(x - mean) / standard deviation", "StandardScaler, mean 0 and standard deviation 1."),
    ("Accuracy", "(TP + TN) / (TP + TN + FP + FN)", "Balanced classes."),
    ("Precision", "TP / (TP + FP)", "Cost of false positives is high."),
    ("Recall (sensitivity, TPR)", "TP / (TP + FN)", "Cost of missed positives is high."),
    ("F1-score", "2 × Precision × Recall / (Precision + Recall)", "Balance of precision and recall."),
    ("Specificity", "TN / (TN + FP)", "Ability to reject negatives."),
    ("False positive rate", "FP / (FP + TN)", "ROC curve x-axis."),
    ("MAE", "(1/n) Σ |y - ŷ|", "Average absolute error."),
    ("MSE", "(1/n) Σ (y - ŷ)^2", "Average squared error; differentiable."),
    ("RMSE", "sqrt(MSE)", "Error in the target's units."),
    ("R2 score", "1 - SSres / SStot", "Share of variance explained; 1 perfect, 0 = mean, below 0 worse than the mean."),
]

# Every answer must appear word for word in the section text (checked below).
SELF_CHECK = [
    ("What does unsupervised learning operate without?", "labeled data"),
    ("Name the three types of unsupervised learning on the slides.", "Clustering groups, Dimensionality reduction shrinks, Association links"),
    ("Which two algorithms does dimensionality reduction use on the slide?", "PCA and SVD"),
    ("Which KMeans hyperparameter forces the algorithm to stop even if it has not converged?", "max_iter"),
    ("What does n_init=10 do?", "Runs K-means 10 times with different initial centroid positions"),
    ("Is inertia a hyperparameter?", "Not a hyperparameter; an output metric"),
    ("How do you pick k with the elbow method?", "the k where adding more clusters no longer produces a large drop in inertia"),
    ("State the Apriori property.", "a subset of a frequent itemset must also be a frequent itemset"),
    ("Confidence of the rule A → B?", "Support(A and B) / Support(A)"),
    ("Lift of A → D in the A to E example?", "1.11"),
    ("What are features also known as?", "independent variables, predictors or attributes"),
    ("Name the six feature engineering techniques.", "Clean, Scale, Encode, then Create, Select, Extract"),
    ("Which pandas function makes dummy variables?", "pd.get_dummies"),
    ("Which encoding suits ordered categories?", "Ordinal encoding"),
    ("What is z-score scaling also called?", "standardization"),
    ("Why do the slides say Bayesian optimization does not allow distributed processing?",
     "each next combination depends on the earlier results"),
    ("Iris (150) split 0.2 then 0.25: train, validation, test sizes?", "90 training, 30 validation, 30 test"),
    ("Which cross-validation keeps the class distribution in every fold?", "Stratified cross-validation"),
    ("A False Positive is which error type?", "Type I error"),
    ("Recall is also known as?", "sensitivity or true positive rate"),
    ("Which axis of the ROC curve shows the False Positive Rate?", "x-axis"),
    ("What does AUC = 0.5 mean?", "No better than random guessing"),
    ("Which metric is the coefficient of determination?", "R2 score"),
    ("Compute the MAE of the slide regression example.", "MAE = 1.1 / 5 = 0.22"),
]

CRAM = [
    ("Exam style", "Doc Fanny copies slide sentences into true or false items, asks full forms, sklearn parameter names, "
                   "attributes with trailing underscores, and small calculations."),
    ("M3 types", "Clustering (similarity groups), dimensionality reduction (PCA, SVD), association (market basket)."),
    ("K-means", "n_clusters, tol=1e-4, max_iter=300 (default), random_state=42, n_init=10; labels_, cluster_centers_, "
                "n_iter_, inertia_. Inertia is an output; elbow picks k."),
    ("Apriori", "Support = popularity, confidence = Support(A and B) / Support(A), lift = Support(A and B) / "
                "(Support(A) × Support(B)); subsets of frequent itemsets are frequent; mlxtend apriori(min_support) then "
                "association_rules(metric='lift', min_threshold=1)."),
    ("M4 features", "Feature = measurable input (independent variable, predictor, attribute); label = dependent output; "
                    "more features = dimensions."),
    ("M4 techniques", "Cleaning/imputation, scaling, encoding, creation, selection, extraction. Benefits: performance, "
                      "efficiency, interpretability, generalization."),
    ("M4 encoding", "One-hot = get_dummies / OneHotEncoder (nominal); ordinal = OrdinalEncoder (ordered); label encoding "
                    "can fake an order. Binning turns numbers into categories."),
    ("M5 tuning", "Hyperparameters control learning. Manual, grid (GridSearchCV, param_grid), random (RandomizedSearchCV, "
                  "n_iter), Bayesian (sequential). best_params_, best_score_, best_estimator_."),
    ("M5 splitting", "Hold-out (train/test or train/validation/test), random sampling (not for imbalanced), k-fold (5 or 10), "
                     "stratified (same class mix), LOOCV (folds = data points), ShuffleSplit."),
    ("M5 classification", "Accuracy (TP+TN)/all; precision TP/(TP+FP); recall TP/(TP+FN); F1 harmonic mean; specificity "
                          "TN/(TN+FP); FP = Type I, FN = Type II; tn, fp, fn, tp = cm.ravel()."),
    ("M5 ROC", "x = FPR, y = TPR; AUC 1 perfect, 0.5 random, below 0.5 worse; pass scores (predict_proba(X_test)[:, 1] or "
               "decision_function), not predict()."),
    ("M5 regression", "MAE, MSE (differentiable), RMSE = sqrt(MSE), R2 = coefficient of determination (not RMSE)."),
]


# ---------------------------------------------------------------- worked numbers (independent recomputation)
def count(transactions, items):
    return sum(1 for t in transactions if set(items) <= t)


def support(transactions, items):
    return count(transactions, items) / len(transactions)


def confidence(transactions, a, b):
    return count(transactions, set(a) | set(b)) / count(transactions, a)


def lift(transactions, a, b):
    return support(transactions, set(a) | set(b)) / (support(transactions, a) * support(transactions, b))


def apriori_levels(transactions, min_count):
    """Frequent itemsets per size, with Apriori pruning, as frozensets."""
    items = sorted(set().union(*transactions))
    level = [frozenset([i]) for i in items if count(transactions, [i]) >= min_count]
    levels = [level]
    while level:
        size = len(level[0]) + 1
        candidates = {a | b for a in level for b in level if len(a | b) == size}
        candidates = [c for c in candidates if all(c - {x} in level for x in c)]
        level = sorted((c for c in candidates if count(transactions, c) >= min_count), key=sorted)
        if level:
            levels.append(level)
    return levels


def entropy(yes, no):
    total = yes + no
    return -sum(p * math.log2(p) for p in (yes / total, no / total) if p > 0)


def info_gain(splits, parent=(9, 5)):
    n = sum(parent)
    weighted = sum((y + no) / n * entropy(y, no) for y, no in splits)
    return entropy(*parent) - weighted


def mse(values, guesses):
    return sum((v - g) ** 2 for v, g in zip(values, guesses)) / len(values)


def kmeans_step(points, centroids):
    """One assignment and update step; returns labels and new centroids."""
    labels = [min(range(len(centroids)), key=lambda c: math.dist(p, centroids[c])) for p in points]
    new = []
    for c in range(len(centroids)):
        members = [p for p, label in zip(points, labels) if label == c]
        new.append(tuple(sum(axis) / len(members) for axis in zip(*members)))
    return labels, new


def mean(values):
    return sum(values) / len(values)


def point(p):
    return f"({p[0]:g}, {p[1]:g})"


def fmt_set(items):
    return "{" + ", ".join(map(str, sorted(items))) + "}"


def transactions_line(transactions):
    return ", ".join(f"T{i} {fmt_set(t)}" for i, t in enumerate(transactions, 1))


def rule_side(items):
    """A one-item side of a rule is written without braces: 3 → {1, 5}."""
    return str(min(items)) if len(items) == 1 else fmt_set(items)


def signed_terms(terms, spec):
    """' + 8 + 4 - 2' style text for terms added to a running sum."""
    return "".join((" - " if t < 0 else " + ") + format(abs(t), spec) for t in terms)


def worked_numbers():
    """Card answers that are worked numbers, recomputed here: key -> formatted string."""
    labels, centroids = kmeans_step(KMEANS_POINTS, KMEANS_START)
    inertia = sum(math.dist(p, centroids[c]) ** 2 for p, c in zip(KMEANS_POINTS, labels))
    tp, fp, fn = CONFUSION["tp"], CONFUSION["fp"], CONFUSION["fn"]
    pairs = list(zip(SPEC_TRUE, SPEC_PRED))
    spec_tn, spec_fp = pairs.count((0, 0)), pairs.count((0, 1))
    n = EDUREKA_NUMBERS
    car_colors = ["Red", "Orange", "Blue", "Yellow", "Green", "Black", "Purple", "Brown"]
    return {
        "kmeans_distance": f"{math.dist((4, 3), (1, 1)):.2f}",
        "kmeans_centroid": point(centroids[0]),
        "kmeans_inertia": f"{inertia:g}",
        "edureka_eliminated": "Item " + str(next(i for i in range(1, 6) if count(n, [i]) < 2)),
        "edureka_conf_13_5": f"{confidence(n, {1, 3}, {5}) * 100:.2f}%",
        "edureka_frequent_3": " and ".join(fmt_set(s) for s in apriori_levels(n, 2)[2]),
        "letters_lift_ad": f"{lift(EDUREKA_LETTERS, 'A', 'D'):.2f}",
        "entropy_9_5": f"{entropy(9, 5):.2f}",
        "oob_share": f"{math.exp(-1) * 100:.0f}%",
        "hyperplane_dims": str(3 - 1),
        "cross_size": f"{100 * 200:,}",
        "onehot_columns": str(len(car_colors)),
        "minmax": f"{(30 - 10) / (60 - 10):.1f}",
        "zscore": f"{(70 - 50) / 10:.1f}",
        "grid_combos": str(math.prod(len(values) for values in GRID.values())),
        "iris_validation": str(round(round(150 * 0.8) * 0.25)),
        "kfold_train_folds": str(5 - 1),
        "loocv_iris": str(150),
        "precision": f"{tp / (tp + fp):.2f}",
        "recall": f"{tp / (tp + fn):.2f}",
        "f1_half": f"{2 * 0.5 * 1.0 / 1.5:.2f}",
        "specificity_code": f"{spec_tn / (spec_tn + spec_fp):.2f}",
        "user_data_correct": str(65 + 28),
        "mae": f"{sum(abs(y - p) for y, p in zip(REG_TRUE, REG_PRED)) / len(REG_TRUE):.2f}",
    }


# Card answers that are worked numbers: question prefix -> worked_numbers() key
CARD_NUMBERS = {
    "Using Euclidean distance, how far is point (4, 3)": "kmeans_distance",
    "A cluster contains the points (1, 1) and (2, 1)": "kmeans_centroid",
    "Cluster 1 has centroid (1.5, 1)": "kmeans_inertia",
    "Transactions: T1 {1, 3, 4}": "edureka_eliminated",
    "Using T1 {1, 3, 4}": "edureka_conf_13_5",
    "Transactions: T1 {A, B, C}": "letters_lift_ad",
    "Crossing a 100-element": "cross_size",
    "Using min-max scaling": "minmax",
    "Using z-score scaling": "zscore",
    "param_grid = {'n_estimators'": "grid_combos",
    "Iris (150 samples) is split": "iris_validation",
    "A confusion matrix has TP = 5600": "precision",
    "With TP = 5600": "recall",
    "Precision is 0.5 and recall is 1.0": "f1_half",
    "From the slide code, y_true": "specificity_code",
    "The user_data code printed": "user_data_correct",
    "true_values = [2.5, 3.7": "mae",
    "With a minimum support count of 2, which two 3-itemsets": "edureka_frequent_3",
    "A car_color feature has 8": "onehot_columns",
    "In 5-fold cross-validation": "kfold_train_folds",
    "LOOCV uses as many folds": "loocv_iris",
    "In a three-dimensional feature space": "hyperplane_dims",
    "A dataset has 9 Yes and 5 No": "entropy_9_5",
    "In Random Forest bootstrap sampling": "oob_share",
}


# Note expectations: (label, part, phrase). The label names one worked example, property, key term, memory aid,
# self-check question or section (for mistakes); the part is a step number, "answer", "property", "term", "aid",
# "self-check" or "mistake N". Each phrase is built from recomputed values and must sit in that exact part.
def expect_trees(v):
    """M1 and M2S3 worked numbers."""
    ex = "Worked Example: Columns In A Slice"
    columns = len(range(1, 14))
    out = [(ex, 0, "df_array[:, 1:14] keeps columns 1 up to, but not including, 14"),
           (ex, 1, f"14 - 1 = {columns} columns"),
           (ex, "answer", f"{columns} columns")]

    ex = "Worked Example: Entropy And Information Gain On Play Tennis"
    outlook = TENNIS_SPLITS["Outlook"]
    yes, no = sum(y for y, _ in outlook), sum(n for _, n in outlook)
    total = yes + no
    root = entropy(yes, no)
    values = [entropy(y, n) for y, n in outlook]
    shown = [f"{e:.3f}" if e else "0" for e in values]
    average = sum((y + n) / total * e for (y, n), e in zip(outlook, values))
    gains = {name: f"{info_gain(splits):.3f}" for name, splits in TENNIS_SPLITS.items()}
    assert max(TENNIS_SPLITS, key=lambda name: info_gain(TENNIS_SPLITS[name])) == "Outlook"
    named = "; ".join(f"{name} ({y} Yes, {n} No) = {e}" for name, (y, n), e in zip(["sunny", "rain", "overcast"], outlook, shown))
    weighted = " + ".join(f"({y + n}/{total})({e})" for (y, n), e in zip(outlook, shown))
    out += [(ex, 0, f"Root: {yes} Yes, {no} No out of {total}"),
            (ex, 1, f"E(S) = -({yes}/{total}) log2({yes}/{total}) - ({no}/{total}) log2({no}/{total}) = {root:.4f} "
                    f"(about {v['entropy_9_5']})"),
            (ex, 2, named),
            (ex, 3, f"I(Outlook) = {weighted} = {average:.4f}"),
            (ex, 3, "(the notes write 0.693)"),  # the Drive notes' own rounding, quoted as written
            (ex, 4, f"Gain(Outlook) = {root:.4f} - {average:.4f} = {gains['Outlook']}"),
            (ex, 5, f"Other gains: Humidity {gains['Humidity']}, Wind {gains['Wind']}, Temperature {gains['Temperature']}"),
            (ex, "answer", f"Outlook has the highest information gain ({gains['Outlook']})")]

    ex = "Worked Example: Weighted MSE For A Regression Split"
    node, left, right = [10, 12, 14, 50, 54], [10, 12, 14], [50, 54]
    node_mse, left_mse, right_mse = (mse(xs, [mean(xs)] * len(xs)) for xs in (node, left, right))
    split_mse = len(left) / len(node) * left_mse + len(right) / len(node) * right_mse
    out += [(ex, 0, f"Node targets: {', '.join(map(str, node))}. Mean = {mean(node):g}, MSE = {node_mse:.1f}"),
            (ex, 1, f"Left node {', '.join(map(str, left))}: mean {mean(left):g}, MSE = {left_mse:.2f}. "
                    f"Right node {', '.join(map(str, right))}: mean {mean(right):g}, MSE = {right_mse:g}"),
            (ex, 2, f"Weighted MSE = ({len(left)}/{len(node)})({left_mse:.2f}) + ({len(right)}/{len(node)})({right_mse:g}) "
                    f"= {split_mse:.1f}"),
            (ex, "answer", f"drops the error from {node_mse:.1f} to a weighted MSE of {split_mse:.1f}")]

    ex = "Worked Example: Gradient Boosting Prediction"
    start, trees = 70, [8, 4, -2]
    p0, outputs = 0.50, [0.20, 0.10, -0.05]  # slide numbers, read as scaled tree outputs in log-odds
    raw0 = math.log(p0 / (1 - p0))
    raw = raw0 + sum(outputs)
    prob = 1 / (1 + math.exp(-raw))
    assert prob > 0.5
    out += [(ex, 0, f"Regression: initial prediction {start}, " + ", ".join(f"Tree {i} {t:+d}" for i, t in enumerate(trees, 1))),
            (ex, 1, f"Final = {start}{signed_terms(trees, 'g')} = {start + sum(trees)}"),
            (ex, 3, f"Initial raw score = log({p0:.2f} / (1 - {p0:.2f})) = {raw0:g}, the log-odds of the starting "
                    f"probability {p0:.2f}"),
            (ex, 4, f"Raw score = {raw0:g}{signed_terms(outputs, '.2f')} = {raw:.2f}"),
            (ex, 5, f"Probability = 1 / (1 + e^-{raw:.2f}) = {prob:.2f} > {0.5:.2f} threshold, so At-Risk"),
            (ex, 6, f"Slide says {p0:.2f}{signed_terms(outputs, '.2f')} = {p0 + sum(outputs):.2f} > {0.5:.2f}"),
            (ex, 6, f"its final score is {p0 + sum(outputs):.2f}"),
            (ex, "answer", f"Regression {start + sum(trees)}; classification raw score {raw:.2f}, probability {prob:.2f}, At-Risk")]

    p = 5 / (5 + 5)
    oob = round(100 * math.exp(-1))
    out += [("Gini impurity", "term", "0 = perfectly pure"),
            ("Gini impurity", "term", f"A node with 5 Yes and 5 No: 1 - ({p:g}^2 + {p:g}^2) = {1 - 2 * p * p:g}"),
            ("Out-of-bag (OOB) samples", "term", f"roughly {oob}% of rows"),
            ("oob_score", "property", f"About {100 - oob}% of rows train a tree; the other {oob}% are OOB"),
            ("Hyperplane size", "aid", "an (n - 1)-dimensional hyperplane: a line in 2-D"),
            ("Hyperplane size", "aid", f"a {v['hyperplane_dims']}-dimensional plane in 3-D")]
    return out


def expect_kmeans(v):
    """M3 K-means worked numbers."""
    ex = "Worked Example: One K-Means Iteration By Hand"
    a, b, c, d = KMEANS_POINTS
    c1, c2 = KMEANS_START
    labels, centroids = kmeans_step(KMEANS_POINTS, KMEANS_START)
    labels_again, _ = kmeans_step(KMEANS_POINTS, centroids)
    assert labels == labels_again == [0, 0, 1, 1]  # A, B in C1 and C, D in C2; nobody moves on the second pass
    squared = [math.dist(p, centroids[k]) ** 2 for p, k in zip(KMEANS_POINTS, labels)]
    inertia = f"{sum(squared):g}"
    return [(ex, 0, f"Points A{a}, B{b}, C{c}, D{d}; k = {len(KMEANS_START)}; start with C1 = {c1} and C2 = {c2}"),
            (ex, 1, f"B: distance to C1 = {math.dist(b, c1):.2f}, to C2 = {math.dist(b, c2):.2f}, so B joins C{labels[1] + 1}"),
            (ex, 2, f"C: distance to C1 = sqrt({c[0] - c1[0]}^2 + {c[1] - c1[1]}^2) = {math.dist(c, c1):.2f}, "
                    f"to C2 = {math.dist(c, c2):.2f}, so C joins C{labels[2] + 1}"),
            (ex, 3, f"Update: C1 = mean of A and B = {point(centroids[0])}; C2 = mean of C and D = {point(centroids[1])}"),
            (ex, 5, f"Inertia = {' + '.join(f'{s:g}' for s in squared)} = {inertia}"),
            (ex, "answer", f"centroids {point(centroids[0])} and {point(centroids[1])}, inertia {inertia}")]


def expect_rules(v):
    """M3 support, confidence and lift worked numbers (items A to E and the retail video)."""
    t = EDUREKA_LETTERS
    ex = "Worked Example: Support, Confidence And Lift (Items A To E)"
    rules = [("A", "D"), ("C", "A"), ("A", "C"), ("BC", "A")]
    assert [r for r in rules if lift(t, *r) > 1] == [("A", "D")]
    bread, butter, both = 0.35, 0.24, 0.21  # supports printed in the retail video
    return [(ex, 0, f"Transactions: {transactions_line(t)}"),
            (ex, 1, f"A → D: support {count(t, 'AD')}/{len(t)} = {support(t, 'AD'):g}, confidence {count(t, 'AD')}/"
                    f"{count(t, 'A')} = {confidence(t, 'A', 'D'):.2f}, lift {support(t, 'AD'):g} / ({support(t, 'A'):g} × "
                    f"{support(t, 'D'):g}) = {v['letters_lift_ad']}"),
            (ex, 2, f"C → A: support {support(t, 'AC'):g}, confidence {count(t, 'AC')}/{count(t, 'C')} = "
                    f"{confidence(t, 'C', 'A'):g}, lift {support(t, 'AC'):g} / ({support(t, 'C'):g} × {support(t, 'A'):g}) = "
                    f"{lift(t, 'C', 'A'):.2f}"),
            (ex, 3, f"A → C: support {support(t, 'AC'):g}, confidence {confidence(t, 'A', 'C'):.2f}, lift {lift(t, 'A', 'C'):.2f}"),
            (ex, 4, f"B, C → A: support {count(t, 'ABC')}/{len(t)} = {support(t, 'ABC'):g}, confidence {count(t, 'ABC')}/"
                    f"{count(t, 'BC')} = {confidence(t, 'BC', 'A'):.2f}, lift {lift(t, 'BC', 'A'):.2f}"),
            (ex, "answer", f"Only A → D has lift above 1 ({v['letters_lift_ad']})"),
            ("Lift of A → D in the A to E example?", "self-check", v["letters_lift_ad"]),
            ("Retail video results", "property", f"Bread support {bread}, fruits 0.18, juice 0.24, butter {butter}, "
                                                 f"bread and butter {both}"),
            ("Retail video results", "property", "confidence 0.61 and lift 2.4 as printed by mlxtend"),
            ("Retail video results", "property", f"{both} / {bread} = {both / bread:.2f} and {both / bread:.2f} / {butter} = "
                                                 f"{both / bread / butter:.2f}")]


def expect_apriori(v):
    """M3 Apriori worked numbers (Edureka video, minimum support count 2, minimum confidence 60%)."""
    n, minimum, min_conf = EDUREKA_NUMBERS, 2, 0.6
    items = sorted(set().union(*n))
    f1 = [i for i in items if count(n, [i]) >= minimum]
    eliminated = [i for i in items if i not in f1]
    pairs = [{a, b} for a in f1 for b in f1 if a < b]
    f2 = [p for p in pairs if count(n, p) >= minimum]
    dropped = [p for p in pairs if p not in f2]
    joined = sorted({frozenset(a | b) for a in f2 for b in f2 if len(a | b) == 3}, key=sorted)
    pruned = [c for c in joined if any(c - {x} not in f2 for x in c)]
    f3 = [c for c in joined if c not in pruned and count(n, c) >= minimum]
    c4 = set().union(*f3)
    assert len(eliminated) == 1 and f3 == apriori_levels(n, minimum)[2] and count(n, c4) < minimum
    rules = [({1, 3}, {5}), ({1, 5}, {3}), ({3}, {1, 5}), ({5}, {1, 3})]
    assert all(a | b == f3[0] for a, b in rules)
    rule_text = "; ".join(
        f"{rule_side(a)} → {rule_side(b)} = {count(n, a | b)}/{count(n, a)} = {round(confidence(n, a, b) * 100, 2):g}% "
        + ("selected" if confidence(n, a, b) >= min_conf else "rejected") for a, b in rules)
    rejected = {round(confidence(n, a, b) * 100, 2) for a, b in rules if confidence(n, a, b) < min_conf}
    assert len(rejected) == 1
    ex = "Worked Example: Apriori With Minimum Support Count 2"
    return [(ex, 0, transactions_line(n)),
            (ex, 1, f"C1 counts: {', '.join(f'{i} = {count(n, [i])}' for i in items)}. Item {eliminated[0]} "
                    f"(count {count(n, eliminated)}) is eliminated, F1 = {fmt_set(f1)}"),
            (ex, 2, f"C2 counts: {', '.join(f'{fmt_set(p)} = {count(n, p)}' for p in pairs)}. "
                    f"Drop {' and '.join(map(fmt_set, dropped))}"),
            (ex, 3, f"C3: {' and '.join(map(fmt_set, pruned))} are pruned because their subset "
                    f"{' and '.join(map(fmt_set, dropped))} is not frequent"),
            (ex, 4, f"{' and '.join(f'{fmt_set(c)} = {count(n, c)}' for c in f3)} survive. "
                    f"C4 {fmt_set(c4)} has count {count(n, c4)}, so stop"),
            (ex, 5, f"Rules from {fmt_set(f3[0])} with minimum confidence {min_conf:.0%}: {rule_text}"),
            (ex, "answer", f"Frequent itemsets {' and '.join(map(fmt_set, f3))}; rules with {min(rejected):g}% confidence "
                           f"are rejected")]


def expect_scaling(v):
    """M4 worked numbers."""
    ex = "Worked Example: Min-Max And Z-Score Scaling"
    x, low, high = 30, 10, 60
    z_x, mu, sd = 70, 50, 10
    return [(ex, 0, f"Min-max: x = {x}, min = {low}, max = {high}: ({x} - {low}) / ({high} - {low}) = {x - low} / "
                    f"{high - low} = {v['minmax']}"),
            (ex, 1, f"Z-score: x = {z_x}, mean = {mu}, standard deviation = {sd}: ({z_x} - {mu}) / {sd} = {v['zscore']}"),
            (ex, "answer", f"Min-max gives {v['minmax']}; the z-score is {v['zscore']}"),
            ("Sparse crosses", "property", f"100 elements × 200 elements = {v['cross_size']} elements"),
            ("Count the columns", "property", f"8 colors becomes {v['onehot_columns']} one-hot columns")]


def expect_tuning(v):
    """M5 grid search and split-size worked numbers."""
    ex = "Worked Example: Counting Grid Search Combinations"
    sizes = [len(values) for values in GRID.values()]
    combos, folds = math.prod(sizes), 5
    out = [(ex, 0, f"n_estimators has {sizes[0]} values, max_depth has {sizes[1]}, min_samples_split has {sizes[2]}"),
           (ex, 1, f"Combinations = {' × '.join(map(str, sizes))} = {combos}"),
           (ex, 2, f"With cv={folds} each combination is trained {folds} times: {combos} × {folds} = {combos * folds} fits"),
           (ex, "answer", f"{combos} combinations ({combos * folds} fits with {folds}-fold cross-validation)")]

    ex = "Worked Example: Split Sizes On Iris (150 Samples)"
    total, first, second = 150, 0.2, 0.25
    test = round(total * first)
    rest = total - test
    validation = round(rest * second)
    train = rest - validation
    share = [round(100 * k / total) for k in (train, validation, test)]
    out += [(ex, 0, f"train_test_split(X, y, test_size={first}): test = {total} × {first} = {test}, training = {rest}"),
            (ex, 1, f"Second split of the {rest} with test_size={second}: validation = {rest} × {second} = {validation}, "
                    f"training = {train}"),
            (ex, 2, f"Final split: {train} training, {validation} validation, {test} test ({share[0]}%, {share[1]}%, {share[2]}%)"),
            (ex, 3, f"{folds}-fold CV: each round trains on {v['kfold_train_folds']} folds and validates on 1. "
                    f"LOOCV on iris trains {v['loocv_iris']} models"),
            (ex, "answer", f"{train} / {validation} / {test}."),
            (ex, "answer", "The slide comment says '80% - 20% of the remaining 80%'"),  # quoted as written on the slide
            (ex, "answer", f"test_size={second} means {100 - 100 * second:g}% / {100 * second:g}% of it"),
            ("Iris (150) split 0.2 then 0.25: train, validation, test sizes?", "self-check",
             f"{train} training, {validation} validation, {test} test")]
    return out


def expect_classification(v):
    """M5 classification-metric worked numbers."""
    tp, fp, fn, tn = (CONFUSION[k] for k in ("tp", "fp", "fn", "tn"))
    total = tp + fp + fn + tn
    accuracy, specificity = (tp + tn) / total, tn / (tn + fp)
    precision, recall = tp / (tp + fp), tp / (tp + fn)
    f1 = 2 * precision * recall / (precision + recall)
    ex = "Worked Example: Metrics From The Slide Confusion Matrix"
    out = [(ex, 0, f"TP = {tp}, FP = {fp}, FN = {fn}, TN = {tn} (total {total})"),
           (ex, 1, f"Accuracy = ({tp} + {tn}) / {total} = {accuracy:.2f}"),
           (ex, 2, f"Precision = {tp} / ({tp} + {fp}) = {v['precision']}"),
           (ex, 3, f"Recall = {tp} / ({tp} + {fn}) = {v['recall']}"),
           (ex, 4, f"F1 = 2 × {v['precision']} × {v['recall']} / ({v['precision']} + {v['recall']}) = {f1:.2f}"),
           (ex, 5, f"Specificity = {tn} / ({tn} + {fp}) = {specificity:.2f}"),
           (ex, "answer", f"Accuracy {accuracy:.2f}, precision {v['precision']}, recall {v['recall']}, F1 {f1:.2f}, "
                          f"specificity {specificity:.2f}")]

    ex = "Worked Example: Accuracy And Specificity From The Slides"
    s_tp, s_tn, s_fp, s_fn = 50, 40, 5, 5
    small_accuracy = (s_tp + s_tn) / (s_tp + s_tn + s_fp + s_fn)
    cm = [[65, 3], [4, 28]]  # user_data confusion matrix printed on the slide
    correct, wrong = cm[0][0] + cm[1][1], cm[1][0] + cm[0][1]
    pairs = list(zip(SPEC_TRUE, SPEC_PRED))
    c_tn, c_fp, c_fn, c_tp = (pairs.count(k) for k in ((0, 0), (0, 1), (1, 0), (1, 1)))
    out += [(ex, 0, f"Accuracy example: TP {s_tp}, TN {s_tn}, FP {s_fp}, FN {s_fn}: ({s_tp} + {s_tn}) / "
                    f"{s_tp + s_tn + s_fp + s_fn} = {small_accuracy:.2f}"),
            (ex, 1, f"user_data matrix [[{cm[0][0]} {cm[0][1]}] [{cm[1][0]} {cm[1][1]}]]: correct = {cm[0][0]} + {cm[1][1]} = "
                    f"{correct}, incorrect = {cm[1][0]} + {cm[0][1]} = {wrong}"),
            (ex, 2, f"Specificity code: y_true = {SPEC_TRUE}, y_pred = {SPEC_PRED}"),
            (ex, 3, f"cm = [[{c_tn} {c_fp}] [{c_fn} {c_tp}]] so TN = {c_tn}, FP = {c_fp}, FN = {c_fn}, TP = {c_tp}; "
                    f"specificity = {c_tn} / {c_tn + c_fp} = {v['specificity_code']}"),
            (ex, "answer", f"{small_accuracy:.2f} accuracy; {correct} correct predictions; specificity {v['specificity_code']}")]

    p, r = 0.5, 1.0
    out.append(("M5: Classification Metrics", "mistake 4",
                f"precision {p} and recall {r} give F1 = 2 × {p} × {r} / {p + r} = {v['f1_half']}, not {(p + r) / 2:.2f}"))
    return out


def expect_regression(v):
    """M5 regression-metric worked numbers."""
    errors = [abs(y - p) for y, p in zip(REG_TRUE, REG_PRED)]
    squares = [e ** 2 for e in errors]
    n = len(errors)
    mse_value = mse(REG_TRUE, REG_PRED)
    mean_y = mean(REG_TRUE)
    ss_res, ss_tot = sum(squares), sum((y - mean_y) ** 2 for y in REG_TRUE)
    r2 = 1 - ss_res / ss_tot
    price_errors = [abs(y - p) for y, p in zip(PRICES_TRUE, PRICES_PRED)]
    price_mse = mse(PRICES_TRUE, PRICES_PRED)
    price_rmse = math.sqrt(price_mse)
    ex = "Worked Example: The Slide Regression Numbers"
    return [(ex, 0, f"true_values = {REG_TRUE}; predicted_values = {REG_PRED}"),
            (ex, 1, f"Absolute errors {', '.join(f'{e:.1f}' for e in errors)}: MAE = {sum(errors):.1f} / {n} = {v['mae']}"),
            (ex, 2, f"Squared errors {', '.join(f'{s:.2f}' for s in squares)}: MSE = {ss_res:.2f} / {n} = {mse_value:.3f}, "
                    f"printed as {mse_value:.2f}"),
            (ex, 3, f"RMSE = sqrt({mse_value:.3f}) = {math.sqrt(mse_value):.2f}"),
            (ex, 4, f"Mean of y = {mean_y:.2f}, SStot = {ss_tot:.3f}, R2 = 1 - {ss_res:.2f} / {ss_tot:.3f} = {r2:.2f}"),
            (ex, 5, f"House prices: errors {', '.join(f'{e:g}' for e in price_errors)}; MSE = {price_mse:,.0f}; "
                    f"RMSE = {price_rmse:.2f}"),
            (ex, "answer", f"MAE {v['mae']}, MSE {mse_value:.2f}, R2 {r2:.2f}, house-price RMSE {price_rmse:.2f}"),
            ("Code: Regression Metrics From The Slides", "answer",
             f"MAE {v['mae']}, MSE {mse_value:.2f}, RMSE {price_rmse:.2f} and R2 {r2:.2f}"),
            ("R2 < 0", "property", "a line forced through y = 150 at x = 0"),  # the slide's inputs
            ("R2 < 0", "property", f"R2 = 1 - 11623 / 1320 = {1 - 11623 / 1320:.1f}"),
            ("Compute the MAE of the slide regression example.", "self-check", f"MAE = {sum(errors):.1f} / {n} = {v['mae']}")]


def note_expectations(v):
    return (expect_trees(v) + expect_kmeans(v) + expect_rules(v) + expect_apriori(v) + expect_scaling(v)
            + expect_tuning(v) + expect_classification(v) + expect_regression(v))


# ---------------------------------------------------------------- build
def build_note():
    content = {
        "sections": SECTIONS,
        "formula_sheet": [{"name": n, "expression": e, "when_to_use": w} for n, e, w in FORMULAS],
        "self_check": [{"question": q, "answer": a} for q, a in SELF_CHECK],
        "cram_sheet": [{"topic": t, "remember": r} for t, r in CRAM],
    }
    content = NoteContent.model_validate(content).model_dump(mode="json")
    return {"title": TITLE, "subject": SUBJECT, "module_ids": [], "content": content}


def imported_cards():
    return build_deck(DECK_NAME, MODULES, SA1 + SA3, 5)["cards"]


def build_finals_deck():
    new = build_deck(DECK_NAME, MODULES, [(q, c, w) for _, q, c, w in NEW_CARDS], 17)["cards"]
    cards = imported_cards() + new
    random.Random(2026).shuffle(cards)
    return {"name": DECK_NAME, "subject": SUBJECT, "modules_included": MODULES, "cards": cards}


def module_of(heading):
    return heading.split(":")[0].split(" ")[0]


def write_section(n, s):
    n.h1(s["heading"])
    n.p(s["summary"])
    if s["key_terms"]:
        n.h3("Key Terms")
        n.table(["Term", "Meaning"], [[k["term"], k["definition"]] for k in s["key_terms"]], [1.9, 4.6])
    if s["properties"]:
        n.h3("Key Facts")
        n.bullets([f"**{f['name']}:** {f['statement']}" for f in s["properties"]])
    for table in s["comparisons"]:
        n.h3(table["title"])
        n.table(table["columns"], table["rows"])
    for ex in s["worked_examples"]:
        if ex["problem"].startswith("Code"):
            n.code(ex["problem"], "\n".join(ex["steps"]))
            n.p("**What it shows:** " + ex["answer"])
        else:
            n.h3(ex["problem"])
            n.numbered(ex["steps"])
            n.p("**Answer:** " + ex["answer"])
    for aid in s["memory_aids"]:
        n.box("Memory Aid: " + aid["label"], aid["text"], "E8F0FE")
    if s["common_mistakes"]:
        n.watch("\n".join(s["common_mistakes"]))


def build_docx(note):
    content = note["content"]
    n = Notes(TITLE, SUBTITLE)
    n.p("One reviewer for the whole finals scope. M3, M4 and M5 are covered in depth; M1, M2 and M2S3 are compressed to the "
        "facts the real SA1 and SA3 quizzes tested plus the M2S3 notes. Each section has key terms, key facts, tables, worked "
        "examples, memory aids and a Watch Out box with common mistakes and slide errors. The Formula Sheet, Self-Check (with "
        "answer key) and Cram Sheet are at the end.")
    module = None
    for s in content["sections"]:
        if module_of(s["heading"]) != module:
            if module is not None:
                n.pagebreak()
            module = module_of(s["heading"])
        write_section(n, s)
    n.pagebreak()
    n.h1("Formula Sheet")
    n.table(["Name", "Formula", "When To Use"], [[f["name"], f["expression"], f["when_to_use"]] for f in content["formula_sheet"]],
            [1.6, 2.6, 2.3])
    n.pagebreak()
    n.h1("Self-Check")
    n.p("Answer each question from memory, then check the answer key below.")
    n.numbered([q["question"] for q in content["self_check"]])
    n.h2("Answer Key")
    n.numbered([q["answer"] for q in content["self_check"]])
    n.pagebreak()
    n.h1("Cram Sheet")
    n.table(["Topic", "Remember"], [[c["topic"], c["remember"]] for c in content["cram_sheet"]], [1.6, 4.9])
    use_times_12(n.doc)
    n.doc.save(DOCX)
    return n.doc


def use_times_12(doc):
    """Times New Roman 12 everywhere. Headings keep bold (Heading 3 also italic); code keeps its indentation."""
    for name in ("Title", "Heading 1", "Heading 2", "Heading 3"):
        doc.styles[name].font.size = Pt(12)
    doc.styles["Heading 3"].font.italic = True
    for table in doc.tables:
        for par in table.rows[0].cells[0].paragraphs:
            for run in par.runs:
                if run.font.name == "Consolas":  # Notes.code writes Consolas 10; inherit Normal instead
                    run.font.name = None
                    run.font.size = None


def pdf_styles():
    fonts = "C:/Windows/Fonts/"
    for name, file in (("TNR", "times.ttf"), ("TNR-Bold", "timesbd.ttf"), ("TNR-Italic", "timesi.ttf"), ("TNR-BoldItalic", "timesbi.ttf")):
        pdfmetrics.registerFont(TTFont(name, fonts + file))
    pdfmetrics.registerFontFamily("TNR", normal="TNR", bold="TNR-Bold", italic="TNR-Italic", boldItalic="TNR-BoldItalic")
    body = ParagraphStyle("Body", fontName="TNR", fontSize=12, leading=16, spaceAfter=6)
    heading = ParagraphStyle("Heading", parent=body, fontName="TNR-Bold", keepWithNext=True)
    return {
        "Normal": body,
        "Title": ParagraphStyle("Title", parent=heading, spaceAfter=10, alignment=TA_CENTER),
        "Heading 1": ParagraphStyle("H1", parent=heading, spaceBefore=16, spaceAfter=8),
        "Heading 2": ParagraphStyle("H2", parent=heading, spaceBefore=12, spaceAfter=6),
        "Heading 3": ParagraphStyle("H3", parent=heading, fontName="TNR-BoldItalic", spaceBefore=8, spaceAfter=4),
        "List": ParagraphStyle("List", parent=body, leftIndent=18, bulletIndent=6, spaceAfter=3, bulletFontName="TNR", bulletFontSize=12),
        "Cell": ParagraphStyle("Cell", fontName="TNR", fontSize=12, leading=15),
    }


def run_markup(paragraph):
    parts = []
    for run in paragraph.runs:
        text = escape(run.text or "")
        if run.bold:
            text = f"<b>{text}</b>"
        if run.italic:
            text = f"<i>{text}</i>"
        parts.append(text)
    return "".join(parts)


def code_line(text):
    """Keeps the indentation of a code line; inner spaces stay breakable so long lines wrap."""
    code = text.lstrip(" ")
    return "&nbsp;" * (len(text) - len(code)) + escape(code)


def cell_flowable(cell, styles, is_code):
    lines = []
    for i, par in enumerate(cell.paragraphs):
        if par.text:
            lines.append(code_line(par.text) if is_code and i > 0 else run_markup(par))
    return Paragraph("<br/>".join(lines), styles["Cell"])


def table_flowable(table, styles):
    first = table.rows[0].cells[0].text
    is_code = len(table.columns) == 1 and first.startswith("Code")  # Notes.code boxes; their label starts with "Code"
    rows = [[cell_flowable(cell, styles, is_code) for cell in row.cells] for row in table.rows]
    widths = [cell.width.pt if cell.width else None for cell in table.rows[0].cells]
    if None in widths:
        widths = [468 / len(widths)] * len(widths)
    else:
        widths = [468 * w / sum(widths) for w in widths]
    fill = "#D9D9D9"
    if len(widths) == 1:
        fill = "#E8F0FE" if first.startswith("Memory Aid") else "#FDECEA" if first.startswith("Watch Out") else "#F5F5F5"
    style = [("GRID", (0, 0), (-1, -1), 0.4, colors.grey), ("VALIGN", (0, 0), (-1, -1), "TOP"),
             ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
             ("BACKGROUND", (0, 0), (-1, 0) if len(widths) > 1 else (0, 0), colors.HexColor(fill))]
    return Table(rows, colWidths=widths, repeatRows=1 if len(widths) > 1 else 0, style=TableStyle(style))


def save_pdf(doc):
    """Renders the built Word document to PDF with reportlab (no Word COM)."""
    styles = pdf_styles()
    flow, number = [], 0
    for child in doc.element.body.iterchildren():
        if child.tag == qn("w:tbl"):
            flow += [table_flowable(DocxTable(child, doc), styles), Spacer(1, 8)]
            continue
        if child.tag != qn("w:p"):
            continue
        if child.xpath(".//w:br[@w:type='page']"):
            flow.append(PageBreak())
            continue
        par = DocxParagraph(child, doc)
        text = run_markup(par)
        if not text.strip():
            continue
        style = par.style.name
        number = number + 1 if style == "List Number" else 0
        if style == "List Number":
            flow.append(Paragraph(text, styles["List"], bulletText=f"{number}."))
        elif style.startswith("List Bullet"):
            flow.append(Paragraph(text, styles["List"], bulletText="\u2022"))
        else:
            flow.append(Paragraph(text, styles.get(style, styles["Normal"])))
    SimpleDocTemplate(PDF, pagesize=letter, leftMargin=72, rightMargin=72, topMargin=72, bottomMargin=72,
                      title=TITLE, author="Dawn Andrei Pamesa").build(flow)


# ---------------------------------------------------------------- checks
def card_key(card):
    return card["question"], card["correct_answer"], frozenset(json.loads(card["options"]))


def normalized(text):
    return re.sub(r"[^a-z0-9]", "", text.lower())


def check_deck(deck):
    cards = deck["cards"]
    expected = {card_key(c) for c in imported_cards()}
    imported = [c for c in cards if card_key(c) in expected]
    new = [c for c in cards if card_key(c) not in expected]
    assert len(expected) == 100 and len(imported) == 100 and {card_key(c) for c in imported} == expected, "imported cards changed"
    assert all(c["correct_answer"] in json.loads(c["options"]) for c in imported)
    assert len(new) == 100, f"{len(new)} new cards"
    questions = [c["question"] for c in cards]
    assert len(set(questions)) == 200, "duplicate question text"
    imported_norm = {normalized(c["question"]) for c in imported}
    for c in new:
        options = json.loads(c["options"])
        assert c["type"] == "multiple_choice" and c["times_missed"] == 0, c["question"]
        assert 2 <= len(options) <= 4 and len(set(options)) == len(options), c["question"]
        assert c["correct_answer"] in options, c["question"]
        assert not {"all of the above", "none of the above", "not in the options"} & {o.lower() for o in options}, c["question"]
        assert normalized(c["question"]) not in imported_norm, c["question"]
        assert EM_DASH not in c["question"] + "".join(options), c["question"]
    assert len({normalized(c["question"]) for c in new}) == 100, "near-duplicate new question"
    topics = {}
    for topic, *_ in NEW_CARDS:
        topics[topic] = topics.get(topic, 0) + 1
    assert all(topics.get(t, 0) >= minimum for t, minimum in TOPIC_MINIMUM.items()), topics
    assert deck["name"] == DECK_NAME and deck["subject"] == SUBJECT and deck["modules_included"] == MODULES
    return topics


def check_note(note):
    assert note["title"] == TITLE and note["subject"] == SUBJECT
    NoteContent.model_validate(note["content"])
    text = json.dumps(note, ensure_ascii=False)
    assert EM_DASH not in text, "em dash in note"
    modules = {module_of(s["heading"]) for s in note["content"]["sections"]}
    assert {"M3", "M4", "M5"} <= modules, modules
    sections_text = " ".join(json.dumps(s, ensure_ascii=False) for s in note["content"]["sections"]).lower()
    for item in note["content"]["self_check"]:
        assert item["answer"].lower() in sections_text, "self-check answer not in the note: " + item["answer"]


NUMBER = re.compile(r"(?<![A-Za-z_.\d])\d+(?:[.,]\d+)*")  # skips names such as C1, T1, F1, R2, log2


def note_parts(note):
    """Labelled pieces of note text: (label, part) -> list of texts (a label must name exactly one piece)."""
    rows = []
    for s in note["content"]["sections"]:
        for ex in s["worked_examples"]:
            rows += [(ex["problem"], i, step) for i, step in enumerate(ex["steps"])]
            rows.append((ex["problem"], "answer", ex["answer"]))
        rows += [(p["name"], "property", p["statement"]) for p in s["properties"]]
        rows += [(t["term"], "term", t["definition"]) for t in s["key_terms"]]
        rows += [(a["label"], "aid", a["text"]) for a in s["memory_aids"]]
        rows += [(s["heading"], f"mistake {i}", m) for i, m in enumerate(s["common_mistakes"])]
    rows += [(item["question"], "self-check", item["answer"]) for item in note["content"]["self_check"]]
    parts = {}
    for label, part, text in rows:
        parts.setdefault((label, part), []).append(text)
    return parts


def check_worked_numbers(note, deck):
    """Every recomputed phrase must sit in its own step, answer or entry, and every number in a worked-example step,
    or in a checked entry, must come from a recomputed phrase."""
    numbers = worked_numbers()
    parts = note_parts(note)
    expected = {}
    for label, part, phrase in note_expectations(numbers):
        expected.setdefault((label, part), []).append(phrase)
    worked = {key for key in parts if key[0].startswith("Worked Example")}
    for key in worked | set(expected):
        assert len(parts.get(key, [])) == 1, f"{key}: not exactly one note part"
        text, phrases = parts[key][0], expected.get(key, [])
        for phrase in phrases:
            assert phrase in text, f"{key}: '{phrase}' not in '{text}'"
        unchecked = Counter(NUMBER.findall(text)) - Counter(NUMBER.findall(" ".join(phrases)))
        assert not unchecked, f"{key}: numbers {sorted(unchecked.elements())} not recomputed in '{text}'"
    for prefix, key in CARD_NUMBERS.items():
        matches = [c for c in deck["cards"] if c["question"].startswith(prefix)]
        assert len(matches) == 1, prefix
        assert matches[0]["correct_answer"] == numbers[key], f"{prefix}: {matches[0]['correct_answer']} != {numbers[key]}"


def check_pdf(note):
    pdf = fitz.open(PDF)
    pages = len(pdf)
    text = " ".join(" ".join(page.get_text().split()) for page in pdf)
    assert pages >= 15, f"{pages} pages"
    for s in note["content"]["sections"]:
        if module_of(s["heading"]) in ("M3", "M4", "M5"):
            assert s["heading"] in text, "heading missing from PDF: " + s["heading"]
    assert EM_DASH not in text
    spans = [span for page in pdf for block in page.get_text("dict")["blocks"] for line in block.get("lines", [])
             for span in line["spans"] if span["text"].strip()]
    assert all("TimesNewRoman" in s["font"] and round(s["size"]) == 12 for s in spans), "PDF text not Times New Roman 12"
    return pages


def style_value(style, attribute):
    while style is not None:
        value = getattr(style.font, attribute)
        if value is not None:
            return value
        style = style.base_style
    return None


def check_docx():
    doc = Document(DOCX)
    cells = [p for t in doc.tables for row in t.rows for cell in row.cells for p in cell.paragraphs]
    assert all(EM_DASH not in p.text for p in doc.paragraphs + cells), "em dash in docx"
    for p in doc.paragraphs + cells:
        for run in p.runs:
            if not run.text.strip():
                continue
            font = run.font.name or style_value(p.style, "name")
            size = run.font.size or style_value(p.style, "size")
            assert font == "Times New Roman" and size == Pt(12), f"{font} {size}: {p.text[:60]}"


def main():
    note = build_note()
    deck = build_finals_deck()
    payload = {"notes": [note], "decks": [deck]}
    with open(PAYLOAD, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=1, ensure_ascii=False)
    save_pdf(build_docx(note))

    with open(PAYLOAD, encoding="utf-8") as fh:
        payload = json.load(fh)
    assert len(payload["notes"]) == 1 and len(payload["decks"]) == 1
    deck, note = payload["decks"][0], payload["notes"][0]
    assert len(deck["cards"]) == 200
    topics = check_deck(deck)
    check_note(note)
    check_worked_numbers(note, deck)
    pages = check_pdf(note)
    check_docx()
    print("payload", PAYLOAD)
    print("deck", len(deck["cards"]), "cards; new by topic", topics)
    print("note", len(note["content"]["sections"]), "sections;", len(note["content"]["self_check"]), "self-check items")
    print("docx", DOCX)
    print("pdf", PDF, pages, "pages")
    print("all checks passed")


main()
