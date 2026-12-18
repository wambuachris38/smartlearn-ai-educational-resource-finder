# Topher EduHub

**Learn smarter. Discover more.**

Topher EduHub is an AI-assisted educational resource discovery prototype evolved from the SmartLearn AI Educational Resource Finder research project.

## Prototype features
- Natural-language topic search
- TF-IDF similarity ranking
- LinearSVC subject classification
- Filters and browsing for Kiswahili, History, Mathematics and Science
- 20 sample learning resources in the deployed app

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy with Streamlit Community Cloud
1. Open https://share.streamlit.io/ and sign in with GitHub.
2. Select this repository and the `main` branch.
3. Set the main file path to `app.py`.
4. Deploy.

## Important limitations
This is a prototype, not a complete curriculum-aligned learning management system. The deployed app currently contains 20 curated sample records. The original research notebook contains the broader 60-resource demonstration dataset and experiments, including Sentence Transformers and FAISS. Similarity scores are text-matching scores, not confidence probabilities.

## Project identity
Topher EduHub — Learn smarter. Discover more.
