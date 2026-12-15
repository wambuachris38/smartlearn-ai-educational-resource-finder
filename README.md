# SmartLearn AI – Educational Resource Finder

## Project Overview

SmartLearn AI is a machine-learning-powered educational resource finder that helps learners discover relevant learning materials through subject classification and semantic search.

The project demonstrates how artificial intelligence can support educational technology.

## Project Objectives

- Classify educational resources into four subjects.
- Compare machine learning classification models.
- Build a semantic search engine.
- Evaluate search relevance using learner queries.
- Analyse model errors and identify areas for improvement.

## Technologies Used

- Python
- Google Colab
- Pandas and NumPy
- Scikit-learn
- Sentence Transformers
- FAISS
- TF-IDF

## Machine Learning Models

1. Logistic Regression – baseline model.
2. LinearSVC – alternative classification model.
3. GridSearchCV – hyperparameter tuning.

Both the baseline and original SVM achieved 80% accuracy on the primary test set.

## Semantic Search

The system uses `all-MiniLM-L6-v2` to generate text embeddings and FAISS to retrieve relevant educational resources.

In a test of 10 queries:
- 8 returned clearly relevant top results.
- 1 returned a weakly related result.
- 1 returned an irrelevant result.

## Dataset

The project uses a demonstration dataset of 60 educational resources across:

- Kiswahili
- History
- Mathematics
- Science

The dataset is small and manually prepared. Results are preliminary and should not be interpreted as real-world validation.

## Project Notebook

See `SmartLearn_AI_Educational_Resource_Finder.ipynb` for the implementation, evaluation results, error analysis and project documentation.

## Future Improvements

- Expand the dataset with real educational resources.
- Improve classification performance.
- Increase semantic search coverage.
- Introduce more subjects and learning materials.
- Conduct more extensive model evaluation.

## Author

Christopher Wambua

Educational Technology | Machine Learning | Artificial Intelligence

---

*SmartLearn AI is a learning project demonstrating practical applications of machine learning and information retrieval in education.*
