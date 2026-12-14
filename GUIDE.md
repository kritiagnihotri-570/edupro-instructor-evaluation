# Step-by-step guide

## 1. Set up your computer
1. Install Python 3.12 (tick "Add to PATH"), Git and VS Code.
2. Unzip the project and open the `edupro` folder in VS Code.
3. Copy your dataset into it as `edupro.xlsx`, with sheets Teachers, Courses, Transactions.

## 2. Run it locally
Open Terminal > New Terminal:

    python -m venv .venv
    .venv\Scripts\activate          (Mac/Linux: source .venv/bin/activate)
    pip install -r requirements.txt
    streamlit run app.py

It opens at http://localhost:8501

## 3. Create the GitHub repository
1. Sign in at github.com, click **+** > **New repository**.
2. Name it `edupro-instructor-evaluation`. Do not add a README or .gitignore.
3. Choose Public or Private. If the data has real names, use Private.
4. In the VS Code terminal (replace the capitals):

    git config --global user.name "YOUR NAME"
    git config --global user.email "YOUR EMAIL"
    git init
    git add .
    git commit -m "EduPro dashboard"
    git branch -M main
    git remote add origin https://github.com/USERNAME/edupro-instructor-evaluation.git
    git push -u origin main

Sign in through the browser window if asked.

Later changes: `git add .`, `git commit -m "message"`, `git push`

## 4. Deploy on Render
1. Sign in at render.com with GitHub.
2. **New** > **Web Service**, then pick your repository.
3. Settings:
   - Language: Python 3
   - Branch: main
   - Build command: `pip install -r requirements.txt`
   - Start command: `streamlit run app.py --server.port $PORT --server.address 0.0.0.0`
   - Environment variable: `PYTHON_VERSION` = `3.12.8`
4. Click **Deploy** and wait for "Live". Copy the https link.

A free instance sleeps when idle, so open the link a minute before showing it.
The deployed link is visible to anyone who has it.

## 5. Common errors
- "Missing sheet/columns": match the names exactly to the project brief.
- "src refspec main does not match": run the commit step first.
- Deploy fails: read the Render Logs tab and check the start command.
