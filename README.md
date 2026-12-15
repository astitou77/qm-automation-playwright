<div align="center">

# 🎭 QA Automation Framework (`qa-automation-playwright`) <a id="top"></a>

**A low-barrier, Python & Playwright testing utility built to empower Manual Testers, standardize Automation, and accelerate Data Creation.**

[🚀 Vision](#🚀-vision) • [👥 Squads & Contacts](#👥-qa-squads-&-contacts) • [🛠️ Setup & Requirements](#🛠️-requirements) • [▶️ Run & Debug Tests](#▶️-use-the-project) • [🤝 Contribute](#🤝-want-to-contribute?) • [🎓 Resources & Training](#🎓-learning-sessions) • [🔍 What Does QM Test?](#🔍-what-does-qm-test?)

</div>

---

## 🚀 Vision

This project bridges the gap between **Manual (`QM-MAN`)**, **Automation (`QM-AUT`)**, and **Performance (`QM-PT`)** teams—breaking traditional organizational silos into a unified Quality Management ecosystem. Powered by Python and Playwright, the framework serves as an intuitive utility that empowers manual testers, standardizes automated execution, and streamlines data preparation.

> **Why this matters for Manual Testers:** No deep coding background is required. By replacing tedious manual workflows with structured, reusable assets, you can generate test data in minutes, jump directly to the screen you need to test, and focus on high-value exploratory testing.

### ✨ Core Pillars & Visuals

| ⚡ Accelerated Navigation | 🧪 Automated Data Creation | 🎯 Low-Barrier Data-Driven Testing |
| :--- | :--- | :--- |
| Bypass long-running workflows and land directly on your target page:<br>• **Citizenship:** `45 mins` &rarr; **`6 mins`**<br>• **Express Entry:** `22 mins` &rarr; **`4 mins`**<br>• **CBSA Enforcement:** `65 mins` &rarr; **`9 mins`** | Instantly generate application records and complex test data on demand across:<br>• **Environments:** `DEV`, `STE-B`, `STG`<br>• **Languages:** English & French<br>• **Browsers:** Chrome, Edge, Firefox | Submit new test scenarios simply by providing custom inputs to override default values—drastically increasing test velocity without writing complex code. |

---

<p align="right">
  <a href="#top">Back to top ↑</a>
</p>

---

## 👥 QA Squads & Contacts

Need help with environment credentials, test data, or Pull Request reviews? Find your squad's **Technical Advisor (TA)**, **Scrum Lead**, or **Automation Support** below.

| Squad 1: Passport / Non-GCMS | Squad 2: TR / Refugee | Squad 3: PR / Citizenship | Squad 4: Automation / PT / Projects |
| :--- | :--- | :--- | :--- |
| **Mgr:** Allen Burke | **Mgr:** Allen Burke | **Mgr:** Vincent Gauvreau-Roussin | **Mgr:** Vincent Gauvreau-Roussin |
| **Tech Advisors:** Sarah, Abdel | **Tech Advisor:** Phil Ashiri | **Tech Advisors:** Jane, Sangeetha | **Tech Advisors:** Mark, Sangeetha, Adnane |
| **Squad Lead:** Julie | **Squad Lead:** Adnane | **Squad Lead:** Adnane | **Squad Lead:** Alex |
| **Auto Support:** Olex | **Auto Support:** Olex | **Auto Support:** Sophia | **Auto Support:** Sophia |
| <details><summary><strong>View Squad (9)</strong></summary>• Anabel Mancias <em>(Tester)</em><br>• Ramprasanna Raja <em>(Consultant)</em><br>• Yassin Mohamed <em>(Tester)</em><br>• Karim Kashif <em>(COOP)</em><br>• Hussein-Abdi Hussein<br>• Alberto Hirota<br>• <strong>CIBIDS:</strong> Todd, Yunfeng, Joni</details> | <details><summary><strong>View Squad (10)</strong></summary>• Marin Slavchev <em>(Tester - Shared w/ TR)</em><br>• Anil Pamnani <em>(Consultant)</em><br>• Yunfeng Deng <em>(Tester)</em><br>• Arifa Muhammad <em>(Tester)</em><br>• Amal Hussein <em>(Tester)</em><br>• Elie Maalouf <em>(Tester)</em><br>• Baljit Mann <em>(Tester)</em><br>• Joni Poulin <em>(Consultant)</em><br>• Dongmei Li <em>(Consultant)</em><br>• Vikas Sharma <em>(Consultant)</em></details> | <details><summary><strong>View Squad (11)</strong></summary>• Aamir Qadri <em>(Tester)</em><br>• Alexander Hyde <em>(Tester)</em><br>• Keyur Trivedi <em>(Tester)</em><br>• Tansin Jahan <em>(Tester)</em><br>• Maheswari Venkatesan <em>(Tester)</em><br>• Nasiri Musawir <em>(Consultant)</em><br>• Hema Gudi <em>(Consultant)</em><br>• Vaishali Jaiswal <em>(Tester)</em><br>• Raman Bindra <em>(Consultant)</em><br>• Atta Zainaldin <em>(Consultant)</em><br>• Vijay Indukuru <em>(Consultant)</em></details> | <details><summary><strong>View Squad (7)</strong></summary>• Huy Tran <em>(Tester)</em><br>• Todd Soden <em>(Tester)</em><br>• Jacob Charpentier <em>(Tester)</em><br>• Mirza Mashkoor Ahmed Baig<br>• Kugendran (Kuhan) Sabaratnam<br>• Bang Nguyen<br>• Mao Zhang</details> |

---

<p align="right">
  <a href="#top">Back to top ↑</a>
</p>

---

## 🛠️ Requirements

Complete these three one-time setup steps to get your workstation ready.

### A. Request Software

<details>
<summary><b>Step 1:</b> Click to view the IT Service Desk email template for required software</summary>
<br>

Send the following email to request installation of **Git**, **Python**, and **VS Code** on your laptop:

```text
To: IT Service Desk / Bureau de Service des TI (IRCC) <IRCC.ITServiceDesk-BureaudeServicedesTI.IRCC@cic.gc.ca>
Subject: Software Request: Git, Python, Playwright, and VS Code for [Your Name]

Hi IT Service Desk,

Please install the required software on my machine to run Playwright automation test cases.

Machine ID / Asset Tag: [Insert Asset Tag Here - ex.: NNHQ1ML1234567]

Required Software:
1. Git (Latest stable version)
2. Python 3.12+ (or Latest stable version)
3. Visual Studio Code (VS Code)

Please let me know if you need any further approvals or details.

Best regards,
[Your Name]
[Your Department/Team]
```

</details>

### B. Clone the Project Repository

<details>
<summary><b>Step 2:</b> Click to view instructions for downloading the project locally</summary>
<br>

1. **Open the Command Palette:** Launch VS Code and navigate to **View** > **Command Palette...** (or press `Ctrl+Shift+P` / `Cmd+Shift+P`).

   ![Opening the Command Palette in VS Code](<docs/README_main_project/1 - clone1.png>)

2. **Select the clone command:** Type and select **Git: Clone** from the dropdown menu.

   ![Selecting Git: Clone in VS Code](<docs/README_main_project/1 - clone2.png>)

3. **Enter the repository URL:** Paste the following URL and press **Enter**:
   ```text
   https://alm-tfs.apps.ci.gc.ca/tfs/IRCC/GCMS/_git/qa-automation-playwright
   ```
   When prompted, choose a destination folder on your local machine to save the repository.

   ![Pasting the repository URL and selecting a local directory](<docs/README_main_project/1 - clone3.png>)

</details>

### C. Confirm Your Setup Works

<details>
<summary><b>Step 3:</b> Click to view instructions for installing dependencies and saving credentials</summary>
<br>

1. **Install dependencies:** Open a new terminal in VS Code by navigating to **Terminal** > **New Terminal**. Drag and drop `setup-windows.bat` into the terminal (or run the script directly) and press **Enter**:

   ```powershell
   .\setup-windows.bat
   ```

   > **Need help?** If you are missing required tools (such as Git, Python, VS Code, or Playwright/Pytest) or encounter Git issues, contact the **IT HelpDesk** or reach out to your **Technical Advisor / Scrum Lead** listed in the [QA Squads & Contacts](#👥-qa-squads-&-contacts) table above.

2. **Configure environment credentials:** When prompted, enter your personal credentials for each target environment (e.g., `STE-B`, `STG`, or `DEV`) and Line of Business (e.g., `CIT`, `PPT`, `Asylum`, `eTA`) for which you plan to run test cases.

   ![Prompt for environment and Line of Business credentials](<docs/README_main_project/0 - requirements-batch-file1-NEW.png>)

3. **Update credentials (Optional):** If you need to update your username or password later, re-run the setup batch file in your terminal:

   ```powershell
   .\setup-windows.bat
   ```

</details>

---

<p align="right">
  <a href="#top">Back to top ↑</a>
</p>

---

## ▶️ Use the Project

### 1. Run Test Cases

<details>
<summary>Click to view step-by-step instructions for running test cases</summary>
<br>

1. **Open a new terminal:** In VS Code, navigate to **Terminal** > **New Terminal**.

   ![Opening a new terminal in VS Code](docs/README_main_project/00-first-time1.png)

2. **Run the setup script:** Execute the Windows setup batch file in the terminal:

   ```powershell
   .\setup-windows.bat
   ```

   ![Running setup-windows.bat in the terminal](docs/README_main_project/00-first-time2.png)

3. **Verify the installation:** Confirm that Git, Python, and all required modules are installed, and that the `.venv` virtual environment and encryption key are created.

   ![Confirming successful setup and virtual environment creation](docs/README_main_project/00-first-time3.png)

4. **Launch a test case:** Open the **Testing** sidebar (Test Explorer), locate your test case, and click **Run Test** (or **Debug Test**).

   ![Selecting and running a test case from Test Explorer](docs/README_main_project/00-first-time4.png)

5. **Monitor test execution:** Watch the terminal output and browser window while the test runs.

   ![Monitoring test execution progress](docs/README_main_project/00-first-time5.png)

6. **Locate the HTML report:** Once the test finishes, navigate to the output directory to retrieve the generated HTML report.

   ![Locating the generated HTML report](docs/README_main_project/00-first-time6.png)

7. **Review the test results:** Open the HTML report in your browser to inspect the test results, logs, and screenshots.

   ![Reviewing the HTML test report](docs/README_main_project/00-first-time6.png)

</details>

### 2. Debug Test Cases

<details>
<summary>Click to view step-by-step debugging instructions</summary>
<br>

1. **Set a breakpoint:** Click in the gutter next to the line number where you want the test execution to pause.
2. **Start in Debug mode:** Run your test using the Debug configuration.

   ![Setting a breakpoint and starting debug mode](<docs/README_main_project/0 - run-debug-breakpoint1.png>)

3. **Step through the code:** Use the Debug toolbar controls (such as the **Step Over** arrow) to execute the script one line at a time.

   ![Using debug controls to step over code](<docs/README_main_project/0 - run-debug-breakpoint2.png>)

4. **Observe the browser:** As each line executes (for example, navigating to the TRCloud URL on line 39), verify the action directly in the browser window.

   ![Viewing test execution results in the browser](<docs/README_main_project/0 - run-debug-breakpoint3.png>)

5. **Continue to completion:** Repeat the step-over process to monitor the test progress in Chrome until the script finishes.
6. **Inspect elements:** Open the browser's **Developer Tools** (`F12` or `Ctrl+Shift+I` / `Cmd+Option+I`) to inspect the DOM and identify UI selectors as needed.

</details>

### 3. Run the Pipeline

<details>
<summary>Click to view step-by-step instructions for running the Azure DevOps pipeline</summary>
<br>

1. **Identify your test plan details:** Navigate to **Azure DevOps** > **Test Plans** and locate the test plan you want to execute. Note the following required IDs:
   * **Test Plan ID**
   * **Test Suite ID**

   ![Locating the Test Plan ID and Test Suite ID in Azure DevOps](docs/README_main_project/7-running-pipeline1.png)

2. **Open the pipeline:** Go to **Pipelines** and select the **`qa-automation-playwright`** pipeline.

   ![Selecting the qa-automation-playwright pipeline](docs/README_main_project/7-running-pipeline2.png)

3. **Run the pipeline and review results:** Click **Run pipeline**, enter the required parameters (including your Test Plan and Test Suite IDs), and inspect the execution logs and test results once the run completes.

   ![Running the pipeline and inspecting test results](docs/README_main_project/7-running-pipeline3.png)

</details>

### 4. Set Up a New Pipeline

<details>
<summary>Click to view instructions for setting up a new pipeline</summary>
<br>

> **Coming soon:** Instructions for configuring a new Azure DevOps pipeline will be added here.

</details>

---

<!-- Replace the placeholders below with your visuals once ready -->
> 🖼️ **Visual Showcase (Coming Soon):**
> * *Speed-running test cases directly to a target screen*
> * *Running multiple test cases in parallel*
> * *Creating new test scripts immediately with Playwright Recorder*

---

<p align="right">
  <a href="#top">Back to top ↑</a>
</p>

---

## 🤝 Want to Contribute?

Follow this simple three-stage workflow to record your own test cases and share them with the team:
**1. Create a Branch & Record** &rarr; **2. Submit a Pull Request** &rarr; **3. Peer Review & Merge**

### I. Create a Local Branch & Record Test Cases

<details>
<summary>Click to view instructions for creating a branch and recording with Playwright</summary>

#### Part A: Create a Local Branch

Before making any changes or recording test cases, create a new local branch so your work remains isolated from the `main` branch.

1. **Open the branch menu:** Click on the **`main`** branch indicator in the bottom-left status bar of VS Code and select **Create new branch...**.

   ![Selecting the main branch in the VS Code status bar to create a new branch](<docs/README_main_project/2- new-branch1.png>)

2. **Name your branch:** Enter a descriptive branch name without spaces or special characters (for example, `myWorkBranch_July`) and press **Enter**.

   ![Entering a new branch name in VS Code](<docs/README_main_project/2- new-branch2.png>)

> **⚠️ Forgot to create a branch first?**
> If you already made changes while on the `main` branch, use **Git Stash** to safely move your work to a new branch without losing it:
>
> 1. **Stash your changes:** Open the Source Control panel, click the **More Actions (`...`)** menu, and select **Stash** > **Stash** to temporarily save your edits.
>
>    ![Stashing uncommitted changes in VS Code](<docs/README_main_project/2b- stash1.png>)
>
> 2. **Switch branches and pop your stash:** Create and switch to your new branch, then open the Source Control menu and select **Stash** > **Pop Latest Stash** (or choose your specific stash) to restore your changes.
>
>    ![Popping stashed changes onto the new branch](<docs/README_main_project/2b- stash2.png>)

#### Part B: Record a Test Case (TC)

1. **Open a new terminal:** In the top menu bar of VS Code, navigate to **Terminal** > **New Terminal**.
2. **Navigate to the target folder:** Change your directory to the folder where you want to save your recorded script (for example, `tests-sandbox`):

   ```powershell
   cd tests-sandbox
   ```

3. **Launch the Playwright recorder:** Run the `codegen` command and specify an output filename for your Python script:

   ```powershell
   playwright codegen -o james-doe-recording.py
   ```

   ![Launching the Playwright codegen recorder from the terminal](<docs/README_main_project/3- record-script2.png>)

4. **Record your test steps:** Two windows will open—a browser window and the **Playwright Inspector** recorder. Perform your test steps in the browser while the Inspector automatically generates the corresponding Python code.
5. **Stop and save the recording:** Once you finish your test steps, click the **Record** (Stop) button in the Playwright Inspector, then close both the browser and the Inspector windows.

   ![Stopping the Playwright recording and closing the browser](<docs/README_main_project/3- record-script3.png>)

6. **Verify the saved file:** Confirm that your new script (for example, `james-doe-recording.py`) appears inside the `tests-sandbox` folder.

</details>

### II. Submit a Pull Request (PR)

<details>
<summary>Click to view step-by-step instructions for submitting a Pull Request</summary>
<br>

1. **Stage, commit, and publish your branch:** In VS Code, stage your changes, enter a clear commit message, and click **Publish Branch** (or **Sync Changes**) to push your local branch to the remote Azure DevOps repository.

   ![Staging, committing, and publishing changes in VS Code](<docs/README_main_project/3- record-script4.png>)

2. **Locate your branch in Azure DevOps:** Open **Azure DevOps** and navigate to **Repos** > **Files**. Select your newly published branch from the branch dropdown to verify that your new script is present.

   ![Selecting the newly published branch in Azure DevOps Repos](<docs/README_main_project/4- create-pull-request1.png>)

3. **Create a Pull Request:** Click **Create a pull request** (or navigate to **Repos** > **Pull requests** > **New pull request**) to submit your branch for team review.

   ![Creating a new Pull Request in Azure DevOps](<docs/README_main_project/4- create-pull-request2.png>)

4. **Complete the PR details:** Enter a descriptive **Title** and **Description** for your changes, then link the PR to a relevant **Work Item** (such as a Task, Test Case, or Change Request) before clicking **Create**.

   > **Note:** Required reviewers are added automatically based on repository `main` branch policies. If they are not pre-populated, add your **Technical Advisor / Scrum Lead** or QA team group under the **Reviewers** field.

   ![Entering a PR title and linking a Work Item in Azure DevOps](<docs/README_main_project/4- create-pull-request3.png>)

5. **Address feedback and complete the merge:** Monitor your PR for reviewer comments and resolve any requested changes. Once **2 reviewers** approve the PR and all comments are resolved, auto-complete will merge your changes into **`main`**, making them available to the entire team.

   ![Reviewing approvals and auto-complete status on the Pull Request](<docs/README_main_project/4- create-pull-request4.png>)

</details>

### III. Review and Approve a Pull Request (Reviewers Only)

<details>
<summary>Click to view step-by-step instructions for reviewing and approving a Pull Request</summary>
<br>

> **Prerequisite:** A `qa-automation-playwright` repository administrator must add you under **[Automatically included reviewers](https://alm-tfs.apps.ci.gc.ca/tfs/IRCC/GCMS/_settings/repositories?_a=policiesMid&repo=3677463c-fc6e-4465-b1c0-530c9c4555f6&refs=refs/heads/main)** in the repository branch policies.

1. **Inspect the Pull Request in Azure DevOps:** Open the submitted Pull Request to view the added or modified files, and note the source branch name (for example, `Mahe-branch`).

   ![Viewing submitted files and source branch name in Azure DevOps PR](<docs/README_main_project/5- review-approve-pr-0.png>)

2. **Check out the remote branch in VS Code:** Open VS Code, click the branch indicator in the bottom-left status bar, and select the contributor's remote branch (for example, `origin/Mahe-branch`) to pull the code locally.

   ![Opening the branch menu in VS Code](<docs/README_main_project/5- review-approve-pr-00.png>)

   ![Checking out the remote contributor branch in VS Code](<docs/README_main_project/5- review-approve-pr-000.png>)

3. **Run and verify the test script:** Locate the submitted test script (for example, `qa-automation-playwright/tests-sandbox/mahe-venkat.py`) and run it—using **Debug** mode if necessary—to confirm it executes cleanly without errors.

   ![Running the submitted test script in VS Code](<docs/README_main_project/5- review-approve-pr-0000.png>)

4. **Submit your review decision:** Return to the Pull Request in Azure DevOps and choose one of the following actions:
   * **Request changes (Add Comments):** If you find issues or have recommendations, leave inline or general comments on the PR. Ensure all comments are addressed and marked as **Resolved** before approving.

     ![Adding review comments to a Pull Request in Azure DevOps](<docs/README_main_project/5- review-approve-pr-00000.png>)

   * **Approve the PR:** Once you are satisfied with the test script and code quality, click **Approve** in the top-right corner of the PR.

     ![Approving the Pull Request in Azure DevOps](<docs/README_main_project/4- create-pull-request4.png>)

5. **Merge and sync changes:** Once **2 reviewers** approve the Pull Request and all comments are resolved, the PR can be completed (or merged automatically via **Auto-complete**) into the **`main`** branch. Team members can then click the **Synchronize Changes** (circular arrows) icon next to **`main`** in the bottom-left corner of VS Code to pull the newly merged test cases.

   ![Synchronizing the main branch in VS Code to pull merged changes](<docs/README_main_project/5- review-approve-pr-000000.png>)

</details>

---

<p align="right">
  <a href="#top">Back to top ↑</a>
</p>

---

## 🎓 Learning Sessions

Join our weekly sessions to ask questions, see live demos, and learn best practices.

| Track | Schedule | Meeting Link / Status |
| :--- | :--- | :--- |
| **Advanced** | Fridays at **1:30 PM (EST)** | [Join MS Teams Meeting](https://teams.microsoft.com/meet/2152199273909?p=6B2KCu1j3jasgEeVWM) |
| **Basic** | Tuesdays at **1:30 PM (EST)** | <font color="red"><b>COMPLETED</b></font> — [Meeting Link](https://teams.microsoft.com/meet/229831320813835?p=1OhlU14ZmDUarhRyzP) |
| **Recordings** | On-Demand | [Watch Previous Sessions on GCdocs](https://gcdocs2.ci.gc.ca/otcs/cs.exe?func=ll&objId=664553196&objAction=browse&viewType=1) |

---

<p align="right">
  <a href="#top">Back to top ↑</a>
</p>

---

### 🔍 What does QM test?

| 📚 [QM SharePoint](https://050gc.sharepoint.com/sites/0000133/SitePages/CollabHome.aspx) | 📊 [QM Planning](https://alm-tfs.apps.ci.gc.ca/tfs/IRCC/GCMS/_dashboards/dashboard/b54e44c3-7e12-4d77-a865-cf911afcaa8c) | 📖 [QM Guide for Testers](https://050gc-my.sharepoint.com/personal/josee_guenette_cic_gc_ca/_layouts/15/Doc.aspx?sourcedoc={75eddf1e-67e8-4435-aa2b-b2bbc7406b86}&action=edit&wd=target%28Start%20Here%20-%20Commencer%20ici.one%7C3a60ef15-f03a-4deb-b520-877d188c3e7f%2FAbout%20This%20Notebook%7C1b098e7f-a442-4ffa-8ddb-42a38fee0a15%2F%29&wdorigin=NavigationUrl) |
| :---: | :---: | :---: |


<details>
<summary><big>Grants & Contributions Sytem (GCS)</big></summary>
<br>

> *Documentation and diagrams coming soon.*

</details>

<details>
<summary><big>Canadian Integrated Biometrics IDentification System (CIBIDS)</big></summary>
<br>

> *Documentation and diagrams coming soon.*

</details>

<details>
<summary><big>Citrix</big></summary>
<br>

> *Documentation and diagrams coming soon.*

</details>

<details>
<summary><big>GCDOCs</big></summary>
<br>

> *Documentation and diagrams coming soon.*

</details>



<details open>
<summary><big>GCMS and eServices</big> <font color="green"><b>[NEW]</b></font></summary>
<br>

<a href="https://alm-tfs.apps.ci.gc.ca/tfs/IRCC/GCMS/_apis/git/repositories/qa-automation-playwright/items?path=/docs/README_main_project/gcms_eServices_visual2.svg&sanitize=true" target="_blank" rel="noopener noreferrer">
  <b>📥 Download & Try Interactive Diagram</b><br><br>
  <img src="https://alm-tfs.apps.ci.gc.ca/tfs/IRCC/GCMS/_apis/git/repositories/qa-automation-playwright/items?path=/docs/README_main_project/gcms_eServices_visual2.svg&sanitize=true" alt="Click to view interactive diagram" />
</a>

</details>



<details open>
<summary><big>Documents Issued & GCMS Roles</big></summary>
<br>

![IRCC Issued Documents and GCMS Roles](docs/README_main_project/IRCC_issued_Documents_and_GCMS_Roles.png)

</details>

---

<p align="right">
  <a href="#top">Back to top ↑</a>
</p>

---
