# Topher EduHub

**Learn smarter. Discover more.**

Topher EduHub is an AI-assisted educational resource discovery prototype evolved from the SmartLearn AI Educational Resource Finder research project.

## Prototype features
- Natural-language topic search
- TF-IDF similarity ranking
- LinearSVC subject classification
- Filters and browsing for Kiswahili, History, Mathematics and Science
- Original 60-resource demonstration dataset

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy with Streamlit Community Cloud
1. Push `app.py`, `requirements.txt`, and this README to the GitHub repository.
2. Open https://share.streamlit.io/ and sign in with GitHub.
3. Select this repository and the `main` branch.
4. Set the main file path to `app.py`.
5. Deploy.

## Important limitations
This is a prototype, not a complete curriculum-aligned learning management system. Its 60 manually prepared records are demonstration resources. Similarity scores are text-matching scores, not confidence probabilities. The original notebook remains the research record for broader experiments, including Sentence Transformers and FAISS.

## Project identity
Topher EduHub — Learn smarter. Discover more.
