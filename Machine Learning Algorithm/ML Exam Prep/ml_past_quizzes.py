"""Builds one AndyHub finals deck from the real SA1 and SA3 quizzes of CS0075 (Canvas review PDFs).

Answers that Canvas showed as 0/1 were fixed from the course content, because Canvas hides the key.
Fill-in-the-blank items become choices (Dawn: choice-type only).
"""
import json
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
PAYLOAD = os.path.join(os.path.dirname(os.path.dirname(HERE)), "AndyHub Export", "payload_ml_sa1_sa3.json")
SUBJECT = "Machine Learning Algorithm"
TF = ["True", "False"]

# (question, correct, wrong choices)
SA1 = [
    ("Based on the ML application table scenario, when rule complexity is simple and problem scale is large, ML application is:", "Rule-based Algorithms", ["Simple Problem", "ML Algorithms", "Manual Rules"]),
    ("Which is not true about Machine Learning?", "Enable computers to operate autonomously with explicit programming.", ["Their maintenance is much lower than a human's and costs a lot less in the long run.", "Automation by machine learning can mitigate risks caused by fatigue or inattention.", "Machines driven by algorithms designed by humans are able to learn latent rules and inherent patterns and to fulfill tasks desired by humans."]),
    ("Machine Learning is a field of study concerned with giving computers the ability to ________ without being explicitly programmed.", "Learn", ["Predict", "Store", "Compute"]),
    ("ML is a research field at the intersection of __________, artificial intelligence, and computer science.", "Statistics", ["Biology", "Physics", "Economics"]),
    ("A continuous data is:", "Quantitative", ["Qualitative"]),
    ("There is a regression variant of the k-nearest neighbors algorithm.", "True", ["False"]),
    ("In k-NN, Euclidean distance (by default) is used to choose the right distance measure.", "True", ["False"]),
    ("The 'k' in k-Nearest neighbors refers to the new closest data point.", "False", ["True"]),
    ("In k-NN, when you choose a small value of k (e.g., k=1), the model becomes more complex.", "True", ["False"]),
    ("K-nearest neighbors make a prediction for a new data point by finding the data that match from the training dataset.", "False", ["True"]),
    ("In k-NN, High Model Complexity is underfitting.", "False", ["True"]),
    ("Data reduction is a feature engineering technique.", "True", ["False"]),
    ("Number of students in the class is a sample of:", "Discrete data", ["Continuous data", "Nominal data", "Ordinal data"]),
    ("This dataset is used in the process of using the model obtained after learning for prediction.", "Test Set", ["Training and Test Set", "Training set", "Model Set"]),
    ("Based on the ML application table scenario, when rule complexity is complex and problem scale is large, ML application is:", "ML Algorithms", ["Rule-based Algorithms", "Manual Rules", "Simple Problem"]),
    ("Letters, Symbols, Words, Gender are samples of:", "Nominal data", ["Discrete data", "Ordinal data", "Continuous data"]),
    ("In k-NN, voting means for each test point, we count how many neighbors belong to a class e.g. how many belong to class 0 and how many neighbors belong to class 1.", "True", ["False"]),
    ("In k-NN, Low Model Complexity is underfitting.", "True", ["False"]),
    ("In k-NN, High Model Complexity is overfitting.", "True", ["False"]),
    ("The 'k' in k-Nearest neighbors refers to an arbitrary number of neighbors.", "True", ["False"]),
    ("In the estimation of regression model, predicting worse than the average can result in negative numbers.", "True", ["False"]),
    ("In k-NN, Low Model Complexity is overfitting.", "False", ["True"]),
    ("The larger variety of data points your data set contains, the more complex a model you can use without overfitting.", "True", ["False"]),
    ("The _____ allows the models to make informed predictions even when faced with previously unseen data.", "Generalization", ["Not in the options", "Underfit", "Overfit"]),
    ("These concepts help to understand how well a model performs: Overfitting, Underfitting, __________.", "Generalization", ["Bias", "Variance", "Regularization"]),
    ("This refers to the error resulting from sensitivity to the noise in the training data.", "Not in the options", ["Generalization", "Underfit", "Overfit"]),
    ("A model which does not capture the underlying relationship in the dataset on which it's trained.", "Underfit", ["Generalization", "Bias", "Overfit"]),
    ("Supervised algorithms address classification problems where the independent variable is categorical.", "False", ["True"]),
    ("When the model fits too closely to the training dataset, it is ___________.", "Overfit", ["Underfit", "Generalized", "Regularized"]),
    ("The 'slope' parameter is also called _______ or coefficients.", "Weight", ["Intercept", "Offset", "Bias"]),
    ("The 'offset' parameter is also called slope.", "False", ["True"]),
    ("Linear Regression is also known as Ordinal Least Squares.", "False", ["True"]),
    ("What is the full form of OLS?", "Ordinary Least Squares", ["Not in the options", "Oriented Least Squares", "Ordinal Least Squares"]),
    ("When comparing training set and test set scores, we find that we predict very accurately on the training set, but the R2 on the test set is much worse. This is a sign of underfitting.", "False", ["True"]),
    ("Regularization means explicitly restricting a model to avoid overfitting.", "True", ["False"]),
    ("The 'offset' parameter is also called ________.", "Intercept", ["Weight", "Slope", "Coefficient"]),
    ("When comparing training set and test set scores, we find that we predict very accurately on the training set, but the R2 on the test set is much worse. This is a sign of:", "Overfitting", ["Underfitting"]),
    ("In Ridge regression, if α (alpha) is lesser, the penalty becomes larger.", "False", ["True"]),
    ("Lasso uses L2 Regularization.", "False", ["True"]),
    ("In Ridge regression, if α (alpha) is larger, the penalty becomes lesser.", "False", ["True"]),
    ("Supply the missing library to import the Ridge model.\nfrom sklearn.____________ import Ridge", "linear_model", ["model_selection", "metrics", "neighbors"]),
    ("What model parameter stores the feature coefficients?", "coef_", ["intercept_", "score_", "params_"]),
    ("How many columns will be extracted by the following code?\nX = df_array[:,1:14]", "13", ["14", "12", "15"]),
    ("Which code will display the summary of features with missing values?", "missing_values_summary = df.isnull().sum()", ["missing_values_summary = df.is_NaN().sum()", "missing_values_summary = df.is_null().sum()", "missing_values_summary = df.isna().sum()"]),
    ("Supply the missing library to import R2 and MSE.\nfrom sklearn.___________ import r2_score, mean_squared_error", "metrics", ["linear_model", "model_selection", "preprocessing"]),
    ("The KNN hyperparameter that determines the number of neighbors (scikit-learn).", "n_neighbors", ["k_neighbor", "neighbors", "k"]),
    ("Which code will scale the numeric value of 'column_to_scale' attribute?", "scaler = StandardScaler()\nscaled_column = scaler.fit_transform(column_to_scale)", ["scaler = StandardScaler()\nscaled_column = scaler.FitTransform(column_to_scale)", "scaler = StandardScaler()\nscaled_column = scaler.fit(column_to_scale)", "scaler = StandardScaler()\nscaled_column = scaler.transform(column_to_scale)"]),
    ("Which code will import Linear Regression?", "from sklearn.linear_model import LinearRegression", ["from sklearn.model_selection import LinearRegression", "from sklearn.LinearRegression import Linear_Model", "from sklearn.linear_model import Regression"]),
    ("Which code will create an instance of a simple mean imputer?", "imputerMean = SimpleImputer(strategy='mean', missing_values=np.nan)", ["imputerMean = MeanImputer(strategy='mean', missing_values=np.null)", "imputerMean = MeanImputer(strategy='mean', missing_values=np.nan)", "imputerMean = SimpleImputer(strategy='mean', missing_values=np.null)"]),
    ("Which code will load the iris dataset?", "import seaborn as sns\niris = sns.load_dataset(\"iris\")", ["import seaborn as sns\niris = sns.load(\"iris\")", "import seaborn as sns\niris = sns.load_data(\"iris\")", "Not in the options"]),
]

SA3 = [
    ("What is the primary purpose of the max_depth hyperparameter in a Decision Tree?", "To limit the height of the tree and reduce overfitting", ["To increase the number of features used for splitting", "To increase Information Gain", "To determine the number of target classes"]),
    ("Information Gain is computed using which formula?", "Information Gain = Entropy(Parent) − Weighted Entropy(Children)", ["Information Gain = Weighted Entropy(Children) ÷ Entropy(Parent)", "Information Gain = Entropy(Children) − Entropy(Parent)", "Information Gain = Entropy(Parent) × Entropy(Children)"]),
    ("A decision tree that uses Gini impurity for classification.", "CART", ["ID3", "C4.5", "MARS"]),
    ("What will most likely happen if max_depth is set to a very large value?", "The model may overfit the training data", ["The model may underfit the data.", "The tree will contain only one node", "The model will ignore important features"]),
    ("In DecisionTreeClassifier(), what is the default value of random state?", "None", ["0", "1", "100"]),
    ("A node contains 10 \"Yes\" instances and 0 \"No\" instances. What is its entropy?", "0.00", ["0.50", "0.25", "1.00"]),
    ("What does the max_features hyperparameter control?", "The number of features considered when looking for the best split", ["The maximum number of output classes", "The number of samples used during training", "The maximum number of leaves in the tree"]),
    ("A Decision Tree is overfitting the training data. Which action is most likely to reduce overfitting?", "Increase min_samples_leaf", ["Increase the number of classes", "Decrease min_samples_leaf", "Increase max_depth"]),
    ("Which statement best describes the ID3 algorithm?", "It builds decision trees by selecting attributes with the highest Information Gain", ["It uses the Gini Index to select attributes", "It builds decision trees by selecting attributes with the highest entropy.", "It is mainly used for regression tasks"]),
    ("Which hyperparameter combination is most likely to produce an overfitted tree?", "max_depth = None, min_samples_leaf = 1", ["max_depth = 2, min_samples_leaf = 20", "max_depth = 3, min_samples_leaf = 10", "max_depth = 5, min_samples_leaf = 5"]),
    ("CART implement an n-ary tree.", "FALSE", ["TRUE"]),
    ("Given the Information Gains below, which attribute would ID3 choose?\nTemperature 0.12, Humidity 0.28, Wind 0.09, Outlook 0.21", "Humidity", ["Wind", "Temperature", "Outlook"]),
    ("This ensemble method works by fitting new models to the residual errors of prior models.", "Gradient Boosting", ["Pruning", "Bagging", "Random Forest"]),
    ("AdaBoost builds shallow trees known as _____.", "Decision stumps", ["Decision trees", "Random forests", "Support vectors"]),
    ("A type of SVM margin that is used when the data is linearly separable, and we don't want to have any misclassifications.", "Hard margin", ["Soft margin", "Kernel margin", "Support vector"]),
    ("In SVM, what is the default value of the gamma parameter?", "scale", ["auto", "1.0", "0.1"]),
    ("The _____ are methods that combine multiple ML models.", "Ensembles", ["Decision trees", "Kernels", "Hyperplanes"]),
    ("In random forest, this state considers all features to create different data samples.", "Bootstrapping", ["Bagging", "Boosting", "Pruning"]),
    ("Which ensemble method is applied by Random Forest?", "Bagging", ["Boosting", "Stacking", "Pruning"]),
    ("What problem of Decision Trees is primarily addressed by Random Forest?", "Overfitting due to high variance", ["Slow training speed", "High bias", "Lack of interpretability"]),
    ("Suppose we have a random forest model named rfc, which code will display its oob score?", "rfc.oob_score_", ["rfc.oob_score", "rfc.oobscore_", "oob_score_"]),
    ("The first algorithm for random decision forests was created by ________.", "Tin Kam Ho", ["Tin Kan Ho", "Tim Kan Ho", "Tim Kam Ho"]),
    ("During the training phase of Random Forest, each decision tree is trained using:", "A bootstrap sample of the training data", ["A single feature", "Only the test data", "The entire dataset without modification"]),
    ("This parameter is the random forest cross-validation method.", "oob_score", ["n_jobs", "criterion", "n_estimators"]),
    ("With reference to our notes, a common value for the number of features considered at each split in a classification problem is:", "√(Total Features)", ["log(Total Features)", "Total Features / 2", "log2(Total Features)"]),
    ("A Random Forest model experiences overfitting. Which hyperparameter adjustment is most likely to help?", "Limit max_leaf_nodes or increase min_samples_leaf", ["Set random_state to 0", "Increase max_leaf_nodes indefinitely", "Decrease n_estimators to 1"]),
    ("This parameter in the random forest determines how to split the node in each tree.", "criterion", ["n_jobs", "max_features", "n_estimators"]),
    ("What is the likely effect of increasing n_estimators from 10 to 200?", "Improves prediction stability but increases training time", ["Eliminates the need for bootstrapping", "Reduces the number of features used for training", "Decreases model accuracy significantly"]),
    ("Which hyperparameter combination is most likely to increase the predictive power of a Random Forest model?", "n_estimators=200, carefully tuned max_features", ["n_estimators= default, max_features=default", "n_jobs=-1", "random_state=42"]),
    ("The _____ reduces overfitting by averaging trees that predict well.", "Random Forest", ["Ensembles", "Decision Tree", "Gradient Boosting"]),
    ("What is the primary function of n_jobs = -1?", "Uses all available processors for computation", ["Disables parallel processing", "Uses only one processor", "Limits the model to one tree"]),
    ("What is the full form of ID3?", "Iterative Dichotomiser 3", ["Iterative Dichotometer 3", "Interactive Dichotomiser 3", "Iterative Decision Tree 3"]),
    ("What is the full form of CART?", "Classification and Regression Tree", ["Classification and Rule Tree", "Clustering and Regression Tree", "Classification and Random Tree"]),
    ("Each node in a decision tree represents __________.", "Feature (attribute)", ["State", "Class label", "Weight"]),
    ("In GBM, the ____ are updated according to the mistake rate of the training examples.", "Weights", ["Error", "Previous error", "Weak learner"]),
    ("Which hyperparameter is commonly adjusted together with learning_rate?", "n_estimators", ["test_size", "random_state", "max_features"]),
    ("During the Gradient Boosting process, which of the following changes after each iteration?", "The residuals (errors) being predicted", ["The target classes", "The original training dataset", "The input features"]),
    ("What is the primary purpose of the learning_rate parameter in a Gradient Boosting Classifier?", "To control the contribution of each tree to the final model", ["To determine the number of features used for training", "To determine the number of classes", "To select the best splitting criterion"]),
    ("In GBM, what is the default value of n_estimators?", "100", ["10", "5", "none"]),
    ("How does Gradient Boosting produce its final prediction?", "By summing the contributions of successive trees", ["By averaging all tree outputs", "By majority voting among trees", "By selecting the best-performing tree"]),
    ("What is the primary objective of Gradient Boosting during training?", "Minimize a loss function using gradient descent", ["Maximize the number of trees in the ensemble", "Randomly select training examples for each iteration", "Eliminate all residual errors in one iteration"]),
    ("In GB, what may happen when the learning_rate is set too high?", "The model may converge faster but overfit the training data", ["The model will always underfit", "The model learns too slowly", "The number of features increases automatically"]),
    ("What is the default value of gamma?", "1/n features", ["n features", "1-n features", "1"]),
    ("What is the primary goal of a Support Vector Machine (SVM)?", "To find a hyperplane that best separates different classes of data points", ["To create multiple decision trees", "To randomly group similar observations", "To minimize the number of features in a dataset"]),
    ("It computes the similarity between two data points in a transformed feature space.", "Kernel Function", ["All the given options", "Kernel method", "Kernel trick"]),
    ("Why does SVM attempt to maximize the margin?", "To improve classification confidence", ["To reduce the dimensionality of data", "To increase the number of support vectors", "To eliminate the need for kernels"]),
    ("The _____ are the data points that are closest to the hyperplane.", "Support vector", ["Margin", "Soft margin", "Hard margin"]),
    ("Which statement correctly describes the Kernel Trick?", "It computes distances in a higher-dimensional space without explicitly transforming the data.", ["It reduces the number of features in the dataset.", "It converts classification problems into regression problems.", "It selects the best support vectors automatically."]),
    ("What is the default value of the gamma hyperparameter in Scikit-learn's SVM (SVC)?", "scale", ["auto", "1.0", "0.1"]),
    ("In an n-dimensional feature space, the n is the number of features you are using to describe your target variable.", "True", ["False"]),
]


def build_deck(name, modules, items, seed):
    rnd = random.Random(seed)
    cards = []
    for question, correct, wrong in items:
        options = [correct] + wrong
        if options != TF and options != TF[::-1]:
            rnd.shuffle(options)
        else:
            options = TF
        cards.append({"type": "multiple_choice", "question": question, "correct_answer": correct,
                      "options": json.dumps(options, ensure_ascii=False), "times_missed": 0})
    return {"name": name, "subject": SUBJECT, "modules_included": modules, "cards": cards}


def main():
    assert len(SA1) == 50 and len(SA3) == 50
    deck = build_deck(
        "ML Finals Flashcards",
        "Finals: real SA1 and SA3 quiz items (M1 to M2S3)",
        SA1 + SA3,
        5,
    )
    random.Random(5).shuffle(deck["cards"])
    payload = {"notes": [], "decks": [deck]}
    assert len(payload["decks"]) == 1
    assert len(payload["decks"][0]["cards"]) == 100
    assert all(
        card["correct_answer"] in json.loads(card["options"])
        for card in payload["decks"][0]["cards"]
    )
    with open(PAYLOAD, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=1, ensure_ascii=False)
    print("wrote", PAYLOAD)


if __name__ == "__main__":
    main()
