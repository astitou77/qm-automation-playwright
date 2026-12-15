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


# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 
#                              SCENARIOS DATA...                              #
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 

# QM-AUT : Import REGRESSION scenarios
# ------------------------------------
from regression.get_pmap_scenario1_data import get_scenario1_regression_data

# QM-MAN : Import NEW FEATURE scenarios
# -------------------------------------
from releases.R39.get_pmap_scenario1_data import get_scenario1_feature_data


# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 
#                                  SCENARIOS                                  #
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 

SCENARIO_CONFIGS = [
    # (data_loader, repeat_count, base_id)
    (
        get_scenario1_regression_data,
        1,
        1264189,
        "2 PPT TEMPO > Regression-2 : PMAP Regular Passport - Adult",
    ),

    # CURRENT RELEASE SCENARIOS (ex.: R39)
    # -------------------------------------
    #pytest.param(
    #    get_scenario1_feature_data(),
    #    id="2 PPT PMAP > R39 Feature : CR1234567 PMAP chat utility with GCMS"
    #),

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

"""
TODO TEMPO PMAP Scenarios : 

    '''
    pytest.param(
        get_scenario1_regression_data(),
        id="2 PPT > Regression-1 : PMAP Regular Passport - Simplified Renewal"
    ),


    pytest.param(
        get_scenario1_regression_data(),
        id="2 PPT > Regression-3 : Regular Passport - Child"
    ),
    pytest.param(
        get_scenario1_regression_data(),
        id="2 PPT > Regression-4 : Groups - Create a group"
    ),
    pytest.param(
        get_scenario1_regression_data(),
        id="2 PPT > Regression-5 : Emergency travel document - Adult"
    ),
    pytest.param(
        get_scenario1_regression_data(),
        id="2 PPT > Regression-6 : Emergency travel document - Child"
    ),
    pytest.param(
        get_scenario1_regression_data(),
        id="2 PPT > Regression-7 : Handwritten emergency travel document - Adult"
    ),
    pytest.param(
        get_scenario1_regression_data(),
        id="2 PPT > Regression-8 : Handwritten emergency travel document - Child"
    ),
    pytest.param(
        get_scenario1_regression_data(),
        id="2 PPT > Regression-9 : Interim passport - Adult"
    ),
    pytest.param(
        get_scenario1_regression_data(),
        id="2 PPT > Regression-10 : Interim passport - Child"
    ),
    pytest.param(
        get_scenario1_regression_data(),
        id="2 PPT > Regression-11 : Official travel - Simplified Renewal"
    ),
    pytest.param(
        get_scenario1_regression_data(),
        id="2 PPT > Regression-11 : Official travel - Adult"
    ),
    pytest.param(
        get_scenario1_regression_data(),
        id="2 PPT > Regression-12 : Official travel - Child"
    ),
    pytest.param(
        get_scenario1_regression_data(),
        id="2 PPT > Regression-13 : Supplementary services - Lost or Stolen or Found"
    ),
    pytest.param(
        get_scenario1_regression_data(),
        id="2 PPT > Regression-14 : Supplementary services - Certified true copy"
    ),
    pytest.param(
        get_scenario1_regression_data(),
        id="2 PPT > Regression-15 : Supplementary services - Add an observation"
    ),
        pytest.param(
        get_scenario1_regression_data(),
        id="2 PPT > Regression-16 : Supplementary services - Deceased bearer"
    ),
        pytest.param(
        get_scenario1_regression_data(),
        id="2 PPT > Regression-17 : Supplementary services - Passport exchange"
    ),
        pytest.param(
        get_scenario1_regression_data(),
        id="2 PPT > Regression-18 : Supplementary services - Cancel passport"
    ),
    pytest.param(
        get_scenario1_regression_data(),
        id="2 PPT > Regression-19 : Reporting - Financial"
    ),
    pytest.param(
        get_scenario1_regression_data(),
        id="2 PPT > Regression-20 : Reporting - Operational"
    ),
    pytest.param(
        get_scenario1_regression_data(),
        id="2 PPT > Regression-21 : Message Center"
    ),
    '''
"""


# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 
#                                  LANGUAGE                                   #
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 

@pytest.mark.parametrize("scenario, run_idx", SCENARIOS)
def test_main_pmap_passport(page, env, step_logger, request, scenario, run_idx):

    if(env.get("LANGUAGE") == "FR"):
        pytest.skip(f"Skipping test : Feature not supported in {env.get("LANGUAGE")}")
        #main_pmap_passport_fr(page, env, step_logger, request, scenario)
        
    if(env.get("LANGUAGE") == "ENG"):
        #pytest.skip(f"Skipping test : Feature not supported in {env.get("LANGUAGE")}")
        main_pmap_passport_eng(page, env, step_logger, request, scenario)


# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 
#                            TEST STEPS IN ENGLISH                            #
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 


    MENU={"Search", 
          "New passport application", 
          "Supplementary services", 
          "Reporting",
          "Distribution", 
          "Message Centre - no unread"}
    
    APPLICANT_MENU="New passport application"

    NEW_PPT_APPLICATION={"Regular passport - Simplified renewal":"PpitRenewAdultSimple", 
                         "Regular passport - Adult":"PpitAdultGeneral", 
                         "Regular passport - Child":"PpitChild",

                         "Emergency TD - Adult":"EmergencyTravelAdult", 
                         "Emergency TD - Child":"EmergencyTravelChild", 

                         "Handwritten emergency TD":"HandwrittenEmergencyTravelAdult", 
                         "Handwritten emergency TD":"HandwrittenEmergencyTravelChild", 

                         "Interim passport - Adult":"InterimAdult", 
                         "Interim passport - Child":"InterimChild",

                         "Official travel - Simplified renewal":"OfficialTravelRenewal",
                         "Official travel - Adult":"OfficialTravelAdult",
                         "Official travel - Child":"OfficialTravelChild",
                         
                         "Groups - Create a group":"ppit-group"}
    
    APPLICANT_NEW_PPT_APPLICATION = "Regular passport - Adult"



def main_pmap_passport_eng(page, env, step_logger, request, scenario):

    applicants_group = scenario["applicants_group"]

    # PAGE-1 : TEMPO LOGIN
    # -----------------------------------------------------------------------------
    page.goto(env.get("PPT_TEMPO_URL"))
    page.get_by_role("textbox", name="Username  (required)").click()
    page.get_by_role("textbox", name="Username  (required)").fill(env.get("PPT_TEMPO_PMAP_USERNAME"))
    page.get_by_role("textbox", name="Password  (required)").click()
    page.get_by_role("textbox", name="Password  (required)").fill(env.get("PPT_TEMPO_PMAP_PASSWORD"))
    page.get_by_role("button", name="Login").click()

    # POP-UP : Protected-B System Use Notification
    #expect(page.get_by_role("alert")).to_contain_text("PROTECTED B")
    page.get_by_role("button", name="Continue").click()


    # PAGE-2 : WELCOME TO TEMPO
    # -----------------------------------------------------------------------------
    
    # Reopen the page with parameter '?enableSimScan=true' 
    # to allow 'Simulated/Fake' scanning of the documents next page
    page.goto(env.get("PPT_TEMPO_SCAN_SIMULATE_URL"))


    # PAGE-3 : NEW PASSPORT APPLICATION
    # -----------------------------------------------------------------------------
    page.get_by_role("link", name="New passport application").click()

    page.locator("[id=\"ApplicationMenu.PpitAdultGeneral\"]").click()

    # Attempt to close the 'Download DynamSoft' pop-up if it appears within 2seconds\
    try:
        # Set a short timeout (e.g., 2 seconds) so it fails quickly if missing
        page.locator(".dynamsoft-dialog-close").click(timeout=2000)
        print("Pop-up found and closed.")
    except TimeoutError:
        print("Pop-up did not appear, proceeding.")

    
    page.get_by_role("radio", name="5 Years").check()
    page.get_by_role("textbox", name="Date required Four digits").click()
    page.get_by_role("textbox", name="Date required Four digits").fill("2026-11-10")
    page.locator(".form-group.ng-untouched.ng-dirty > .input-container").click()
    page.locator("#dynamic-app-next-button").click()
    page.get_by_role("button", name="Scan (simulate)").click()
    page.locator("#scan-upload-delete-dialog-link-1").click()
    page.get_by_role("button", name="Yes").click()
    page.locator("#scan-upload-delete-dialog-link-1").click()
    page.get_by_role("button", name="Yes").click()
    page.pause()
    page.locator("#scan-upload-document-type-dialog-link-1").click(force=True)
    page.locator("#scan-upload-doc-type-dialog-doc-type-select").click()
    page.locator("#scan-upload-doc-type-dialog-doc-type-select").fill("pptc 040")
    page.get_by_label("PPTC 040 / PPTC 041 - Adult").click()
    page.get_by_role("button", name="Save").click()


    # PAGE-4 : PASSPORT
    # -----------------------------------------------------------------------------
    page.locator("#scan-upload-document-type-dialog-link-2").click()
    page.locator("#scan-upload-doc-type-dialog-doc-type-select").fill("prov")
    page.get_by_role("option", name="Provincial driver's license").click()
    page.get_by_role("button", name="Save").click()
    page.locator("#scan-upload-document-type-dialog-link-3").click()
    page.locator("#scan-upload-doc-type-dialog-doc-type-select").fill("birth")
    page.get_by_label("Birth certificate", exact=True).click()
    page.get_by_role("button", name="Save").click()
    page.locator("#scan-upload-document-type-dialog-link-4").click()
    page.locator("#scan-upload-doc-type-dialog-doc-type-select").click()
    page.locator("#scan-upload-doc-type-dialog-doc-type-select").fill("pptc 053")
    page.locator("span").filter(has_text="PPTC 053 - Worksheet").first.click()
    page.get_by_role("button", name="Save").click()
    page.locator("#dynamic-app-next-button").click()
    page.locator(".form-group.basic-input-container > div > .mat-mdc-form-field > .mat-mdc-text-field-wrapper > .mat-mdc-form-field-flex > .mat-mdc-form-field-infix").first.click()
    page.locator("#personal-info-names-surname-current").fill("PMAPTestOneB")
    page.locator("#personal-info-names-surname-current").press("Tab")
    page.locator("#personal-info-names-given").click()
    page.locator("#personal-info-names-given").fill("Jack")
    page.locator(".ng-untouched.ng-pristine.ng-invalid > .form-group.basic-input-container > div > .mat-mdc-form-field > .mat-mdc-text-field-wrapper > .mat-mdc-form-field-flex > .mat-mdc-form-field-infix").first.click()
    page.get_by_role("textbox", name="City or town of birth  (").fill("Ottawa")
    page.locator(".ng-untouched.ng-pristine.ng-invalid > .form-group > .input-container > .mat-mdc-form-field > .mat-mdc-text-field-wrapper > .mat-mdc-form-field-flex > .mat-mdc-form-field-infix").first.click()
    page.locator("#personal-info-date-of-birth").fill("1995-01-01")
    page.get_by_role("radiogroup", name="Sex as per form  (required)").get_by_text("Male", exact=True).click()
    page.get_by_role("radio", name="Male", exact=True).check()
    page.get_by_role("textbox", name="Mother's surname at birth  (").click()
    page.get_by_role("textbox", name="Mother's surname at birth  (").fill("PMAPMotherB")
    page.get_by_role("textbox", name="Mother's surname at birth  (").press("Tab")
    page.get_by_role("textbox", name="Email address: name@domain.").fill("mao.zhang@cic.gc.ca")
    page.get_by_role("textbox", name="Email address: name@domain.").press("Tab")
    page.locator("#contact-info-phone-country-code").fill("86")
    page.locator("#contact-info-phone-country-code").press("Tab")
    page.locator("#contact-info-phone-phone-number").click()
    page.locator("#contact-info-phone-phone-number").fill("1335556666")
    page.get_by_role("textbox", name="Postal code").click()
    page.get_by_role("textbox", name="Postal code").fill("10088")
    page.get_by_role("textbox", name="Address line 1  (required)").click()
    page.get_by_role("textbox", name="Address line 1  (required)").fill("1358 Keyn")
    page.locator(".ppit-address-city > .form-group.basic-input-container > div > .mat-mdc-form-field > .mat-mdc-text-field-wrapper > .mat-mdc-form-field-flex > .mat-mdc-form-field-infix").first.click()
    page.locator("#city_contactDetails-residential").fill("Nioriobi")
    page.locator(".ng-untouched.ng-pristine.ng-invalid > .form-group.basic-input-container > div > .mat-mdc-form-field > .mat-mdc-text-field-wrapper > .mat-mdc-form-field-flex > .mat-mdc-form-field-infix").first.click()
    page.locator("#guarantor-name-surname").fill("FRSTESTINGAdultApp")
    page.locator("#guarantor-name-surname").click()
    page.locator("#guarantor-name-given").click()
    page.locator("#guarantor-name-given").click()
    page.locator("#guarantor-name-given").fill("diffgivenname")
    page.locator("#guarantor-date-of-birth").click()
    page.locator("#guarantor-date-of-birth").fill("1984-04-06")
    page.get_by_role("textbox", name="Canadian passport number or").click()
    page.get_by_role("textbox", name="Canadian passport number or").fill("D000203XX")
    page.locator("#guarantor-applicant-relation_guarantorDetails").click()
    page.get_by_role("option", name="Friend").click()
    page.locator("#guarantor-phone-country-code").click(force=True)
    page.locator("#guarantor-phone-country-code").press("Tab")
    page.locator("#guarantor-phone-country-code_mat_lbl").click()
    page.locator("#guarantor-phone-country-code").click()
    page.locator("#guarantor-phone-country-code").fill("1")
    # page.locator("#guarantor-phone-phone-number").click()
    page.locator("#guarantor-phone-phone-number").click()
    page.locator("#guarantor-phone-phone-number").fill("(416) 235-1359")
    page.locator(".mat-mdc-form-field.full-width.ppitSelBox.mat-mdc-form-field-type-mat-input.mat-form-field-appearance-outline.mat-primary.ng-untouched > .mat-mdc-text-field-wrapper > .mat-mdc-form-field-flex > .mat-mdc-form-field-infix").click()
    page.get_by_role("combobox", name="Postal code  (required)").fill("K2M 2T6")
    page.get_by_role("option", name="2 Glenrill Pl, Kanata, ON, K2M 2T6", exact=True).click()
    page.locator(".col-lg-6 > div > .drop-down-width > esvc-select > .mat-mdc-form-field > .mat-mdc-text-field-wrapper > .mat-mdc-form-field-flex > .mat-mdc-form-field-infix").first.click()
    page.get_by_role("option", name="7", exact=True).click()
    
    page.get_by_title("Photo taken: - Calendar -").click()

    page.get_by_role("button", name="-10-01").click()
    page.get_by_role("button", name="Create photo front").click()
    page.get_by_role("button", name="Save and close").click()
    page.locator("#dynamic-app-next-button").click()
    # page.locator(".ng-untouched.ng-pristine.ng-invalid > .form-group.basic-input-container > div > .mat-mdc-form-field > .mat-mdc-text-field-wrapper > .mat-mdc-form-field-flex > .mat-mdc-form-field-infix").first.click()
    page.get_by_role("textbox", name="Document number  (required)").fill("ABC123456789")
    # page.locator("#supporting-id-issue-date0-link").click()
    # page.get_by_role("button", name="Choose month and year").click()
    # page.get_by_role("button", name="2020").click()
    # page.get_by_role("button", name="-01-01T00:00:00-05:00").click()
    # page.get_by_role("button", name="-01-01").click()
    # page.get_by_title("Date of issue").click()
    page.locator("#supporting-id-issue-date0").fill("2020-01-06")
    # page.get_by_title("Date of issue").fill("2020-01-01")
    # page.get_by_role("button", name="Choose month and year").click()
    # page.get_by_role("button", name="2030").click()
    # page.get_by_role("button", name="-01-01T00:00:00-05:00").click()
    # page.get_by_role("button", name="-01-01").click()
    page.locator("#supporting-id-expiry-date0").fill("2030-01-06")
    page.get_by_role("checkbox", name="Signature present").check()
    page.get_by_role("checkbox", name="Photo present").check()
    page.get_by_role("textbox", name="Certificate number").click()
    page.get_by_role("textbox", name="Certificate number").fill("ONT5897645")
    page.get_by_role("textbox", name="Registration number  (").click()
    page.get_by_role("textbox", name="Registration number").click()
    page.get_by_role("textbox", name="Registration number").fill("QS123456")
    page.locator("#citizenship-province-of-issue_Deceased-Citizenship-provice").click()
    page.get_by_role("option", name="Ontario").click()
    # page.locator("#citizenship-date-of-issue-link").click()
    # page.get_by_role("button", name="Choose month and year").click()
    # page.get_by_role("button", name="2003").click()
    # page.get_by_role("button", name="-01-01T00:00:00-05:00").click()
    # page.get_by_role("button", name="-01-01").click()
    page.locator("#citizenship-date-of-issue").fill("2003-01-06")
    # page.get_by_title("Date of issue (required").fill("2003-01-01")
    page.get_by_text("Registration number Province").click()
    page.locator("#dynamic-app-next-button").click()
    page.get_by_role("button", name="Payment method").click()
    page.get_by_role("option", name="Negotiable").click()
    page.get_by_role("button", name="Add payment").click()
    page.locator("#dynamic-app-next-button").click()
    page.get_by_role("button", name="Submit for processing").click()

    page.pause()