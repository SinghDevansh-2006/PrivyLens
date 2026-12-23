# Run PrivyLens on a Lenovo / Windows PC

These steps assume Windows 10/11, an Intel/AMD 64-bit PC, and permission to install Python. Windows has not been available for an actual launch test in this session. Test the setup on the Lenovo before your presentation.

## Download before the demonstration

1. Download the latest **PrivyLens_Revised.zip** from this chat. It includes the complete app, current fitted models, WordNet, logo, themes, notebook and reports. No separate model-artifact ZIP is required.
2. Install **64-bit Python 3.12**. The Python 3.12.10 release page provides a conventional Windows installer: https://www.python.org/downloads/release/python-31210/ . Select **Windows installer (64-bit)**, not an embeddable/source package. During setup enable **Add python.exe to PATH** and the Python launcher. Python 3.12 is chosen for the project's pinned packages; do not substitute Python 3.13+ for this setup without changing and testing dependencies.
3. Internet is required for the first package installation. Install packages on the Lenovo in advance. Once installed, classifying reviews uses the included artifacts and WordNet without internet. Live Mozilla collection and Colab need internet.

## First setup

1. Copy the ZIP to the Lenovo, right-click it and choose **Extract All**. Keep the entire extracted **PrivyLens** folder. Do not run from inside the ZIP or copy the Mac `venv` folder.
2. Open the inner folder containing **app.py**, **requirements.txt**, **appearance.py**, **branding.py**, **core.py**, **assets**, **artifacts**, **nltk_data**, and **PrivyLens.ipynb**. Keep the hidden **.streamlit** folder too.
3. Click File Explorer's address bar, type **cmd**, then press Enter. This opens Command Prompt in the correct folder.
4. Run these commands one at a time:

```bat
py -3.12 --version
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m unittest discover -s tests -v
.venv\Scripts\python.exe -m streamlit run app.py --server.address=127.0.0.1
```

The commands call the environment directly; PowerShell activation-policy changes are unnecessary. If `py` is unavailable but `python --version` shows Python 3.12, replace only the first two `py -3.12` commands with `python`.

5. Open **http://localhost:8501** if the browser does not open automatically. If port 8501 is busy, append **--server.port=8502** to the launch command and use **http://localhost:8502**.
6. Confirm the yellow welcome, logo, Light/Dark appearances and both Bag Of Words and TF-IDF choices. Try a positive, negative and empty review. If tests or artifact loading fail, resolve that before the presentation; do not silently retrain or replace dependencies on demo day.
7. Leave Command Prompt open while presenting. Stop the app with **Ctrl+C**.

## Every later launch

Open Command Prompt from the same project folder and run:

```bat
.venv\Scripts\python.exe -m streamlit run app.py --server.address=127.0.0.1
```

No notebook, Colab, model training or new collection is needed for the demonstration. The models and top validation/test values remain those already delivered.

## Google Colab

The included **PrivyLens.ipynb** is the current notebook. A local file cannot automatically replace a notebook already saved to Google Drive. Open that existing Colab file and update/save it, or upload the current notebook as a new copy and clearly distinguish it from the old one.

In Colab, the first setup cell asks for the complete latest project ZIP in a fresh runtime. Upload **PrivyLens_Revised.zip**, not the model-only ZIP. Use a supported runtime with Python 3.12 or earlier compatible with requirements; the pinned SciPy/NumPy environment is not intended for an untested Python 3.13+ runtime. If packages were imported before dependency installation, restart the session and resume setup.

The included-artifact smoke cell validates the shipped models without training. Collection/training cells are for a new experiment, not required for launch. They query current Mozilla data, use the documented fresh 60/20/20 split, and can generate different models and metrics from the delivered ClearURLs migration. Do not overwrite your presentation artifacts with a fresh run unless you intentionally want and validate that new result.

The notebook exports both model-only artifacts and, optionally, a complete project ZIP containing the uploaded current UI plus that run's artifacts. UI source is supplied by the uploaded project ZIP; notebook prose does not recreate it. Raw reviews, split manifests and private annotation files are excluded from exports.

References: https://docs.streamlit.io/get-started/installation/command-line and https://www.python.org/downloads/release/python-31210/ .
