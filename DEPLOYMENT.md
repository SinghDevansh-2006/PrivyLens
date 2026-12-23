# Live deployment

Live app: https://privylens.streamlit.app/

Source: https://github.com/SinghDevansh-2006/PrivyLens
Platform: Streamlit Community Cloud
Branch: main
Entry point: app.py
Python: 3.12

The final existing project was deployed without changes to app.py, appearance.py, branding.py, the logo, preprocessing or fitted model/summary files. No retraining or new final-test evaluation was performed.

Cloud smoke checks observed:

- The existing yellow UI, logo and model selector loaded successfully.
- Bag Of Words classified the straightforward positive fixture as Positive and the straightforward negative fixture as Negative.
- TF-IDF loaded, showed its own validation metrics and classified the negative fixture as Negative.
- Dark mode rendered the current styled result; Light/Dark controls remained available.
- Evaluation showed the frozen BoW test accuracy of 78.3% and macro F1 0.760, explicitly distinguished from TF-IDF when selected.

Synthetic smoke inputs demonstrate operational inference only. Known difficult-review errors and the limits documented in RUN_REPORT.md still apply. Streamlit adds platform sharing/management controls; project UI source is unchanged.

The app processes submitted reviews on Streamlit's server. It does not write submitted text to disk or call an external AI service. Hosting-provider policies apply. Raw training reviews, annotations and secrets are not deployed in the repository. Community Cloud may sleep inactive apps; cold-start delay is possible.

Historical reports describing an earlier undeployed state are retained as history. This document records the current live deployment status. The Docker build and alternative hosting platforms remain unverified.
