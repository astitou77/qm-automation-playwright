# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 
#                              IMPORT LIBRARIES                               #
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 

from multiprocessing.connection import Client
import re
import pytest
from playwright.sync_api import Playwright, sync_playwright, expect
# for random eye colour choice
import random
# For dummy PDFs uploads
import os
import tempfile
# For dates
import datetime
from datetime import datetime
from datetime import timedelta
#from dateutil.relativedelta import relativedelta
# For the Report Logger
import logging
logger = logging.getLogger(__name__)
# For randomized data
from faker import Faker
import regression
#logging.getLogger('faker').setLevel(logging.ERROR)
import re

# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 
#                              SCENARIOS DATA...                              #
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 

# QM-AUT : Import REGRESSION scenarios
# ------------------------------------
from regression.get_python_app_scenario1_data import get_python_app_scenario1_data

# QM-MAN : Import NEW FEATURE scenarios
# -------------------------------------
#from releases.release_39.get_scenario1_data import get_scenario1_feature_data


# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 
#                                  SCENARIOS                                  #
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 

SCENARIO_CONFIGS = [
    # (data_loader, repeat_count, base_id)
    (
        get_python_app_scenario1_data,                                      # get Test Case (TC) data inputs
        1,                                                                  # how many times to repeat this scenario
        1264185,                                                            # Azure DevOps Test Case ID to link for YAML pipeline
        "1 Python App > Regression-1 : Login to the python app",            # Test Case Title to display in the Explorer & HTML report
    ),

]

SCENARIOS = [
    pytest.param(
        data_fn(),
        run_idx,
        id=f"{base_id} [Run {run_idx + 1}/{repeat_count}]",
        marks=pytest.mark.ado(ado_id),                              # <--- For YAML pipeline to link 'ADO TC' to 'Playwright TC' Script
    )
    for data_fn, repeat_count, ado_id, base_id in SCENARIO_CONFIGS
    for run_idx in range(repeat_count)
]


# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 
#                                  LANGUAGE                                   #
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 

@pytest.mark.parametrize("scenario, run_index", SCENARIOS)
def test_python_app(page, env, step_logger, request, scenario, run_index):

    if(env.get("LANGUAGE") == "FR"):
        pytest.skip(f"Skipping test : Feature not supported in {env.get("LANGUAGE")}")
        #python_app_fr(page, env, step_logger, request, scenario)
        
    if(env.get("LANGUAGE") == "ENG"):
        #pytest.skip(f"Skipping test : Feature not supported in {env.get("LANGUAGE")}")
        python_app_eng(page, env, step_logger, request, scenario)


# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 
#                            TEST STEPS IN ENGLISH                            #
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 

def python_app_eng(page, env, step_logger, request, scenario):

    applicants_group = scenario["applicants_group"]

    # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 
    #                               HTML REPORT HOOKS                             #
    # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 

    request.node._applicants_group = applicants_group
    request.node.user_properties.extend([
        ("Environment", env.get("ENVIRONMENT", "N/A")),
        ("Browser", os.getenv("TEST_BROWSER", "N/A")),
        ("Language", env.get("LANGUAGE", "N/A")),
    ])

    # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 
    #                           TEST CASE STARTS NOW...                           #
    # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 

    for applicant_nbr, applicant in enumerate(applicants_group):
        
        # PAGE-1 : LOGIN TO THE PYTHON APP
        # -----------------------------------------------------------------------------
        page.goto(env.get("PYTHON_APP_URL_ENG"))
        page.get_by_role("textbox", name="User ID").click()
        page.get_by_role("textbox", name="User ID").fill(env.get("PYTHON_APP_USERNAME"))
        page.get_by_role("textbox", name="Password").click()
        page.get_by_role("textbox", name="Password").fill(env.get("PYTHON_APP_PASSWORD"))

        step_logger(
            title="Page-2 : TERMS & CONDITIONS",
            locator=page.get_by_role("strong"),
            expect="other stuffs",
            image_path="2 GCMS Terms & Conditions",
            page=page,
        )

        page.get_by_role("link", name="Login", exact=True).click()


        # PAGE-2 : CONTINUE RECORDING
        # -----------------------------------------------------------------------------
        page.pause()
