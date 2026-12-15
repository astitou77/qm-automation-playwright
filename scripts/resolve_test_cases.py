#!/usr/bin/env python3
import argparse
import json

import requests
import glob
from pathlib import Path

# to run tests
#import subprocess
import pytest
# to zip reports
import zipfile
import os
import shutil

import os
import base64
import requests

from requests.auth import HTTPBasicAuth


"""
# 1. TEST CASE WITH NO RESULTS :

{
'id': 134859324, 
'url': 'https://alm-tfs.apps.ci.gc.ca/tfs/IRCC/GCMS/_apis/test/Plans/1250232/Suites/1264570/Points/134859324', 
'assignedTo': {'displayName': None, 'id': '00000000-0000-0000-0000-000000000000'}, 
'automated': False, 
'configuration': {'id': '285', 'name': 'English, Edge Chromium, STE-B, Win 11'}, 
'lastTestRun': {'id': '0'}, 
'lastResult': {'id': '0'}, 
'outcome': 'Unspecified', 
'state': 'Ready', 
'lastResultState': 'Unspecified', 
'testCase': {'id': '1264114', 'name': ' 1. TR > 1.2 TRV > Scenario #1 : [Single Applicant]', 
'url': 'https://alm-tfs.apps.ci.gc.ca/tfs/IRCC/_apis/wit/workItems/1264114', 
'webUrl': 'https://alm-tfs.apps.ci.gc.ca/tfs/web/wi.aspx?pcguid=6a2d35c3-56ca-40fe-a98a-430c97713179&id=1264114'}, 
'workItemProperties': [{'workItem': {'key': 'Microsoft.VSTS.TCM.AutomationStatus', 'value': 'Not Automated'}}, 
				    {'workItem': {'key': 'Microsoft.VSTS.TCM.AutomatedTestName', 'value': None}}, 
				    {'workItem': {'key': 'System.Title', 'value': ' 1. TR > 1.2 TRV > Scenario #1 : [Single Applicant]' }}, 
				    {'workItem': {'key': 'System.AssignedTo', 'value': None}}, 
				    {'workItem': {'key': 'System.State', 'value': 'Design'}}
				    ]
}, 


# 2. TEST CASE WITH RESULTS

{
'id': 134859336,
'url': 'https://myServer/tfs/myOrg/myProj/_apis/test/Plans/1250232/Suites/1264570/Points/134859336', 
'assignedTo': {'displayName': None, 'id': '00000000-0000-0000-0000-000000000000'}, 
'automated': False, 
'configuration': {
				'id': '285', 
				'name': 'English, Edge Chromium, STE-B, Win 11'
			}, 
'lastTestRun': {'id': '461768'}, 'lastResult': {'id': '100001'}, 
'outcome': 'Passed', 
'state': 'Completed', 
'lastResultState': 'Completed', 
'testCase': {'id': '1264198', 'name': '6. GCS > Scenario #1 : [ Grant End-To-End ]', 
'url': 'https://myServer/tfs/myOrg/_apis/wit/workItems/1264198', 
'webUrl': 'https://myServer/tfs/web/wi.aspx?pcguid=6a2d35c3-56ca-40fe-a98a-430c97713179&id=1264198'}, 
'workItemProperties': [{'workItem': {'key': 'Microsoft.VSTS.TCM.AutomationStatus', 'value': 'Not Automated'}}, 
				    {'workItem': {'key': 'Microsoft.VSTS.TCM.AutomatedTestName', 'value': None}}, 
				    {'workItem': {'key': 'System.Title', 'value': '6. GCS > Scenario #1 : [ Grant End-To-End ]'}}, 
				    {'workItem': {'key': 'System.AssignedTo', 'value': None}}, 
				    {'workItem': {'key': 'System.State', 'value': 'Design'}}
				   ], 
'lastResultDetails': {
				'duration': 1000, 
				'dateCompleted': '2026-09-13T04:40:28.283Z', 
				'runBy': {'displayName': None, 'id': '00000000-0000-0000-0000-000000000000'}
				}, 
'lastRunBuildNumber': '0'
}, 


# 3. ITEMS WE LIKE TO PICK-UP :

{'value': [
	{
	'id': 134859336,    			# <----- get this one ! #1
	'automated': False, 
	'configuration': {'name': 'English, Edge Chromium, STE-B, Win 11'}
	'outcome': 'Passed', 			# <----- get this one ! #1
	'state': 'Completed', 
	'testCase': {
				'id': '1264198',    # <----- get this one ! #2
				'name': '6. GCS > Scenario #1 : [ Grant End-To-End ]',    # <----- get this one ! #3
			  },
	'lastResultDetails': { 'duration': 1000, },
	'lastRunBuildNumber': '0'
	}, 
]}
"""

# 1. List Test Cases from Azure DevOps Test Plan Suite
def list_test_cases(org, project, pat, plan_id="1250232", suite_id="1264570"):
	ORG=org
	PROJECT=project
	PLAN_ID=plan_id
	SUITE_ID=suite_id
	PAT=pat # "t623n5mnkqlowdl5vxvnorcihowssn5is6uech3oki26iolic2dq"

	points_url = f"https://alm-tfs.apps.ci.gc.ca/tfs/{ORG}/{PROJECT}/_apis/test/Plans/{PLAN_ID}/Suites/{SUITE_ID}/points?api-version=7.0"

	# On-premise TFS requires a colon prefix before base64 encoding a PATs
	b64_token = base64.b64encode(f":{PAT}".encode("utf-8")).decode("utf-8")
	headers = {
		"Authorization": f"Basic {b64_token}",
		"Content-Type": "application/json"
	}

	response = requests.get(points_url, headers=headers, timeout=120)
	response.raise_for_status()
	data = response.json()

	# print(data)
	test_cases_list = data.get("value", [])

	# Assuming 'data' contains the list you provided
	test_suite_data = []
	for item in test_cases_list:
		# 1. Extract 'Context Point ID' of each Test Case
		case_contextPointId = item.get("id", {})                              # ex.: contextPointId=134859336

		# 2. Safely extract 'Test Case ID' & 'Test Case Name'
		testCase = item.get("testCase", {})                                   # ex.: entire dictionary above
		case_id = testCase.get("id")                                          # ex.: testCaseId=1264198
		case_name = testCase.get("name")                                      # ex.: '6. GCS > Scenario #1 : [ Grant End-To-End ]'

		# 3. Get the Configuration name, for *.env values : BROWSER, LANGUAGE, ENV, OS
		case_config = item.get("configuration", {})
		case_config_name = case_config.get("name")							  # ex.: 'English, Edge Chromium, STE-B, Win 11'
		parts = [item.strip() for item in case_config_name.split(",")]
		print(parts)		# ['English', 'Edge Chromium', 'STE-B', 'Win 11']
		language = parts[0]
		browser = parts[1]
		environment = parts[2]
		#os = parts[3]

		# 4. Save Test Plan Suite's metadatas required to run each Test Case
		if case_contextPointId and case_id and case_name:
			test_suite_data.append({
				"case_contextPointId": case_contextPointId,
				"case_id": case_id,
				"case_name": case_name,
				"language" : language,
				"browser" : browser,
				"environment" : environment,
				#"os" : os
			})

	#for item in test_suite_data:
	#	print("Context Point ID : ", item["case_contextPointId"], "\t Test case ID : ", item["case_id"], "\t Test Case Name : ", item["case_name"], "\n")

	return test_suite_data

 
# 2. Create Test Run ID
def create_test_run(org, project, pat, plan_id, suite_id, run_name, build_id=None):
    url = f"https://alm-tfs.apps.ci.gc.ca/tfs/{org}/{project}/_apis/test/runs?api-version=7.1"
    payload = {
        "name": run_name,
        "plan": {"id": int(plan_id)},
        "suite": {"id": int(suite_id)},
        "isAutomated": True,
        "state": "InProgress",
		#"owner": {"displayName": "ADNANE_STITOU"},
        "type": "VSTest",
    }
    if build_id:
        payload["build"] = {"id": int(build_id)}

    response = requests.post(url, json=payload, auth=("", pat), timeout=120)
    print(f"Create test run: {response.status_code}")
    print(response.text)
    response.raise_for_status()
    return response.json()["id"]


class AdoCollectorPlugin:
    def __init__(self):
        # Maps str(ado_id) -> {"file": str, "nodeid": str}
        self.ado_map = {}

    def pytest_collection_modifyitems(self, items):
        for item in items:
            for marker in item.iter_markers(name="ado"):
                if marker.args:
                    ado_id = str(marker.args[0])
                    self.ado_map[ado_id] = {
                        "file": str(item.fspath),
                        "nodeid": item.nodeid,
                    }

# 3. Match Azure DevOps Test Suite Case to a Playwright Test Case (if it exists)
def match_ado_to_playwright_tc_new_2(test_suite_pytest_file):
    collector = AdoCollectorPlugin()
    
    # Run Pytest collection silently without executing any tests
    pytest.main(["--collect-only", "-q", "tests/"], plugins=[collector])

    for case in test_suite_pytest_file:
        case_id = str(case["case_id"])
        print(case_id)

        match = collector.ado_map.get(case_id)
        if match:
            case["pytest_file"] = match["file"]
            # Also store the exact nodeid so you can run just this scenario (not the whole file)
            case["pytest_nodeid"] = match["nodeid"]
            case["junit_path"] = Path("results") / f"case_{case_id}.xml"
            case["junit_path"].parent.mkdir(parents=True, exist_ok=True)
        else:
            case["pytest_file"] = None
            case["pytest_nodeid"] = None
            case["junit_path"] = None
            print(f"Skipping case {case_id}: no matching pytest test found")

    return test_suite_pytest_file


# 4A. Pytest HTML Report Path Tracker/Extractor
class PathExtractorPlugin:
	def __init__(self):
		self.report_path = None

	def pytest_configure(self, config):
		# Runs after conftest.py finishes its own pytest_configure hook execution
		self.report_path = config.option.htmlpath


# 4B. Zip the HTML Report
def zip_report_folder(html_file_path):
    # 1. Clean up any literal quotes wrapping the string
    cleaned_path = html_file_path.strip("'\"")
    
    # 2. Get the specific folder path (e.g., "reports\test_1260752...")
    folder_path = os.path.dirname(cleaned_path)
    
    if not os.path.isdir(folder_path):
        raise FileNotFoundError(f"The directory {folder_path} does not exist.")
    
    # 3. Create the zip in the parent directory using the folder's path as the base name
    # append '.zip' to the base_name
    zip_output_path = shutil.make_archive(
        base_name=folder_path,  # Saves it as "reports\test_1260752..."
        format='zip',
        root_dir=folder_path    # Zips the contents inside this folder
    )
    
    # Returns the exact path to the created zip file
    return zip_output_path


# 5. Run Playwright Test Cases 1-by-1 (for now - need xdist parallel) and save outcome
def run_playwright_tc_outcome_report(test_suite_pytest_report):

	# instantiate pytest-HTML Report Path Extractor
	extractor = PathExtractorPlugin()

	for test_case in test_suite_pytest_report:
		
		pytest_file = test_case["pytest_file"]

		# if no pytest file exists ('None') for this ADO TC, skip
		if pytest_file:
			args = [pytest_file, "-q", f"--junitxml={test_case["junit_path"]}"]
			result = pytest.main(args, plugins=[extractor])

			# result = subprocess.run(cmd)
			
			print(f"Case {test_case["case_id"]} pytest exit code: {result}")

			# update outcome
			outcome = "Passed" if result == 0 else "Failed"
			test_case['outcome'] = outcome

			# update HTML report to zip/compress and attach
			report_location = extractor.report_path
			zip_location = zip_report_folder(report_location)
			test_case['report_zip'] = zip_location
			#print(f"Zip created successfully at: {zip_location}")
	
	return test_suite_pytest_report


# 6. Update ADO Test Plan Suite with outcomes/reports for each Matching Test Case that had a Playwright Pytest Script to run  
def update_ado_test_suite(org, project, pat, run_id, target_identity, test_suite_pytest_outcome, duration_ms, automated_name=None):

	for ado_test_case in test_suite_pytest_outcome:

		pytest_file = ado_test_case["pytest_file"]

		# if no pytest file exists ('None') for this ADO TC, skip
		if pytest_file:	
		# if a pytest script exists for the ADO Test Case ID, its junit results/*.xml exists ; and we can update its results to ADO
		# if(ado_test_case['junit_path']):

			ado_test_case['case_contextPointId']		# 134859322
			ado_test_case['case_id']					# '1260752'
			ado_test_case['case_name']					# '1. TR > 1.1 eTA > Scenario #1 : [eTA Eligible]'
			ado_test_case['language']					# 'English'
			ado_test_case['browser']					# 'Edge Chromium'
			ado_test_case['environment']				# 'STE-B'
			ado_test_case['pytest_file']				# 'tests\\test_1260752_eTA_auto_approval.py'
			ado_test_case['junit_path']					# WindowsPath('results/case_1260752.xml')
			ado_test_case['outcome']					# 'Passed' or 'Failed'

			url = (f"https://alm-tfs.apps.ci.gc.ca/tfs/{org}/{project}/_apis/test/runs/{run_id}/results?api-version=7.1")

			payload = [
				{
					"testPoint": { "id": str(ado_test_case['case_contextPointId']) },  # TODO : https://alm-tfs.apps.ci.gc.ca/tfs/IRCC/GCMS/_testPlans/_results?testCaseId=1264114&contextPointId=134859324
					"testCase": {"id": ado_test_case['case_id'] }, 
					"testCaseRevision": 1, 
					"testCaseTitle": ado_test_case['case_name'],  # TODO : "1. TR > 1.2 TRV > Scenario #1 : [Single Applicant]"
					"state": "Completed",
					"outcome": ado_test_case['outcome'], 
					"durationInMs": duration_ms, 
					"comment": "Executed automatically via Playwright script. See: https://alm-tfs.apps.ci.gc.ca/tfs/IRCC/GCMS/_git/qa-automation-playwright",
					"priority": 1, # 1. PRIORITY (integer: 1=High, 2=Medium, 3=Low, etc.)
					"build": { "id": run_id }, # Replace with your active Azure DevOps Build ID # 2. TESTED BUILD (Pass a reference object mapping to your pipeline build)
					"owner": target_identity, # Or pass "id": "azure-devops-user-guid"
					"runBy": target_identity, # Changes "Run By" from Unassigned
					"tester": target_identity,
				}
			]

			# Update Test Outcome in the ADO Test Plan Suite
			response = requests.post(
				url,
				json=payload,
				auth=("", pat),
				timeout=120,
			)

			# Get Test Results ID to attach HTML Report
			result_data = response.json()
			test_result_id = result_data['value'][0]['id']

			# print(result_data) :
			#
			# {'count': 1, 
			# 'value': [
				# {
				# 'id': 100000, 
				# 'project': {}, 
				# 'outcome': 'Passed', 
				# 'testRun': {'id': '462949'}, 
				# 'priority': 0, 
				# 'url': '', 
				# 'lastUpdatedBy': {'displayName': None, 'id': None}
				# }
			# ]
			# }

			ado_test_case['tc_result_id'] = test_result_id

			if ado_test_case['report_zip'] and os.path.exists(ado_test_case['report_zip']):

				# Read encoded zip file
				with open(ado_test_case['report_zip'], "rb") as f:
					encoded_zip = base64.b64encode(f.read()).decode('utf-8')

				# Setup authentication for ADO API
				auth = HTTPBasicAuth('', pat)
				headers = {"Content-Type": "application/json"}				
				# ADO Endpoint for attachments
				attachment_url = f"https://alm-tfs.apps.ci.gc.ca/tfs/{org}/{project}/_apis/test/runs/{run_id}/results/{ado_test_case['tc_result_id']}/attachments?api-version=7.1"
				# Attachment metadata and stream payload
				attachment_payload = {
					"attachmentType": "GeneralAttachment",
					"comment": f"HTML Playwright Report for Test Case {ado_test_case['case_id']}",
					"fileName": os.path.basename(ado_test_case['report_zip']),
					"stream": encoded_zip
				}
				# Post the attachment
				attach_response = requests.post(attachment_url, json=attachment_payload, auth=auth, headers=headers)
				print(f"Upload attachment for TC {ado_test_case['case_id']}: {attach_response.text}")

			print(f"Update result for case {ado_test_case['case_id']}: {response.status_code}")
			print(response.text)
			response.raise_for_status()

	complete_test_run(org, project, pat, run_id)
	return test_suite_pytest_outcome


# 7. Complete Test Run. Set Tes Plan Suite Run ID to 'Complete'
def complete_test_run(org, project, pat, run_id):
    """Updates an existing test run status to Completed."""
    url = f"https://alm-tfs.apps.ci.gc.ca/tfs/{org}/{project}/_apis/test/runs/{run_id}?api-version=7.1"
    
    payload = {
        "state": "Completed"
    }
    
    # Use PATCH (or POST, Azure DevOps supports both for this endpoint)
    response = requests.patch(url, json=payload, auth=("", pat), timeout=120)
    
    print(f"Complete test run {run_id}: {response.status_code}")
    print(response.text)
    response.raise_for_status()
    return response.json()


# MANUAL RUN :
# > python .\scripts\resolve_test_cases.py --org IRCC --project GCMS --pat t623n5mnkqlowdl5vxvnorcihowssn5is6uech3oki26iolic2dq 
#   --plan-id 12 50232 --suite-id 1264570 --run_name Adnane-Pipeline-Run --build_id 12345
if __name__ == "__main__":
	parser = argparse.ArgumentParser(description="List Azure DevOps Test Case IDs for a Test Plan suite.")
	parser.add_argument("--org", required=True)
	parser.add_argument("--project", required=True)
	parser.add_argument("--pat", required=True)
	parser.add_argument("--plan-id", required=True)
	parser.add_argument("--suite-id", required=True)
	parser.add_argument("--run_name", required=True)
	parser.add_argument("--build_id", required=True)

	parser.add_argument('--run-by-id', required=False, help="Azure DevOps User GUID")
	parser.add_argument('--run-by-name', required=False, help="Azure DevOps User Display Name")
	parser.add_argument('--run-by-email', required=False, help="Azure DevOps User Email Address")

	args = parser.parse_args()


	# 00. Create encryption key for pipeline run
	# ------------------------------------------
	from cryptography.fernet import Fernet
	KEY_FILE = "env/a_secret.key"
	def load_or_generate_key():
		# Create env directory if it doesn't exist
		os.makedirs(os.path.dirname(KEY_FILE), exist_ok=True)
		if not os.path.exists(KEY_FILE):
			key = Fernet.generate_key()
			with open(KEY_FILE, "wb") as f:
				f.write(key)
		with open(KEY_FILE, "rb") as f:
			return f.read()
	
	load_or_generate_key()


	# 000. Install Playwright Browsers
	# --------------------------------
	import subprocess
	import sys
	def install_playwright_browsers():
		print("Installing Playwright browsers...")
		try:
			# Runs 'python -m playwright install' using the current Python interpreter
			subprocess.run([sys.executable, "-m", "playwright", "install"], check=True)
			print("Playwright browsers installed successfully!")
		except subprocess.CalledProcessError as e:
			print(f"Error during installation: {e}")

	install_playwright_browsers()
	

	# 0. identify identity of person running the pipeline
	target_identity = {}

	if args.run_by_id and args.run_by_email:
		target_identity = {
			"id": args.run_by_id,
			"displayName": "Automated Pipeline" or args.run_by_name,
			"uniqueName": args.run_by_email
		}
	else:
		# Fallback configuration if pipeline variables aren't populated
		target_identity = {
			"displayName": "Python Playwright"
			# Azure DevOps might leave it unassigned if ID/UniqueName are omitted,
			# but this ensures the script doesn't crash.
		}


	# 1. Get Test Case IDs under the Test Plan requested
	# python .\scripts\resolve_test_cases.py --org IRCC --project GCMS --pat t623n5mnkqlowdl5vxvnorcihowssn5is6uech3oki26iolic2dq 
	# --plan-id 1250232 --suite-id 1264570 > test_cases.json
	test_suite_data = list_test_cases(args.org, args.project, args.pat, args.plan_id, args.suite_id)


	# 2. Create Test Run in Azure DevOps (ADO) and get the Run ID : ADO > GCMS > Test Plans > Runs
	# python .\scripts\create_test_run.py --orge IRCC --project GCMS --pat t623n5mnkqlowdl5vxvnorcihowssn5is6uech3oki26iolic2dq 
	# --plan-id 1250232 --suite-id 1264570 --run_name QM-Playwright-Tests-Run
	
	run_id = create_test_run(
		args.org,
		args.project,
		args.pat,
		args.plan_id,
		args.suite_id,
		args.run_name,
		#args.build_id or None,
	)
	print(f"Created Azure DevOps Test Run ID: {run_id}")

	# 3. match ADO test case to a Playwright test case
	test_suite_pytest_files = match_ado_to_playwright_tc_new_2(test_suite_data)
	print(test_suite_pytest_files)


	# 4. Run Pytest Test Cases, and update "outcome=['Passed', 'Failed']" values
	test_suite_pytest_outcome = run_playwright_tc_outcome_report(test_suite_pytest_files)
	print("\n\n bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb \n\n")
	print(test_suite_pytest_outcome)


	# 5. Update Results & Attach HTML Reports in the ADO Test Plan
	test_suite_pytest_attach = update_ado_test_suite( args.org, args.project, args.pat, run_id, target_identity, test_suite_pytest_outcome, 1000,)
	print(test_suite_pytest_attach)


	# 5. Attach HTML reports, # case_id, zip_path
	#upload_attachment(args.org, args.project, args.pat, args.plan_id, args.suite_id, run_id, test_suite_pytest_outcome)