from src.db import init_db, add_example

init_db()
examples = [
    ("Explain precision and recall using a spam filter example.",
     "A spam filter labels emails as spam or not spam.",
     "Precision asks: of all emails marked spam, how many really were spam? Recall asks: of all actual spam emails, how many did the filter catch? High precision means fewer legitimate emails are incorrectly blocked; high recall means fewer spam emails get through.",
     "Precision and recall are machine learning metrics. Precision is TP/(TP+FP), while recall is TP/(TP+FN). They are useful for classification."),
    ("A user asks for a simple explanation of compound interest. Explain it in two sentences.",
     "",
     "Compound interest means you earn interest on both your original money and the interest already added. Over time, this creates a snowball effect, so your savings can grow faster the longer you leave them invested.",
     "Compound interest is calculated by A = P(1+r/n)^(nt). It is a financial concept."),
    ("List three practical ways to reduce overfitting in a machine learning model.",
     "The model performs well on training data but poorly on unseen data.",
     "1. Use regularisation (such as L1 or L2) to discourage overly complex models. 2. Apply cross-validation to tune model choices against unseen folds. 3. Use early stopping or dropout where appropriate. Also keep a truly held-out test set for final evaluation.",
     "You can reduce overfitting by collecting more data, using regularization, and reducing model complexity.")
]
for item in examples:
    add_example(item[0], item[1], item[2], item[3], "Education", "Beginner")
print(f"Loaded {len(examples)} examples. Open the Streamlit app to annotate and rank them.")
