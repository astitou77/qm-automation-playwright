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
import time
#from dateutil.relativedelta import relativedelta
# For the Report Logger
import logging
logger = logging.getLogger(__name__)
# For randomized data
from faker import Faker
#logging.getLogger('faker').setLevel(logging.ERROR)


# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 
#                          IMPORT TEST DATA/INPUTS                            #
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 

# QM-AUT : Import REGRESSION scenarios
# ------------------------------------
from regression_ref.get_scenario1_data import get_scenario1_data
from regression_ref.get_scenario2_data import get_scenario2_data
from regression_ref.get_scenario3_data import get_scenario3_data
from regression_ref.get_scenario4_data import get_scenario4_data
from regression_ref.get_scenario5_data import get_scenario5_data

# QM-MAN : Import NEW FEATURE scenarios
# -------------------------------------
#from releases.release_38.get_scenario5_data import get_scenario6_data


# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 
#                                  SCENARIOS                                  #
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 

SCENARIO_CONFIGS = [
    # (data_loader, repeat_count, base_id)
    (
        get_scenario1_data,
        1,
        1264146,                                                                # ADO TC ID#
        "7 REF > Regression-1 : Individual (adult) - By Applicant",
    ),
    (
        get_scenario2_data,
        1,
        0000000,
        "7 REF > Regression-2 : Group (2 parents, 2 children) - By Applicant",
    ),
    (
        get_scenario3_data,
        1,
        0000000,
        "7 REF > Regression-3 : Individual (adult) - By Representative",
    ),
    (
        get_scenario4_data,
        1,
        0000000,
        "7 REF > Regression-4 : Group (2 parents, 2 children) - By Representative",
    ),
    (
        get_scenario5_data,
        1,
        0000000,
        "7 REF > Regression-5 : Group (18 applicants - 2 parents, 16 children) - By Representative",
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
#                              SCENARIOS DATA...                              #
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 

@pytest.mark.parametrize("scenario, run_index", SCENARIOS)
def test_main_asylum(page, env, step_logger, request, scenario, run_index):

    if(env.get("LANGUAGE") == "FR"):
        #pytest.skip(f"Skipping test : {env.get("LANGUAGE")} Language Feature is NOT supported for '7 REF-CLM' workflows")
        main_asylum_fr(page, env, step_logger, request, scenario)
        
    if(env.get("LANGUAGE") == "ENG"):
        #pytest.skip(f"Skipping test : {env.get("LANGUAGE")} Language Feature is NOT supported for '7 REF-CLM' workflows")
        main_asylum_eng(page, env, step_logger, request, scenario)


# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 
#                              SCENARIOS ENGLISH                              #
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 

def main_asylum_eng(page, env, step_logger, request, scenario):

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

        # PAGE-1 TO PAGE-8 : FOR THE HEAD OF FAMILY [FIRST APPLICANT]. NOT OTHER MEMBERS
        # -----------------------------------------------------------------------------
        if(applicant["APPLICANT_RELATION_TO_HEAD_OF_FAMILY"]=="Head of Family"):

            # PAGE-1 : LOGIN
            # -----------------------------------------------------------------------------
            page.goto(env.get("CLOUD_PORTAL_URL_ENG"))

            # Login as Client
            if(applicant["APPLICANT_LOGIN_AS"]=="Client"):
                page.get_by_role("textbox", name="Email address").click()
                page.get_by_role("textbox", name="Email address").fill(env.get("CLOUD_PORTAL_CLIENT_USERNAME"))
                page.get_by_role("textbox", name="Password").click()
                page.get_by_role("textbox", name="Password").fill(env.get("CLOUD_PORTAL_CLIENT_PASSWORD"))

            # Login as Representative
            if(applicant["APPLICANT_LOGIN_AS"]=="Representative"):
                page.get_by_role("textbox", name="Email address").click()
                page.get_by_role("textbox", name="Email address").fill(env.get("CLOUD_PORTAL_REPRESENTATIVE_USERNAME"))
                page.get_by_role("textbox", name="Password").click()
                page.get_by_role("textbox", name="Password").fill(env.get("CLOUD_PORTAL_REPRESENTATIVE_PASSWORD"))

            step_logger( title="Page-1 : LOGIN", expect="Something", actual="This thing", image_path="1 Login", page=page,)

            step_logger( title="Page-1 : LOGIN", expect="Something", actual="This thing", image_path="1 Login", page=page,)
            # logger.info("Login to Cloud Portal")

            page.get_by_role("button", name="Sign in").click()


            # PAGE-2 : TERMS & CONDITIONS
            # -----------------------------------------------------------------------------
            if(applicant["APPLICANT_TERMS_AGREEMENT"]=="Yes"):
                step_logger( title="Page-2 : Terms & Conditions", expect="Something", actual="This thing", image_path="2 Terms & Conditions", page=page,)
                page.locator("#btnIAgree").click(force=True)
            if(applicant["APPLICANT_TERMS_AGREEMENT"]=="No"):
                page.locator("#btnIDoNotAccept").click(force=True)
                page.locator("#btnExit").click(force=True)
                return
            #logger.info("Accept Terms & Conditions")


            # PAGE-3A : DELETE PREVIOUS ON-GOING REF-CLM APPLICATION(S)
            # -----------------------------------------------------------------------------
            # 1. get all rows inside the bottom table 'Continue application(s)'
            # page.wait_for_load_state("networkidle")

            """
            page.wait_for_load_state("networkidle")
            page.wait_for_timeout(500)
            page.locator("div#divApplicationOngoing div table tbody tr").first.wait_for(state="visible", timeout=8000)
            onGoingApps = page.locator("div#divApplicationOngoing div table tbody tr")
            # 2. filter on-going applications (rows) with Application type = Refugee claim
            refugee_rows = onGoingApps.filter(has=page.locator("span.responsiveHeading"), has_text="Refugee claim")
            # 3. Count how many 'Refugee claim' Apps/rows exist
            count = refugee_rows.count()
            i = count - 1
            # 4. Loop backwards (from oldest to newest) to delete safely without shifting indices
            while i >= 0:
                # Target the current row (oldest/most below) in the loop
                refugee_rows.nth(i).wait_for(state="visible", timeout=8000)
                current_row = refugee_rows.nth(i)
                
                # Locate & wait for the delete button to shows
                current_row.locator('button[id^="Grid.actionDelete_"]').wait_for(state="visible", timeout=8000)
                delete_button = current_row.locator('button[id^="Grid.actionDelete_"]')
                
                # Click the delete button
                delete_button.click()
                # delete_button.evaluate("element => element.style.display = 'none'")

                # handle the confirmation popup & Wait for the row to disappear ?
                #page.pause()
                
                page.locator("button#doDelete").wait_for(state="visible", timeout=8000)
                # if its a group application, clicking delete on 1 group member deletes all members REF-CLM apps
                group_container = page.locator("div.names-container")
                if(group_container.is_visible()):
                    item_count = group_container.locator("div.ng-star-inserted").count()
                    i = i - item_count

                #page.get_by_role("button", name="Don't delete").wait_for(state="visible", timeout=8000)
                # popup = page.get_by_role("button", name="Don't delete")
                popup = page.locator("button#doDelete")
                # popup = page.get_by_role("button", name="Yes")
                popup.click()
            """

            # PAGE-3B : HOMEPAGE - START NEW REF-CLM APPLICATION
            # -----------------------------------------------------------------------------
            page.wait_for_load_state("networkidle")
            page.wait_for_timeout(2000)

            # Confirm User Role : [ Client role ] or [ Representative role ]
            if(applicant["APPLICANT_LOGIN_AS"]=="Client"):
                # Client Users have a section 'View the applications you submitted' on the homepage
                expect(page.locator("#divApplicationSubmitted")).to_contain_text("View the applications you submitted")
            if(applicant["APPLICANT_LOGIN_AS"]=="Representative"):
                # Representative users have a section 'My Client Applications' on the homepage
                expect(page.locator("#divApplicationSubmitted")).to_contain_text("My client applications")

            step_logger( title="Page-3B : Start New Ref-Clm Application", expect="Something", actual="This thing", image_path="3 Cloud Portal Login Page", page=page,)

            page.wait_for_load_state("networkidle")
            page.wait_for_timeout(2000)

            apply_link = page.get_by_role("button", name="Make a new refugee claim or")
            apply_link.wait_for(state="attached")
            apply_link.click(force=True)
            # apply_link.dispatch_event("click")


            # PAGE-4 : MAKE A REFUGEE CLAIM IN CANADA
            # -----------------------------------------------------------------------------
            page.wait_for_load_state("networkidle")
            page.wait_for_timeout(2000)

            # Checkmark you read instructions
            page.locator("input#ackApplyingForTR_chk-input").click(force=True) 
            # Logging for the HTML Report
            step_logger( title="Page-4 : Make a refugee Claim in Canada", expect="Something", actual="This thing", image_path="4 Make a refugee Claim in Canada", page=page,)
            # Next Page
            page.get_by_role("button", name="Start application").click()


            # PAGE-5 : REPRESENTATIVE
            # -----------------------------------------------------------------------------
            page.wait_for_load_state("networkidle")
            page.wait_for_timeout(1000)

            # Based on the role of the applicant:
            #   Logged as a Client: ask if they have a Representative. 
            #   Logged as a Representative: skip this page and go to the next.
            if(applicant["APPLICANT_LOGIN_AS"]=="Client"):
                # Are you applying on behalf of someone ? As their 'Representative' ?
                page.locator(f"#usingRepresentative_radio-button-{applicant["REPRESENTATIVE"][applicant["APPLICANT_REPRESENTATIVE"]]}").click(force=True)
                # Provide Representative details IF you do have a REP
                if(applicant["APPLICANT_REPRESENTATIVE"]=="Yes"):
                    # Who are you in relation to the person you're helping ?
                    page.get_by_label("Who are you in relation to").select_option(applicant["REPRESENTATIVE_RELATIONSHIP"][applicant["APPLICANT_REPRESENTATIVE_RELATIONSHIP"]])
                    # Relationship to
                    if(applicant["APPLICANT_REPRESENTATIVE_RELATIONSHIP"]=="Other"):
                        page.get_by_role("textbox", name="Enter the relationship").click()
                        page.get_by_role("textbox", name="Enter the relationship").fill(applicant["APPLICANT_REPRESENTATIVE_RELATIONSHIP_OTHER"])
                    # Rep Last Name
                    page.get_by_role("textbox", name="Surname or last name").click()
                    page.get_by_role("textbox", name="Surname or last name").fill(applicant["APPLICANT_REPRESENTATIVE_LAST_NAME"])
                    # Rep First Name
                    page.get_by_role("textbox", name="Given name or first name").click()
                    page.get_by_role("textbox", name="Given name or first name").fill(applicant["APPLICANT_REPRESENTATIVE_FIRST_NAME"])
                    # Telephone type
                    page.locator(f"#telType_contactPhone_radio-button-{applicant["REPRESENTATIVE_TEL_TYPE"][applicant["APPLICANT_REPRESENTATIVE_TEL_TYPE"]]}").click(force=True)
                    # Rep Telephone Country
                    page.locator(f"#telLocation_contactPhone_radio-button-{applicant["REPRESENTATIVE_TEL_COUNTRY"][applicant["APPLICANT_REPRESENTATIVE_TEL_COUNTRY"]]}").click(force=True)
                    # if Telephone country not Canada/US, provide Tel. Country Code
                    if(applicant["APPLICANT_REPRESENTATIVE_TEL_COUNTRY"]=="Other"):
                        page.get_by_role("textbox", name="Country code").click()
                        page.get_by_role("textbox", name="Country code").fill(applicant["APPLICANT_REPRESENTATIVE_TEL_COUNTRY_OTHER"])
                    # Rep Telephone Number
                    page.get_by_role("textbox", name="Telephone numbers Your").click()
                    page.get_by_role("textbox", name="Telephone numbers Your").fill(applicant["APPLICANT_REPRESENTATIVE_TELEPHONE_NUMBER"])
                    # Rep Telephone Extension (optional)
                    page.get_by_role("textbox", name="Extension number (optional)").click()
                    page.get_by_role("textbox", name="Extension number (optional)").fill(applicant["APPLICANT_REPRESENTATIVE_TELEPHONE_EXTENSION"])
                    # Rep Address
                    page.get_by_role("combobox", name="Address lookup Start typing").click()
                    page.get_by_role("combobox", name="Address lookup Start typing").fill(applicant["APPLICANT_REPRESENTATIVE_ADDRESS_LOOKUP"])
                    page.get_by_role("combobox", name="Address lookup Start typing").press("s")
                    page.get_by_text(applicant["APPLICANT_REPRESENTATIVE_ADDRESS_LOOKUP"]).click()
                    # Rep Email contact
                    page.get_by_role("textbox", name="Email address", exact=True).click()
                    page.get_by_role("textbox", name="Email address", exact=True).fill(env.get("APPLICANT_REPRESENTATIVE_EMAIL"))
                    page.get_by_role("textbox", name="Confirm your email address").click()
                    page.get_by_role("textbox", name="Confirm your email address").fill(env.get("APPLICANT_REPRESENTATIVE_EMAIL"))
                # Logging into the HTML Report
                step_logger( title="Page-5 : Representative", expect="Something", actual="This thing", image_path="5 Representative", page=page,)
                # Next Page
                page.get_by_role("button", name="Save and continue").click()


            # PAGE-6 : NEW OR EXISTING REFUGEE CLAIM = NEW
            # -----------------------------------------------------------------------------
            page.locator(f"#claimedBefore_radio-button-{applicant["EXISTING_REF_CLAIM"][applicant["APPLICANT_EXISTING_REF_CLAIM"]]}").click(force=True)
            # If 
            if(applicant["APPLICANT_EXISTING_REF_CLAIM"]=="No"):
                page.locator('div[role="alertdialog"]').wait_for(state="visible", timeout=8000)
                expect(page.locator('div[role="alertdialog"]')).to_contain_text("If you choose 'Save and continue' a new claim will be created.")
            # 
            if(applicant["APPLICANT_EXISTING_REF_CLAIM"]=="Yes"):
                # Exit page 1 - existing REF-CLM ?
                page.get_by_role("button", name="Save and continue").click()

                # PAGE-6A : EXISTING REFUGEE CLAIM - INSTRUCTIONS
                # -----------------------------------------------------------------------------
                # Exit page 2 - instructions existing REF-CLM
                page.get_by_role("button", name="Save and continue").click()

                # PAGE-6B : EXISTING REFUGEE CLAIM - SEARCH - RPID [REF PROTECTION ID DOCUMENT]
                # -----------------------------------------------------------------------------
                # Refugee Protection IDentification (RPID)
                page.get_by_role("textbox", name="What is your application").click()
                page.get_by_role("textbox", name="What is your application").fill(applicant["APPLICANT_EXISTING_APPLICATION_NUMBER"])
                # Unique Client Number (UCI)
                page.get_by_role("textbox", name="What is your unique client").click()
                page.get_by_role("textbox", name="What is your unique client").fill(applicant["APPLICANT_EXISTING_UCI"])
                # Date of Birth
                page.get_by_label("Select year").select_option(str(applicant["APPLICANT_EXISTING_DATE_OF_BIRTH"].year))
                page.get_by_label("Select month").select_option(str(applicant["APPLICANT_EXISTING_DATE_OF_BIRTH"].month).zfill(2))
                page.get_by_label("Select day").select_option(str(applicant["APPLICANT_EXISTING_DATE_OF_BIRTH"].day))
                # Search REF-CLM/Asylum Claim
                page.get_by_role("button", name="Search claim").click()
                expect(page.locator("#errorContainer")).to_contain_text("your application number isn't on record, or")
                
                # !!!!!!!!!!!!!!!!!!!!!!!!!! TO CONTINUE AT A LATER TIME !!!!!!!!!!!!!!!!!!!!!!!!!!
                return

            step_logger( title="Page-6: New or Existing REF-CLM", expect="Something", actual="This thing", image_path="6 New or Existing REF-CLM", page=page,)

            page.get_by_role("button", name="Save and continue").click()
            #logger.info("NEW Refugee Claim")
            

            # PAGE-7 : YOU SELECTED - TO MAKE A NEW REFUGEE CLAIM
            # -----------------------------------------------------------------------------
            step_logger( title="Page-7 : Make a New REF-CLM", expect="Something", actual="This thing", image_path="7 Make New REF-CLM", page=page,)
            page.get_by_role("button", name="Save and continue").click()
            #logger.info("Confirm NEW REF-CLM")


            # PAGE-8 : GROUPS = YES
            # -----------------------------------------------------------------------------
            page.wait_for_load_state("networkidle")
            page.wait_for_timeout(500)

            page.locator(f"#hasGroup_radio-button-01-input").click(force=True)

            GROUP_APPLICATION = {"Yes":"01", "No":"02"}

            # Dynamically determine if the applicant is applying as a group or not, based on the number of applicants in the group.
            # set the value correctly for all group members
            if(len(applicants_group)>1):
                for i in range(len(applicants_group)):
                    applicants_group[i]["APPLICANT_GROUP_APPLICATION"] = "Yes"
            if(len(applicants_group)==1):
                for i in range(len(applicants_group)):
                    applicants_group[i]["APPLICANT_GROUP_APPLICATION"] = "No"

            page.locator(f"#hasGroup_radio-button-{GROUP_APPLICATION[applicant["APPLICANT_GROUP_APPLICATION"]]}-input").click(force=True)
            if(applicant["APPLICANT_GROUP_APPLICATION"]=="Yes"):
                page.wait_for_load_state("networkidle")
                #page.wait_for_timeout(8000)
                target_alert = page.locator('div[role="alertdialog"]').filter(has_text="To apply as a group")
                expect(target_alert).to_be_visible(timeout=8000)

            step_logger( title="Page-8 : Group Application", expect="Something", actual="This thing", image_path="8 Group Applications", page=page,)

            page.get_by_role("button", name="Save and continue").click()
            #logger.info("Start a GROUP Ref-Claim")


            # PAGE-9A : MANAGE GROUP
            # -----------------------------------------------------------------------------
            # only if its a group application, add group members
            # for single applicants, skip this page and continue to the next page
            if(applicant["APPLICANT_GROUP_APPLICATION"]=="Yes"):
                # don't go too fast
                page.wait_for_load_state("networkidle")
                page.wait_for_timeout(1500)

                # Add members of the group : Head of Family, Spouse, Son, and Daughter...etc
                for member_nbr, member in enumerate(applicants_group):
                    #logger.info(f"Add members of the group : Head of Family, Spouse, Son, and Daughter")

                    # For the 'Head of Family' applicant, the pop-up is different than for the other family members.
                    if(member["APPLICANT_RELATION_TO_HEAD_OF_FAMILY"]=="Head of Family"):
                        # Head of Family pop-up : First Name, Last Name
                        page.get_by_role("button", name="Add or edit head of family").click()
                        page.get_by_role("textbox", name="Surname or last name Write").click()
                        page.get_by_role("textbox", name="Surname or last name Write").fill(str(member["APPLICANT_LAST_NAME"]))
                        page.get_by_role("textbox", name="Given name or first name").click()
                        page.get_by_role("textbox", name="Given name or first name").fill(str(member["APPLICANT_FIRST_NAME"]))
                        page.get_by_role("button", name="Save").click()

                    # for the other family members (Spouse, Son, Daughter...etc), the pop-up is different than for the Head of Family.
                    if(member["APPLICANT_RELATION_TO_HEAD_OF_FAMILY"]!="Head of Family"):
                        # Spouse pop-up : First Name, Last Name, Relationship to Head of Family
                        page.get_by_role("button", name="Add or edit family member").click()
                        page.get_by_role("textbox", name="Surname or last name Write").click()
                        page.get_by_role("textbox", name="Surname or last name Write").fill(str(member["APPLICANT_LAST_NAME"]))
                        page.get_by_role("textbox", name="Given name or first name").click()
                        page.get_by_role("textbox", name="Given name or first name").fill(str(member["APPLICANT_FIRST_NAME"]))
                        # Relationship to Head of Family
                        page.locator("#applicantType_input").click()
                        page.locator("#applicantType_input").fill(member["APPLICANT_RELATION_TO_HEAD_OF_FAMILY"])
                        page.locator(".mat-option-text").get_by_text(member['APPLICANT_RELATION_TO_HEAD_OF_FAMILY'], exact=True).click()
                        # Save and close
                        page.get_by_role("button", name="Save").click()

                        # After the last applicant in the group is added, confirm all family members were added and continue to next page
                        if(member_nbr == len(applicants_group)-1):
                            # don't go too fast
                            page.wait_for_load_state("networkidle")
                            page.wait_for_timeout(500)

                            # Confirm All Family Members Added
                            page.get_by_role("button", name="I have added all members").click()
                            page.locator(".mat-checkbox-inner-container").click()
                            page.get_by_role("button", name="Save").click()

                            # Continue to Next Page
                            page.wait_for_load_state("networkidle")
                            page.wait_for_timeout(3000)


        # PAGE-9B : MANAGE GROUP - SELECT NEXT GROUP MEMBER
        # -----------------------------------------------------------------------------
        # only if its a group application, add group members
        # for single applicants, skip this page and continue to the next page
        if(applicant["APPLICANT_GROUP_APPLICATION"]=="Yes"):
            in_progress_icons = page.locator("p.status-icon.in-progress")
            in_progress_texts = page.locator("span.status-text", has_text="In progress")
            #expect(in_progress_icons).to_have_count(len(applicants_group)-applicant_nbr)
            #expect(in_progress_texts).to_have_count(len(applicants_group)-applicant_nbr)

            complete_icons = page.locator("p.status-icon.complete")
            complete_texts = page.locator("span.status-text", has_text="Complete")
            #expect(complete_icons).to_have_count(applicant_nbr)
            #expect(complete_texts).to_have_count(applicant_nbr)

            step_logger( title=f"Page-9A : Manage Group {applicant_nbr}", expect="Something", actual="This thing", image_path=f"9A Manage Group{applicant_nbr}", page=page,)

            page.wait_for_load_state("networkidle")
            page.wait_for_timeout(3000)

            button = page.locator(f"button#btnApplication_{applicant_nbr}")
            button.wait_for(state="visible", timeout=8000)
            button.click(force=True)
            #page.locator(f"button#btnApplication_{str(applicant_nbr)}").click(force=True)
            #logger.info("Add members of the group : Head of Family, Spouse, Son, and Daughter")


        # PAGE-10 : GROUPS PERSONAL INFORMATION
        # -----------------------------------------------------------------------------
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(5000)

        # For single (not group) applications, the applicant's first and last name are requested here. 
        # For group applications, the applicant's first and last name are requested on the previous page (9A Manage Group).
        if(applicant["APPLICANT_GROUP_APPLICATION"]=="No"):
            page.get_by_role("textbox", name="Surname or last name Write").click()
            page.get_by_role("textbox", name="Surname or last name Write").fill(str(applicant["APPLICANT_LAST_NAME"]))
            page.get_by_role("textbox", name="Given name or first name").click()
            page.get_by_role("textbox", name="Given name or first name").fill(str(applicant["APPLICANT_FIRST_NAME"]))

        # if the applicant is the spouse and they live with the Head of Family, then the spouse's DOB is auto-filled and cannot be changed. Otherwise, provide the DOB for the applicant.
        if(not(applicant["APPLICANT_RELATION_TO_HEAD_OF_FAMILY"]=="Spouse" and applicants_group[0]["APPLICANT_LIVES_WITH_SPOUSE"]=="Yes")):
            # Provide real date of Birth (DOB) for Head of Family  dateOfBirthYear_sltDateYear  dateOfBirthMonth_sltDateMonth  dateOfBirthDay_sltDateDay 
            page.get_by_label("Select year").select_option(str(applicant["APPLICANT_DOB"].year))
            page.get_by_label("Select month").select_option(str(applicant["APPLICANT_DOB"].month).zfill(2))    # month 01, 02, 03 instead of 1, 2, 3
            page.get_by_label("Select day").select_option(str(applicant["APPLICANT_DOB"].day))
                
        # Sex that is on your passport = Male, Female, Other
        page.get_by_label("Sex that is on your passport").get_by_text(applicant["APPLICANT_SEX"], exact=True).click()

        # optional : if you do not identify with sex on your passport
        page.get_by_role("textbox", name="If you do not identify with").click()
        page.get_by_role("textbox", name="If you do not identify with").fill("do not identify with above gender")

        # Gender : Male=02 Female=01 X=04
        page.locator(f"input#gender_radio-button-0{applicant['GENDER'][applicant['APPLICANT_GENDER']]}-input").click(force=True)
        
        # optional : provide gender details
        page.get_by_role("textbox", name="If you would like to provide").click()
        page.get_by_role("textbox", name="If you would like to provide").fill("like to provide these gender details")

        # Share pronouns ? YES=01 NO=02 ==> NO
        page.locator(f"#sharePronouns_radio-button-0{applicant['SHARE_PRONOUNS'][applicant['APPLICANT_SHARE_PRONOUNS']]}").click()
        
        # if Yes, Provide details ;  APPLICANT_SHARE_PRONOUNS=="1"
        if(applicant["APPLICANT_SHARE_PRONOUNS"]=="Yes"):
            page.get_by_role("textbox", name="Provide details").click()
            page.get_by_role("textbox", name="Provide details").fill("use pronouns they/them, he/him, she/her...etc")

        # Height : in centimetres="725" OR In feet-inches="726"
        page.get_by_text("In centimetres").click()
        page.locator(f"#unitForHeight_radio-button-{applicant["HEIGHT_UNITS"][applicant["APPLICANT_HEIGHT_UNITS"]]}").click()

        # if 'In centimetres' ;  # APPLICANT_HEIGHT_UNITS=="725" (In centimeters)
        if(applicant["APPLICANT_HEIGHT_UNITS"]=="In centimetres"):  
            page.get_by_role("textbox", name="Height (in centimeters)").click()
            page.get_by_role("textbox", name="Height (in centimeters)").fill(str(applicant["APPLICANT_HEIGHT_CM"]))

        # if 'In feet & inches' ; # APPLICANT_HEIGHT_UNITS=="726" (In Feet/Inch)
        if(applicant["APPLICANT_HEIGHT_UNITS"]=="In feet & inches"):   
            page.get_by_role("textbox", name="Height (feet)").click()
            page.get_by_role("textbox", name="Height (feet)").fill(str(applicant["APPLICANT_HEIGHT_FT"]))
            page.get_by_role("textbox", name="Height (inches) (optional)").click()
            page.get_by_role("textbox", name="Height (inches) (optional)").fill(str(applicant["APPLICANT_HEIGHT_IN"]))

        # Eye Color | 01 to 09 | Black, Blue, Brown, Green, Hazel, Grey, Pink, Sea Green, Other
        page.get_by_label("Eye colour").select_option(applicant["EYE_COLOUR_NAME"][applicant["APPLICANT_EYE_COLOUR_NAME"]])

        # optional : Unique Client Identifier (UCI)
        page.locator("#uciNumber_input").click()
        if(applicant["APPLICANT_UCI_OPTIONAL"] != ""):
            page.locator("#uciNumber_input").fill(applicant["APPLICANT_UCI_OPTIONAL"])
        
        step_logger( title=f"Page-10 : Personal Informations {applicant_nbr}", expect="Something", actual="This thing", image_path=f"10 Personal Informations{applicant_nbr}", page=page,)

        # Continue
        page.get_by_role("button", name="Save and continue").click()
        #logger.info("Head of family : Personal Informations")


        # PAGE-11 : OTHER IDENTITIES = NO
        # -----------------------------------------------------------------------------
        # Have or Used other names ?
        page.locator(f"#hasOtherNames_radio-button-{applicant['OTHER_NAMES'][applicant['APPLICANT_OTHER_NAMES']]}").click(force=True)
        if(applicant["APPLICANT_OTHER_NAMES"]=="Yes"):
            # POP-UP Add other names > 
            page.get_by_role("button", name="Add Other names you have used").click()
            page.locator(f"#nameType_radio-button-{applicant['OTHER_NAME_TYPE'][applicant['APPLICANT_OTHER_NAME_TYPE']]}").click(force=True)
            # POP-UP Add other names >
            page.get_by_role("textbox", name="Surname or last name").click()
            page.get_by_role("textbox", name="Surname or last name").fill(applicant["APPLICANT_OTHER_LAST_NAME"])
            # POP-UP Add other names >
            page.get_by_role("textbox", name="Given name or first name").click()
            page.get_by_role("textbox", name="Given name or first name").fill(applicant["APPLICANT_OTHER_FIRST_NAME"])
            if(applicant["APPLICANT_OTHER_NAME_USED"]):
                # POP-UP Add other names > I currently use this name ?
                page.locator(".mat-checkbox-inner-container").click()
            # POP-UP Add other names > Save & Close POP-UP !
            page.get_by_role("button", name="Save").click()

        # don't go too fast ;)
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(500)

        # Have another Date of Birth (DOB) ?
        page.locator(f"#hadAnotherDateOfBirth_radio-button-{applicant['OTHER_DOB'][applicant["APPLICANT_OTHER_DOB"]]}").click(force=True)
        if(applicant["APPLICANT_OTHER_DOB"]=="Yes"):
            # Other Date of Birth ?
            page.get_by_label("Select year").select_option(str(applicant["APPLICANT_OTHER_DOB_DATE"].year))
            page.get_by_label("Select month").select_option(str(applicant["APPLICANT_OTHER_DOB_DATE"].month).zfill(2))
            page.get_by_label("Select day").select_option(str(applicant["APPLICANT_OTHER_DOB_DATE"].day))
            for item in applicant["APPLICANT_OTHER_DOB_LINKED_NAMES"]:
                page.get_by_role("combobox", name="This date of birth is").click()
                page.locator("span.dropdown-option").filter(has_text=str(item)).click()

        step_logger( title=f"Page-11 : Other identities {applicant_nbr}", expect="Something", actual="This thing", image_path=f"11 Other identities {applicant_nbr}", page=page,)

        page.get_by_role("button", name="Save and continue").click()
        #logger.info("Other identities : NO")


        # PAGE-12 : CONTACT INFORMATION
        # -----------------------------------------------------------------------------
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(500)

        # if the head of family said in their Page-16 they live with their spouse. Address is pre-populated for the spouse
        if(not(applicant["APPLICANT_RELATION_TO_HEAD_OF_FAMILY"]=="Spouse" and applicants_group[0]["APPLICANT_LIVES_WITH_SPOUSE"]=="Yes")):
            # Address Lookup : in Canada 
            page.get_by_role("combobox", name="Address lookup Start typing").click()
            page.get_by_role("combobox", name="Address lookup Start typing").fill("238 Rue Lyse-daniel")
            #page.get_by_role("combobox", name="Address lookup Start typing").press_sequentially("238 Rue Lyse-daniel", delay=100)
            #page.get_by_role("combobox", name="Address lookup Start typing").click()
            page.get_by_role("combobox", name="Address lookup Start typing").press("s")
            page.locator("mat-option span.mat-option-text").wait_for(state="visible", timeout=8000)
            page.locator("mat-option span.mat-option-text").click()

            # Date you started living at this address, mailing/residential address, past home address
            page.get_by_label("Select year").select_option("2014") #str(applicant["APPLICANT_CONTACT_ADDRESS_START_DATE"].year)
            page.get_by_label("Select month").select_option("01") # str(applicant["APPLICANT_CONTACT_ADDRESS_START_DATE"].month).zfill(2)
            page.get_by_label("Select day").select_option("1") # str(applicant["APPLICANT_CONTACT_ADDRESS_START_DATE"].day)

        # ????????????????????? WAIT TIME ???????
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(1000)

        # if the date you started living at your current address is less than 10years ago, provide your other addresses in last 10yrs
        # and ((datetime.date.today().year - applicants_group[0]["APPLICANT_CONTACT_ADDRESS_START_DATE"].year) < 10)
        #if(not(applicant["APPLICANT_RELATION_TO_HEAD_OF_FAMILY"]=="Spouse" and applicants_group[0]["LIVES_WITH_SPOUSE"]=="Yes")):
        if((datetime.today().year - applicant["APPLICANT_CONTACT_ADDRESS_START_DATE"].year) < 10): # datetime.date.today()
            # Add past address POP-UP >
            page.get_by_role("button", name="Add Past home address").click()
            # Add past address POP-UP > Country or territory
            page.get_by_role("combobox", name="Country or territory undefined").click()
            page.get_by_role("combobox", name="Country or territory undefined").fill(applicant["APPLICANT_CONTACT_ADDRESS_COUNTRY"])
            page.get_by_text(applicant["APPLICANT_CONTACT_ADDRESS_COUNTRY"]).click()
            # Add past address POP-UP > Street address
            page.get_by_role("textbox", name="Street address Enter the").click()
            page.get_by_role("textbox", name="Street address Enter the").fill(applicant["APPLICANT_CONTACT_ADDRESS_STREET"])
            # Add past address POP-UP > City or town
            page.get_by_role("textbox", name="City or town").click()
            page.get_by_role("textbox", name="City or town").fill(applicant["APPLICANT_CONTACT_ADDRESS_CITY"])
            # Add past address POP-UP > Other address details (optional)
            page.get_by_role("textbox", name="Other address details Enter").click()
            page.get_by_role("textbox", name="Other address details Enter").fill(applicant["APPLICANT_CONTACT_ADDRESS_DETAILS"])
            # Add past address POP-UP > Postal code (optional)
            page.get_by_role("textbox", name="Postal code (optional)").click()
            page.get_by_role("textbox", name="Postal code (optional)").fill(applicant["APPLICANT_CONTACT_ADDRESS_POSTAL"])
            # Add past address POP-UP > Date started living at the address
            page.get_by_role("group", name="* Date you started living at").get_by_label("Select year").select_option(str(applicant["APPLICANT_CONTACT_ADDRESS_DATE_START"].year))
            page.get_by_role("group", name="* Date you started living at").get_by_label("Select month").select_option(str(applicant["APPLICANT_CONTACT_ADDRESS_DATE_START"].month).zfill(2))
            # Add past address POP-UP > Date stopped living at address
            page.get_by_role("group", name="* Date you stopped living at").get_by_label("Select year").select_option(str(applicant["APPLICANT_CONTACT_ADDRESS_DATE_END"].year))
            page.get_by_role("group", name="* Date you stopped living at").get_by_label("Select month").select_option(str(applicant["APPLICANT_CONTACT_ADDRESS_DATE_END"].month).zfill(2))
            # Add past address POP-UP > Status in this country
            page.get_by_label("Status in this country or").select_option(applicant["CONTACT_STATUS_IN_COUNTRY"][applicant["APPLICANT_CONTACT_STATUS_IN_COUNTRY"]])
            # Add past address POP-UP > Save Past Address
            page.get_by_role("button", name="Save").click()

        # don't go too fast !
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(1000)

        # Mailing Address same as residential address ?
        #page.locator(f"input#mailingAddressSameAs_radio-button-{applicant['MAILING_ADDRESS'][applicant['APPLICANT_MAILING_RESIDENTIAL_SAME']]}-input").scroll_into_view_if_needed()
        page.locator(f"input#mailingAddressSameAs_radio-button-{applicant['MAILING_ADDRESS'][applicant['APPLICANT_MAILING_RESIDENTIAL_SAME']]}-input").click(force=True)
        if(applicant["APPLICANT_MAILING_RESIDENTIAL_SAME"]=="No"):
            page.wait_for_load_state("networkidle")
            page.wait_for_timeout(1000)
            page.locator(f"#mailingAddressSameAs_radio-button-{applicant['MAILING_ADDRESS'][applicant['APPLICANT_MAILING_RESIDENTIAL_SAME']]}-input").scroll_into_view_if_needed()
            page.locator(f"#mailingAddressSameAs_radio-button-{applicant['MAILING_ADDRESS'][applicant['APPLICANT_MAILING_RESIDENTIAL_SAME']]}-input").click(force=True)
            page.locator("input#cpAddress_mailingAddress").click(force=True)
            page.locator("input#cpAddress_mailingAddress").fill("234 lyse-daniel")
            page.locator("input#cpAddress_mailingAddress").press("s")
            page.locator("div#cdk-overlay-11.cdk-overlay-pane").click()

        # Applicant Email
        page.get_by_role("textbox", name="Email address Your email").click()
        page.get_by_role("textbox", name="Email address Your email").fill(env.get("APPLICANT_EMAIL"))
        page.get_by_role("textbox", name="Confirm your email address").click()
        page.get_by_role("textbox", name="Confirm your email address").fill(env.get("APPLICANT_EMAIL"))

        # Consent to communicate with IRB by Electronic E-mail (not writing/physical Mail)
        page.locator(f"input#emailConsent_radio-button-{applicant['CONSENT_IRB_EMAIL'][applicant['APPLICANT_CONSENT_IRB_EMAIL']]}-input").click(force=True)
        if(applicant["APPLICANT_CONSENT_IRB_EMAIL"]=="Yes"):
            # Add Telephone POP-UP > 
            page.get_by_role("button", name="Add Telephone numbers").click()
            # Add Telephone POP-UP > Telephone type
            TELEPHONE_TYPE={"Residential": "01", "Cellular": "02", "Other": "05"}
            page.locator(f"#telType_telNumContactInfo_lbl input#telType_telNumContactInfo_radio-button-{TELEPHONE_TYPE["Residential"]}-input.mat-radio-input").click(force=True)
            # Add Telephone POP-UP > Telephone number country or territory
            TELEPHONE_LOCATION={"Canada or the US": "01", "Other": "02"}
            page.locator(f"input#telLocation_telNumContactInfo_radio-button-{TELEPHONE_LOCATION["Canada or the US"]}-input").click(force=True)
            # Add Telephone POP-UP > Telephone numbers (no spaces or dashes)
            page.locator("input#telNumber_telNumContactInfo").click()
            page.locator("input#telNumber_telNumContactInfo").fill("8199308209")
            # Add Telephone POP-UP > Telephone Extension number (optional)
            page.locator("input#telExt_telNumContactInfo").click()
            page.locator("input#telExt_telNumContactInfo").fill("1234")
            # Add Telephone POP-UP > Save Telephone Contact
            page.get_by_role("button", name="Save").click()

        step_logger( title=f"Page-12 : contact informations {applicant_nbr}", expect="Something", actual="This thing", image_path=f"12 contact information {applicant_nbr}", page=page,)

        # Save and continue application
        page.get_by_role("button", name="Save and continue").click()


        # PAGE-13 : LANGUAGE
        # -----------------------------------------------------------------------------
        # Native or preferred language
        page.locator("common-refugee-form-label").filter(has_text="* What is your native or").locator("mat-icon").click()
        page.locator(".mat-form-field-infix").first.click()
        page.get_by_role("combobox", name="What is your native or").fill("Ukrainian")
        page.get_by_text("Ukrainian").click()
        # Language to contact you : ENG or FR
        page.locator("#preferToCommunicateIn_radio-button-01-input").click(force=True)
        # Language to use during interview ? 
        page.locator("#interviewLanguage_input").click()
        page.locator("#interviewLanguage_input").fill("English")
        page.locator(".mat-option-text").get_by_text("English", exact=True).click()
        # where would you like your interview to take place ?
        page.locator("#preferredInterviewPlace_input").click()
        page.locator("#preferredInterviewPlace_input").fill("Montreal Immigration")
        page.locator(".mat-option-text").get_by_text("Montreal Immigration", exact=True).click()
        #page.get_by_text(applicant["APPLICANT_INTERVIEW_LOCATION"]).click()

        step_logger( title=f"Page-13 : Language {applicant_nbr}", expect="Something", actual="This thing", image_path=f"13 Language {applicant_nbr}", page=page,)

        # Save and continue application
        page.get_by_role("button", name="Save and continue").click()


        # PAGE-14 : NATIONALITY AND IDENTITY DOCUMENT
        # -----------------------------------------------------------------------------
        # Country or territory where you were born
        if(not(applicant["APPLICANT_RELATION_TO_HEAD_OF_FAMILY"]=="Spouse" and applicants_group[0]["APPLICANT_LIVES_WITH_SPOUSE"]=="Yes")):
            page.get_by_role("combobox", name="Country or territory where").click()
            page.get_by_role("combobox", name="Country or territory where").fill("uk")
            page.get_by_text("Ukraine").click()
        # City or town where you were born
        page.get_by_role("textbox", name="City or town where you were").click()
        page.get_by_role("textbox", name="City or town where you were").fill("Kiev")
        # Country of persecution
        page.get_by_role("combobox", name="What is your country of").click()
        page.get_by_role("combobox", name="What is your country of").fill("Ukraine")
        page.locator(".mat-option-text").get_by_text("Ukraine", exact=True).click()

        # Citizenship countries POP-UP > 
        page.get_by_role("button", name="Add Countries or territories").click()
        # Citizenship countries POP-UP > country of citizenship
        page.get_by_role("combobox", name="Country or territory of").click()
        page.get_by_role("combobox", name="Country or territory of").fill("ukr")
        page.get_by_label("Country or territory of citizenship", exact=True).get_by_text("Ukraine").click()
        # Citizenship countries POP-UP > How you became citizen
        page.locator("#typeOfCitizenship_select").select_option(applicant["HOW_BECAME_CITIZEN"][applicant["APPLICANT_HOW_BECAME_CITIZEN"]])
        # Citizenship countries POP-UP > Present status in the country or territory
        page.get_by_label("Present status in the country").select_option(applicant["STATUS_IN_COUNTRY"][applicant["APPLICANT_STATUS_IN_COUNTRY"]])
        page.get_by_role("button", name="Save").click()

        # Countries where you hold Permanent Resident status
        page.locator(f"#heldPRStatus_radio-button-{applicant['ADD_PR_COUNTRIES'][applicant['APPLICANT_ADDITIONAL_PR_COUNTRIES']]}").click()
        if(applicant["APPLICANT_ADDITIONAL_PR_COUNTRIES"]=="Yes"):
            page.locator("input#otherPRCountry_input").fill("Ukraine")
            page.get_by_label("Ukraine", exact=True).get_by_text("Ukraine").click()

        # don't go too quick
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(2000)
        
        # Do you have valid Nationality Identity document ?
        page.locator(f"#haveValidNationalID_radio-button-{applicant['HAS_NATIONAL_ID_DOC'][applicant['APPLICANT_HAS_ID_DOC']]}-input").click(force=True)
        if(applicant["APPLICANT_HAS_ID_DOC"]=="Yes"):
            # Add National Identity Document POP-UP >
            page.get_by_role("button", name="Add National identity").click()
            # Add National Identity Document POP-UP > Country
            page.get_by_role("combobox", name="Country or territory that").click()
            page.get_by_role("combobox", name="Country or territory that").fill("ukr")
            page.get_by_label("Country or territory that issued this document", exact=True).get_by_text("Ukraine").click()
            # Add National Identity Document POP-UP > Document Number
            page.get_by_role("textbox", name="National identity document").click()
            page.get_by_role("textbox", name="National identity document").fill("UKR12345")
            # Add National Identity Document POP-UP > (optional) Date of issue
            page.get_by_role("group", name="Date of issue  (optional)").get_by_label("Select year").select_option("2020")
            page.get_by_role("group", name="Date of issue  (optional)").get_by_label("Select month").select_option("01")
            page.get_by_role("group", name="Date of issue  (optional)").get_by_label("Select day").select_option("1")
            # Add National Identity Document POP-UP > (optional) Date of expiry
            page.get_by_role("group", name="Date of expiry  (optional)").get_by_label("Select year").select_option("2030")
            page.get_by_role("group", name="Date of expiry  (optional)").get_by_label("Select month").select_option("01")
            page.get_by_role("group", name="Date of expiry  (optional)").get_by_label("Select day").select_option("1")
            # Add National Identity Document POP-UP > Where is the original copy of this document ?
            # Add National Identity Document POP-UP > Reason you don't have the National ID doc with you
            if(applicant["NATIONAL_ID_DOC_WHEREABOUTS"][applicant["APPLICANT_NATIONAL_ID_DOC_WHEREABOUTS"]] in ("719", "721")):
                # What happened to your National ID Doc ? IRCC/CBSA/Lost...
                page.locator(f"#originalDocHolder_radio-button-{applicant['NATIONAL_ID_DOC_WHEREABOUTS'][applicant['APPLICANT_NATIONAL_ID_DOC_WHEREABOUTS']]}").click()
                page.locator("textarea#detailNotHoldingDoc_txtArea").click()
                page.locator("textarea#detailNotHoldingDoc_txtArea").fill(applicant["APPLICANT_NATIONAL_ID_DOC_REASON"])
                # Save 
                page.get_by_role("button", name="Save").click()

        step_logger( title=f"Page-14 : Language & Identity Documents {applicant_nbr}", expect="Something", actual="This thing", image_path=f"14 Language and Identity Documents {applicant_nbr}", page=page,)

        # Save and continue application
        page.get_by_role("button", name="Save and continue").click()


        # PAGE-15 : TRAVEL DOCUMENT (PASSPORT)
        # -----------------------------------------------------------------------------
        # Have you ever had a passport ? Yes, N
        page.locator(f"#havePassport_radio-button-{applicant['HAS_PASSPORT'][applicant['APPLICANT_HAS_PASSPORT']]}").click(force=True)
        if(applicant['APPLICANT_HAS_PASSPORT']=="Yes"):
            # POP-UP Add PAssport details > 
            page.get_by_role("button", name="Add Passport details").click()
            # POP-UP Add PAssport details > 
            page.locator(f"#kindOfPassport_radio-button-{applicant['PASSPORT_KIND'][applicant['APPLICANT_PASSPORT_KIND']]}").click(force=True)
            # POP-UP Add PAssport details > 
            page.get_by_role("combobox", name="Choose the country code that").click()
            page.get_by_role("combobox", name="Choose the country code that").fill(applicant['APPLICANT_PASSPORT_COUNTRY_CODE'])
            page.get_by_text(applicant['APPLICANT_PASSPORT_COUNTRY_CODE']).click()
            # POP-UP Add PAssport details > 
            page.get_by_role("textbox", name="Place your passport was").click()
            page.get_by_role("textbox", name="Place your passport was").fill(applicant['APPLICANT_PASSPORT_ISSUED_LOCATION'])
            # POP-UP Add PAssport details > 
            page.get_by_role("combobox", name="What's the nationality on").click()
            page.get_by_role("combobox", name="What's the nationality on").fill(applicant['APPLICANT_PASSPORT_NATIONALITY'])
            page.get_by_text(applicant['APPLICANT_PASSPORT_NATIONALITY']).click()
            # POP-UP Add PAssport details > 
            page.get_by_role("textbox", name="Passport number").click()
            page.get_by_role("textbox", name="Passport number").fill(applicant['APPLICANT_PASSPORT_NUMBER'])
            # POP-UP Add PAssport details > 
            page.get_by_role("group", name="* Issue date of your passport").get_by_label("Select day").select_option(str(applicant['APPLICANT_PASSPORT_ISSUE_DATE'].day))
            page.get_by_role("group", name="* Issue date of your passport").get_by_label("Select month").select_option(str(applicant['APPLICANT_PASSPORT_ISSUE_DATE'].month).zfill(2))
            page.get_by_role("group", name="* Issue date of your passport").get_by_label("Select year").select_option(str(applicant['APPLICANT_PASSPORT_ISSUE_DATE'].year))
            # POP-UP Add PAssport details > 
            page.get_by_role("group", name="* Expiry date of your").get_by_label("Select day").select_option(str(applicant['APPLICANT_PASSPORT_EXPIRY_DATE'].day))
            page.get_by_role("group", name="* Expiry date of your").get_by_label("Select month").select_option(str(applicant['APPLICANT_PASSPORT_EXPIRY_DATE'].month).zfill(2))
            page.get_by_role("group", name="* Expiry date of your").get_by_label("Select year").select_option(str(applicant['APPLICANT_PASSPORT_EXPIRY_DATE'].year))
            # POP-UP Add Passport details > 
            page.locator(f"#originalDocHolder_radio-button-{applicant['PASSPORT_DOC_HOLDER'][applicant['APPLICANT_PASSPORT_DOC_HOLDER']]}").click()
            if(applicant['APPLICANT_PASSPORT_DOC_HOLDER']=="IRCC or CBSA has it"):
                # POP-UP Add PAssport details > 
                page.get_by_role("textbox", name="What happened to your").click()
                page.get_by_role("textbox", name="What happened to your").fill(applicant['APPLICANT_PASSPORT_DOC_HOLDER_IRCC_CBSA'])
            if(applicant['APPLICANT_PASSPORT_DOC_HOLDER']=="it's lost, home, missing or stolen"):
                # POP-UP Add PAssport details > 
                page.get_by_role("textbox", name="What happened to your").click()
                page.get_by_role("textbox", name="What happened to your").fill(applicant['APPLICANT_PASSPORT_DOC_HOLDER_LOST'])
            # POP-UP Add PAssport details > 
            page.get_by_role("button", name="Save").click()

        # don't go too fast !
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(1000)

        # Have you had another type of Travel Document ?
        page.locator(f"#haveOtherTypeDocument_radio-button-{applicant['OTHER_TRAVEL_DOC'][applicant['APPLICANT_OTHER_TRAVEL_DOC']]}").click(force=True)
        if(applicant['APPLICANT_OTHER_TRAVEL_DOC']=="Yes"):
            # POP-UP Another Travel Doc details > 
            page.get_by_role("button", name="Add", exact=True).click()
            # POP-UP Another Travel Doc details > 
            page.locator(f"#kindOfTravelDocument_radio-button-{applicant['OTHER_TRAVEL_DOC_TYPE'][applicant['APPLICANT_OTHER_TRAVEL_DOC_TYPE']]}").click(force=True)
            # POP-UP Another Travel Doc details > 
            page.get_by_role("combobox", name="Which country or organization").click()
            page.get_by_role("combobox", name="Which country or organization").fill(applicant['APPLICANT_OTHER_COUNTRY_CODE'])
            page.get_by_text(applicant['APPLICANT_OTHER_COUNTRY_CODE'], exact=True).click()
            # POP-UP Another Travel Doc details > 
            page.get_by_role("textbox", name="Place where your travel").click()
            page.get_by_role("textbox", name="Place where your travel").fill(applicant['APPLICANT_OTHER_COUNTRY_TRAVEL'])
            # POP-UP Another Travel Doc details > 
            page.get_by_role("textbox", name="Travel document number").click()
            page.get_by_role("textbox", name="Travel document number").fill(applicant['APPLICANT_OTHER_COUNTRY_TRAVEL_DOC_NUMBER'])
            # POP-UP Another Travel Doc details > 
            page.get_by_role("group", name="* Issue date of your travel").get_by_label("Select day").select_option(str(applicant['APPLICANT_OTHER_COUNTRY_PPT_ISSUE_DATE'].day))
            page.get_by_role("group", name="* Issue date of your travel").get_by_label("Select month").select_option(str(applicant['APPLICANT_OTHER_COUNTRY_PPT_ISSUE_DATE'].month).zfill(2))
            page.get_by_role("group", name="* Issue date of your travel").get_by_label("Select year").select_option(str(applicant['APPLICANT_OTHER_COUNTRY_PPT_ISSUE_DATE'].year))
            # POP-UP Another Travel Doc details > 
            page.get_by_role("group", name="* Expiry date of your travel").get_by_label("Select day").select_option(str(applicant['APPLICANT_OTHER_COUNTRY_PPT_EXPIRY_DATE'].day))
            page.get_by_role("group", name="* Expiry date of your travel").get_by_label("Select month").select_option(str(applicant['APPLICANT_OTHER_COUNTRY_PPT_EXPIRY_DATE'].month).zfill(2))
            page.get_by_role("group", name="* Expiry date of your travel").get_by_label("Select year").select_option(str(applicant['APPLICANT_OTHER_COUNTRY_PPT_EXPIRY_DATE'].year))
            # POP-UP Another Travel Doc details > 
            page.locator(f"#originalDocHolder_radio-button-{applicant['OTHER_HAPPENED'][applicant['APPLICANT_OTHER_HAPPENED']]}").click(force=True)
            if(applicant['APPLICANT_OTHER_HAPPENED']=="IRCC or CBSA has it"):
                page.locator("#detailNotHoldingDoc_txtArea").click()
                page.locator("#detailNotHoldingDoc_txtArea").fill(applicant['APPLICANT_OTHER_HAPPENED_IRCC_CBSA'])
            if(applicant['APPLICANT_OTHER_HAPPENED']=="Lost, home, missing or stolen"):
                page.locator("#detailNotHoldingDoc_txtArea").click()
                page.locator("#detailNotHoldingDoc_txtArea").fill(applicant['APPLICANT_OTHER_HAPPENED_LOST_REASON'])
            page.get_by_role("button", name="Save").click()

        step_logger( title=f"Page-15 : Passport {applicant_nbr}", expect="Something", actual="This thing", image_path=f"15 Passport {applicant_nbr}", page=page,)

        # Save and continue application
        page.get_by_role("button", name="Save and continue").click()



        # PAGE-16 : FAMILY INFORMATION - MARITAL STATUS
        # -----------------------------------------------------------------------------

        """
        "CURRENT_MARITAL_STATUS": {"Annulled Marriage":"09", "Common Law":"03", "Divorced":"04", "Married":"01", 
                                             "Separated":"05", "Single":"02", "Widowed":"06"},
        "APPLICANT_CURRENT_MARITAL_STATUS":"Single",    # Question for Son, Daughter....etc (not Head of family/Spouse)

        "LIVES_WITH_SPOUSE":{"Yes":"01", "No":"02"},
        "APPLICANT_LIVES_WITH_SPOUSE":"Yes",

        "HAD_PREVIOUS_MARRIAGES":{"Yes": "01", "No":"02"},
        "APPLICANT_HAD_PREVIOUS_MARRIAGES":"Yes",

        "MARRIAGE_TYPE":{"Common Law":"03", "Married":"01"},
        "APPLICANT_MARRIAGE_TYPE":"Common Law",
        """

        # Choose the current marital status of the applicant (Single, Married, Divorced, Widowed, Separated, Common Law, Annulled Marriage)
        page.locator(f"#maritalStatus_radio-button-{applicant["CURRENT_MARITAL_STATUS"][applicant["APPLICANT_CURRENT_MARITAL_STATUS"]]}-input").click(force=True)

        # if the applicant is married or in a common law relationship, ask them for their spouse/common law partner's information
        if(applicant["APPLICANT_CURRENT_MARITAL_STATUS"] in ["Married", "Common Law"] ):   
            
            # only the head of family is requested these informations (the spouse gets auto-populated with the head of family's information)
            # and not(applicant["APPLICANT_RELATION_TO_HEAD_OF_FAMILY"]=="Spouse" and applicants_group[0]["APPLICANT_LIVES_WITH_SPOUSE"]=="Yes")
            if(applicant["APPLICANT_RELATION_TO_HEAD_OF_FAMILY"]=="Head of Family"):
                # Date marriage or common Law relationship started
                page.get_by_role("group", name="* Date of marriage or common-").get_by_label("Select year").select_option("2010")
                page.get_by_role("group", name="* Date of marriage or common-").get_by_label("Select month").select_option("01")
                page.get_by_role("group", name="* Date of marriage or common-").get_by_label("Select day").select_option("1")

                # if no Spouse was included in the application, then we need to ask for the head of family's spouse information ; 
                # TODO ? for kids, we don't need to ask for their spouse information, because they are not married yet.
                if(not any(d.get("APPLICANT_RELATION_TO_HEAD_OF_FAMILY")=="Spouse" for d in applicants_group)):
                    # if one of the applicants in the group is the 'spouse' of the head of family, then we don't need to ask for their information again. 
                    # It is already pre-filled in the application.

                    # IF A SPOUSE WAS INCLUDED IN THE APPLICATION, THEN THEIR INFORMATION IS ALREADY PRE-FILLED.
                    # current spouse or common law partner's last name
                    page.get_by_role("textbox", name="Surname or last name").click()
                    page.get_by_role("textbox", name="Surname or last name").fill("spouse-lastname")
                    # current spouse or common law partner's first name
                    page.get_by_role("textbox", name="Given name or first name").click()
                    page.get_by_role("textbox", name="Given name or first name").fill("spouse-firstname")
                
                # Spouse or common law partner Date of Birth
                page.locator("select#dateOfBirthYear_sltDateYear").select_option("1990")
                page.locator("select#dateOfBirthMonth_sltDateMonth").select_option("01")
                page.locator("select#dateOfBirthDay_sltDateDay").select_option("1")
                # Spouse or common law partner Country of birth
                page.get_by_role("combobox", name="Country or territory of birth").click()
                page.get_by_role("combobox", name="Country or territory of birth").fill("ukr")
                page.get_by_label("Country or territory of birth", exact=True).get_by_text("Ukraine").click()

                # Citizenship of spouse is done last, outside this if

                # does the spouse or common law partner live with you ?
                page.locator(f"#addressSameAsYours_radio-button-{applicant["LIVES_WITH_SPOUSE"][applicant["APPLICANT_LIVES_WITH_SPOUSE"]]}-input").click(force=True)
                if(applicant["APPLICANT_LIVES_WITH_SPOUSE"]=="No"):
                    # if the spouse or common law partner does not live with you, provide their mailing/residential address
                    page.get_by_role("combobox", name="Address lookup Start typing").click()
                    page.get_by_role("combobox", name="Address lookup Start typing").fill("234 Rue Lyse-Daniel")
                    page.get_by_role("combobox", name="Address lookup Start typing").press("s")
                    page.locator("span.mat-option-text").click()

                # only if 'spouse' is in the group of applicants : provide the date head of family and/or spouse started living at this address 
                if(any(d.get("APPLICANT_RELATION_TO_HEAD_OF_FAMILY")=="Spouse" for d in applicants_group)):
                    page.get_by_role("group", name="* Date they started living at").get_by_label("Select year").select_option("2014")       # !!!!!!!!!!!!! IMPORTANT 10 be 10years in the past !!!!!!!! for Spouse !!!!!
                    page.get_by_role("group", name="* Date they started living at").get_by_label("Select month").select_option("01")
                    page.get_by_role("group", name="* Date they started living at").get_by_label("Select day").select_option("1")

                # BUG WAS RESOLVED NOW ---> Weird : The Spouse is asked for their citizenship explicitly, regardless of the head of family's answer
                # Spouse or common law partner Citizenship
                page.get_by_role("combobox", name="Citizenship").click()
                page.get_by_label("Citizenship").select_option("059")

        # if the applicant is in an annulled marriage, divorced, separated or widowed, ask them for their previous spouse's information
        if(applicant["APPLICANT_CURRENT_MARITAL_STATUS"] in ["Annulled Marriage", "Divorced", "Separated", "Widowed"]):
            applicant["APPLICANT_HAD_PREVIOUS_MARRIAGES"] = "Yes"
            page.locator(f"#havePreviousMarriage_radio-button-{applicant["HAD_PREVIOUS_MARRIAGES"][applicant["APPLICANT_HAD_PREVIOUS_MARRIAGES"]]}").click(force=True)

        if(applicant["APPLICANT_CURRENT_MARITAL_STATUS"] in ["Single"]):
            applicant["APPLICANT_HAD_PREVIOUS_MARRIAGES"] = "No"

        # don't go too fast !
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(2000)

        # Had previous marriage
        page.locator(f"#havePreviousMarriage_radio-button-{applicant["HAD_PREVIOUS_MARRIAGES"][applicant["APPLICANT_HAD_PREVIOUS_MARRIAGES"]]}").click(force=True)
        if(applicant["APPLICANT_HAD_PREVIOUS_MARRIAGES"]=="Yes"):
                # Add Previous Marriages POP-UP > 
                page.get_by_role("button", name="Add Previous marriages and").click()
                # Add Previous Marriages POP-UP > Type of Marriage
                page.locator(f"#typeOfRelationship_radio-button-{applicant["MARRIAGE_TYPE"][applicant["APPLICANT_MARRIAGE_TYPE"]]}").click(force=True)
                # Add Previous Marriages POP-UP > Previous Spouse Last Name & First Name
                page.get_by_role("textbox", name="Surname or last name").click()
                page.get_by_role("textbox", name="Surname or last name").fill("prev-wife-linda")
                page.get_by_role("textbox", name="Given name or first name").click()
                page.get_by_role("textbox", name="Given name or first name").fill("wazawskita")
                # Add Previous Marriages POP-UP > Previous Spouse Date of Birth (DOB)
                page.get_by_role("group", name="* Date of birth  (required)").get_by_label("Select year").select_option("2005")
                page.get_by_role("group", name="* Date of birth  (required)").get_by_label("Select month").select_option("01")
                page.get_by_role("group", name="* Date of birth  (required)").get_by_label("Select day").select_option("1")
                # Add Previous Marriages POP-UP > Date Previous Marriage Started
                page.get_by_role("group", name="* Date the marriage or common-law relationship started  (required)").get_by_label("Select year").select_option("2024")
                page.get_by_role("group", name="* Date the marriage or common-law relationship started  (required)").get_by_label("Select month").select_option("01")
                page.get_by_role("group", name="* Date the marriage or common-law relationship started  (required)").get_by_label("Select day").select_option("1")
                # Add Previous Marriages POP-UP > Date Previous Marriage Ended
                page.get_by_role("group", name="* Date the marriage or common-law relationship ended  (required)").get_by_label("Select year").select_option("2024")
                page.get_by_role("group", name="* Date the marriage or common-law relationship ended  (required)").get_by_label("Select month").select_option("01")
                page.get_by_role("group", name="* Date the marriage or common-law relationship ended  (required)").get_by_label("Select day").select_option("10")
                # Add Previous Marriages POP-UP > Save Previous Spouse, close POP-UP
                page.get_by_role("button", name="Save").click()

        step_logger( title=f"Page-16 : Marital Status {applicant_nbr}", expect="Something", actual="This thing", image_path=f"16 Marital Status {applicant_nbr}", page=page,)

        # Save and continue application
        page.get_by_role("button", name="Save and continue").click()


        # PAGE-17 : FAMILY INFORMATION - CHILDREN [ OTHERS NOT IN THIS REF-CLAIM ] - ONLY FOR HEAD OF FAMILY ????????
        # -----------------------------------------------------------------------------
        if(applicant["APPLICANT_RELATION_TO_HEAD_OF_FAMILY"]!="Spouse"):
            
            # Head of Family (or Spouse) has other children not included in this REF-CLM ?
            page.locator(f"#hasAnyChildren_radio-button-{applicant["HAS_OTHER_CHILDREN"][applicant["APPLICANT_HAS_OTHER_CHILDREN"]]}").click()

            if(applicant["APPLICANT_HAS_OTHER_CHILDREN"]=="No"):
                # check-box : I understand I'm not declaring any other biological or adopted children or step-children.
                page.locator("#confirmNoChildren_chk-input").click(force=True)

            if(applicant["APPLICANT_HAS_OTHER_CHILDREN"]=="Yes"):
                # Click ADD Other Children POP-UP > 
                page.get_by_role("button", name="Add Other children").click()
                # Click ADD Other Children POP-UP > Other children Last Name & First Name
                page.get_by_role("textbox", name="Surname or last name").click()
                page.get_by_role("textbox", name="Surname or last name").fill("other-child-last-name")
                page.get_by_role("textbox", name="Given name or first name").click()
                page.get_by_role("textbox", name="Given name or first name").fill("other-childs-first-name")
                # Click ADD Other Children POP-UP > Other Child Date of Birth (DOB)
                page.get_by_label("Select year").select_option("1980")
                page.get_by_label("Select month").select_option("01")
                page.get_by_label("Select day").select_option("1")
                # Click ADD Other Children POP-UP > Relationship : Son, Daughter, Step-Daughter, Step-Son
                page.get_by_label("Relationship").select_option(applicant["RELATIONSHIP_TO_OTHER_CHILD"][applicant["APPLICANT_RELATIONSHIP_TO_OTHER_CHILD"]])
                # Click ADD Other Children POP-UP > Other Child Country of Birth (COB)
                page.get_by_role("combobox", name="Country or territory of birth").click()
                page.get_by_role("combobox", name="Country or territory of birth").fill("ukra")
                page.get_by_label("Country or territory of birth", exact=True).get_by_text("Ukraine").click()
                # Click ADD Other Children POP-UP > Other Child Country of Citizenship (ex.: Ukraine)
                page.get_by_label("Citizenship").select_option("059")
                # Click ADD Other Children POP-UP > Does this child lives with you
                page.locator(f"#addressSameAsYours_radio-button-{applicant["OTHER_CHILD_LIVES_WITH_YOU"][applicant["APPLICANT_OTHER_CHILD_LIVES_WITH_YOU"]]}").click()
                # Click ADD Other Children POP-UP > Other Child Present Country
                page.get_by_role("combobox", name="Country or territory undefined").click()
                page.get_by_role("combobox", name="Country or territory undefined").fill("ukr")
                page.get_by_label("Country or territory", exact=True).get_by_text("Ukraine").click()
                # Click ADD Other Children POP-UP > Other Child Street Address
                page.get_by_role("textbox", name="Street address Enter the").click()
                page.get_by_role("textbox", name="Street address Enter the").fill("kiev street maidan")
                # Click ADD Other Children POP-UP > Other Child City or Town
                page.get_by_role("textbox", name="City or town").click()
                page.get_by_role("textbox", name="City or town").fill("kiev")
                # Click ADD Other Children POP-UP > Other Child Other details (optional)
                page.get_by_role("textbox", name="Other address details Enter").click()
                page.get_by_role("textbox", name="Other address details Enter").fill("luhansk and donetsk territory")
                # Click ADD Other Children POP-UP > Other Child Postal Code (optional)
                page.get_by_role("textbox", name="Postal code (optional)").click()
                page.get_by_role("textbox", name="Postal code (optional)").fill("k2wv901")
                # Click ADD Other Children POP-UP > Save & Close POP-UP
                page.get_by_role("button", name="Save").click()
                # TODOS : Test Editing or Deleting this item !

            step_logger( title=f"Page-17 : Children {applicant_nbr}", expect="Something", actual="This thing", image_path=f"17 Children {applicant_nbr}", page=page,)

            # Save and continue application
            page.get_by_role("button", name="Save and continue").click()


        # PAGE-18 : HEAD OF FAMILY - PARENTS
        # -----------------------------------------------------------------------------
        # 1 of 2 | Enter details for (Two) parents POP-UP > 
        page.get_by_role("button", name="Add Tell us about your").click()
        # 1 of 2 | Enter details for (Two) parents POP-UP > Head of Family's Father Last Name, First Name
        page.get_by_role("textbox", name="Surname or last name").click()
        page.get_by_role("textbox", name="Surname or last name").fill(applicant["APPLICANT_DAD_LAST_NAME"])
        page.get_by_role("textbox", name="Given name or first name").click()
        page.get_by_role("textbox", name="Given name or first name").fill(applicant["APPLICANT_DAD_FIRST_NAME"])
        # 1 of 2 | Enter details for (Two) parents POP-UP > Relationship
        page.get_by_label("Relationship").select_option(applicant["RELATIONSHIP_TO_PARENTS"][applicant["APPLICANT_DAD_RELATIONSHIP"]])
        # 1 of 2 | Enter details for (Two) parents POP-UP > Head of family's Father Date of Birth (DOB)
        page.get_by_label("Select year").select_option(str(applicant["APPLICANT_DAD_DOB"].year))
        page.get_by_label("Select month").select_option(str(applicant["APPLICANT_DAD_DOB"].month).zfill(2))
        page.get_by_label("Select day").select_option(str(applicant["APPLICANT_DAD_DOB"].day))
        # 1 of 2 | Enter details for (Two) parents POP-UP > Country or Territory of Father
        page.get_by_role("combobox", name="Country or territory of birth").click()
        page.get_by_role("combobox", name="Country or territory of birth").fill(applicant["APPLICANT_DAD_COB"])
        page.get_by_label("Country or territory of birth", exact=True).get_by_text(applicant["APPLICANT_DAD_COB"]).click()
        # 1 of 2 | Enter details for (Two) parents POP-UP > City or town of Father
        page.get_by_label("Citizenship").select_option(applicant["CITIZENSHIP_COUNTRY"][applicant["APPLICANT_MOM_CITIZENSHIP_COUNTRY"]])
        # 1 of 2 | Enter details for (Two) parents POP-UP > Does this parent live with you ?
        page.locator(f"#addressParent_radio-button-{applicant["DAD_LIVES_WITH_YOU"][applicant["APPLICANT_DAD_LIVES_WITH_YOU"]]}").click(force=True)
        if(applicant["APPLICANT_DAD_LIVES_WITH_YOU"]=="No"):
            # Country or territory
            page.get_by_role("combobox", name="Country or territory undefined").click()
            page.get_by_role("combobox", name="Country or territory undefined").fill(applicant["APPLICANT_DAD_LIVES_ELSEWHERE_COUNTRY"])
            page.get_by_label("Country or territory", exact=True).get_by_text(applicant["APPLICANT_DAD_LIVES_ELSEWHERE_COUNTRY"]).click()
            # Street address
            page.get_by_role("textbox", name="Street address Enter the").click()
            page.get_by_role("textbox", name="Street address Enter the").fill(applicant["APPLICANT_DAD_LIVES_ELSEWHERE_STREET"])
            # City or town
            page.get_by_role("textbox", name="City or town").click()
            page.get_by_role("textbox", name="City or town").fill(applicant["APPLICANT_DAD_LIVES_ELSEWHERE_CITY"])
            # (optional) Other address details
            page.get_by_role("textbox", name="Other address details Enter").click()
            page.get_by_role("textbox", name="Other address details Enter").fill(applicant["APPLICANT_DAD_LIVES_ELSEWHERE_DETAILS"])
            # (optional) Postal Code
            page.get_by_role("textbox", name="Postal code (optional)").click()
            page.get_by_role("textbox", name="Postal code (optional)").fill(applicant["APPLICANT_DAD_LIVES_ELSEWHERE_POSTAL_CODE"])
        # 1 of 2 | Enter details for (Two) parents POP-UP > Close POP-UP
        page.get_by_role("button", name="Save").click()

        # don't go too fast !
        #page.wait_for_load_state("networkidle")
        #page.wait_for_timeout(1000)

        # 2 of 2 | Enter details for (Two) parents POP-UP > 
        page.get_by_role("button", name="Add Tell us about your").click()
        # 2 of 2 | Enter details for (Two) parents POP-UP > Head of Family's Mother Last Name, First Name
        page.get_by_role("textbox", name="Surname or last name").click()
        page.get_by_role("textbox", name="Surname or last name").fill(applicant["APPLICANT_MOM_LAST_NAME"])
        page.get_by_role("textbox", name="Given name or first name").click()
        page.get_by_role("textbox", name="Given name or first name").fill(applicant["APPLICANT_MOM_FIRST_NAME"])
        # 2 of 2 | Enter details for (Two) parents POP-UP > Relationship
        page.get_by_label("Relationship").select_option(applicant["RELATIONSHIP_TO_PARENTS"][applicant["APPLICANT_MOM_RELATIONSHIP"]])
        # 2 of 2 | Enter details for (Two) parents POP-UP > Head of family's Mother Date of Birth (DOB)
        page.get_by_label("Select year").select_option(str(applicant["APPLICANT_MOM_DOB"].year))
        page.get_by_label("Select month").select_option(str(applicant["APPLICANT_MOM_DOB"].month).zfill(2))
        page.get_by_label("Select day").select_option(str(applicant["APPLICANT_MOM_DOB"].day))
        # 2 of 2 | Enter details for (Two) parents POP-UP > Country or Territory of Mother
        page.get_by_role("combobox", name="Country or territory of birth").click()
        page.get_by_role("combobox", name="Country or territory of birth").fill(applicant["APPLICANT_MOM_COB"])
        page.get_by_label("Country or territory of birth", exact=True).get_by_text(applicant["APPLICANT_MOM_COB"]).click()
        # 2 of 2 | Enter details for (Two) parents POP-UP > City or town of Mother
        page.get_by_label("Citizenship").select_option(applicant["CITIZENSHIP_COUNTRY"][applicant["APPLICANT_MOM_CITIZENSHIP_COUNTRY"]])
        #page.locator(".mat-radio-outer-circle").first.click()
        # 2 of 2 | Enter details for (Two) parents POP-UP > Does this parent live with you ?
        page.locator(f"#addressParent_radio-button-{applicant["MOM_LIVES_WITH_YOU"][applicant["APPLICANT_MOM_LIVES_WITH_YOU"]]}").click(force=True)
        if(applicant["APPLICANT_MOM_LIVES_WITH_YOU"]=="No"):
            # Country or territory
            page.get_by_role("combobox", name="Country or territory undefined").click()
            page.get_by_role("combobox", name="Country or territory undefined").fill(applicant["APPLICANT_MOM_LIVES_ELSEWHERE_COUNTRY"])
            page.get_by_label("Country or territory", exact=True).get_by_text(applicant["APPLICANT_MOM_LIVES_ELSEWHERE_COUNTRY"]).click()
            # Street address
            page.get_by_role("textbox", name="Street address Enter the").click()
            page.get_by_role("textbox", name="Street address Enter the").fill(applicant["APPLICANT_MOM_LIVES_ELSEWHERE_STREET"])
            # City or town
            page.get_by_role("textbox", name="City or town").click()
            page.get_by_role("textbox", name="City or town").fill(applicant["APPLICANT_MOM_LIVES_ELSEWHERE_CITY"])
            # (optional) Other address details
            page.get_by_role("textbox", name="Other address details Enter").click()
            page.get_by_role("textbox", name="Other address details Enter").fill(applicant["APPLICANT_MOM_LIVES_ELSEWHERE_DETAILS"])
            # (optional) Postal Code
            page.get_by_role("textbox", name="Postal code (optional)").click()
            page.get_by_role("textbox", name="Postal code (optional)").fill(applicant["APPLICANT_MOM_LIVES_ELSEWHERE_POSTAL_CODE"])
        # 2 of 2 | Enter details for (Two) parents POP-UP > Close POP-UP
        page.get_by_role("button", name="Save").click()

        step_logger( title=f"Page-18 : Children {applicant_nbr}", expect="Something", actual="This thing", image_path=f"18 Children {applicant_nbr}", page=page,)

        # Save and continue application
        page.get_by_role("button", name="Save and continue").click()


        # PAGE-19 : HEAD OF FAMILY - SIBLINGS
        # -----------------------------------------------------------------------------
        # Does the Head of Family have any Siblings ?
        page.locator(f"#hasAnySibling_radio-button-{applicant["HAS_SIBLINGS"][applicant["APPLICANT_HAS_SIBLINGS"]]}").click()
        if(applicant["APPLICANT_HAS_SIBLINGS"]=="Yes"):
            # POP-UP Add Siblings > 
            page.get_by_role("button", name="Add Add siblings").click()
            # POP-UP Add Siblings > Sibling Last Name & First Name
            page.get_by_role("textbox", name="Surname or last name").click()
            page.get_by_role("textbox", name="Surname or last name").fill("head-of-family-sibling-last-name")
            page.get_by_role("textbox", name="Given name or first name").click()
            page.get_by_role("textbox", name="Given name or first name").fill("sibling-first-name")
            # POP-UP Add Siblings > Sibling relationship
            page.get_by_label("Relationship").select_option(applicant["SIBLING_RELATIONSHIP"][applicant["APPLICANT_SIBLING_RELATIONSHIP"]])
            # POP-UP Add Siblings > Sibling 
            page.get_by_label("Select year").select_option("2000")
            page.get_by_label("Select month").select_option("01")
            page.get_by_label("Select day").select_option("1")
            # POP-UP Add Siblings > Sibling 
            page.get_by_role("combobox", name="Country or territory of birth").click()
            page.get_by_role("combobox", name="Country or territory of birth").fill("Ukrai")
            page.get_by_label("Country or territory of birth", exact=True).get_by_text("Ukraine").click()
            # POP-UP Add Siblings > Sibling 
            page.get_by_label("Citizenship").select_option("059")
            # POP-UP Add Siblings > Sibling Lives with you ?
            page.locator(f"#addressSameAsYours_radio-button-{applicant["SIBLING_LIVES_WITH_YOU"][applicant["APPLICANT_SIBLING_LIVES_WITH_YOU"]]}").click(force=True)
            if(applicant["APPLICANT_SIBLING_LIVES_WITH_YOU"]=="No"):
                # POP-UP Add Siblings > Sibling Country of Residence
                page.get_by_role("combobox", name="Country or territory undefined").click()
                page.get_by_role("combobox", name="Country or territory undefined").fill("ukr")
                page.get_by_label("Country or territory", exact=True).get_by_text("Ukraine").click()
                # POP-UP Add Siblings > Sibling Street
                page.get_by_role("textbox", name="Street address Enter the").click()
                page.get_by_role("textbox", name="Street address Enter the").fill("maidan street")
                # POP-UP Add Siblings > Sibling City/Town
                page.get_by_role("textbox", name="City or town").click()
                page.get_by_role("textbox", name="City or town").fill("kiev city")
                # POP-UP Add Siblings > (optional) Sibling Other address details 
                page.get_by_role("textbox", name="Other address details Enter").click()
                page.get_by_role("textbox", name="Other address details Enter").fill("optional other address details")
                # POP-UP Add Siblings > (optional) Sibling Postal Code
                page.get_by_role("textbox", name="Postal code (optional)").click()
                page.get_by_role("textbox", name="Postal code (optional)").fill("optional postal code")
            # POP-UP Add Siblings > Sibling 
            page.get_by_role("button", name="Save").click()

        step_logger( title=f"Page-19 : Siblings {applicant_nbr}", expect="Something", actual="This thing", image_path=f"19 Siblings {applicant_nbr}", page=page,)

        # Save and continue application
        page.get_by_role("button", name="Save and continue").click()


        # PAGE-20 : HEAD OF FAMILY - 4 GRANDPARENTS
        # -----------------------------------------------------------------------------
        # POP-UP Add a Grandparent #1 >
        page.get_by_role("button", name="Add Tell us about your").click()
        # POP-UP Add a Grandparent > First Name & Last Name
        page.get_by_role("textbox", name="Surname or last name").click()
        page.get_by_role("textbox", name="Surname or last name").fill(applicant["APPLICANT_GRANDFATHER_DAD_SIDE_LAST_NAME"])
        page.get_by_role("textbox", name="Given name or first name").click()
        page.get_by_role("textbox", name="Given name or first name").fill(applicant["APPLICANT_GRANDFATHER_DAD_SIDE_FIRST_NAME"])
        # POP-UP Add a Grandparent > Relationship
        page.get_by_label("Relationship").select_option("12")
        # POP-UP Add a Grandparent > Year Born
        page.get_by_label("Select year").select_option(str(applicant["APPLICANT_GRANDFATHER_DAD_SIDE_DOB"].year))
        page.get_by_label("Select month").select_option(str(applicant["APPLICANT_GRANDFATHER_DAD_SIDE_DOB"].month).zfill(2))
        page.get_by_label("Select day").select_option(str(applicant["APPLICANT_GRANDFATHER_DAD_SIDE_DOB"].day))
        # POP-UP Add a Grandparent > Country of Birth
        page.get_by_role("combobox", name="Country or territory of birth").click()
        page.get_by_role("combobox", name="Country or territory of birth").fill("Ukraine")
        # POP-UP Add a Grandparent > Citizenship
        page.get_by_text("Ukraine").click()
        page.get_by_role("combobox", name="Citizenship undefined").click()
        page.get_by_role("combobox", name="Citizenship undefined").fill("Ukraine")
        page.get_by_text("Ukraine").click()
        # POP-UP Add a Grandparent > They live with you ?
        page.locator("#addressSameAsYours_radio-button-01-input").first.click(force=True)
        # POP-UP Add a Grandparent > Save & Close POP-UP
        page.get_by_role("button", name="Save").click()

        # POP-UP Add a Grandparent #2 >
        page.get_by_role("button", name="Add Tell us about your").click()
        # POP-UP Add a Grandparent > First Name, Last Name
        page.get_by_role("textbox", name="Surname or last name").click()
        page.get_by_role("textbox", name="Surname or last name").fill(applicant["APPLICANT_GRANDMOTHER_DAD_SIDE_LAST_NAME"])
        page.get_by_role("textbox", name="Given name or first name").click()
        page.get_by_role("textbox", name="Given name or first name").fill(applicant["APPLICANT_GRANDMOTHER_DAD_SIDE_FIRST_NAME"])
        # POP-UP Add a Grandparent > Relationship
        page.get_by_label("Relationship").select_option("13")
        # POP-UP Add a Grandparent > Date of Birth (DOB)
        page.get_by_label("Select year").select_option(str(applicant["APPLICANT_GRANDMOTHER_DAD_SIDE_DOB"].year))
        page.get_by_label("Select month").select_option(str(applicant["APPLICANT_GRANDMOTHER_DAD_SIDE_DOB"].month).zfill(2))
        page.get_by_label("Select day").select_option(str(applicant["APPLICANT_GRANDMOTHER_DAD_SIDE_DOB"].day))
        # POP-UP Add a Grandparent > Country of Birth
        page.get_by_role("combobox", name="Country or territory of birth").click()
        page.get_by_role("combobox", name="Country or territory of birth").fill("Ukraine")
        page.get_by_text("Ukraine", exact=True).click()
        # POP-UP Add a Grandparent > Citizenship
        page.get_by_role("combobox", name="Citizenship undefined").click()
        page.get_by_role("combobox", name="Citizenship undefined").fill("Ukraine")
        page.get_by_text("Ukraine", exact=True).click()
        # POP-UP Add a Grandparent > They live with you ?
        page.locator("#addressSameAsYours_radio-button-01-input").first.click(force=True)
        # POP-UP Add a Grandparent > Save & Close POP-UP
        page.get_by_role("button", name="Save").click()

        # POP-UP Add a Grandparent #3 >
        page.get_by_role("button", name="Add Tell us about your").click()
        # POP-UP Add a Grandparent > First Name & Last Name
        page.get_by_role("textbox", name="Surname or last name").click()
        page.get_by_role("textbox", name="Surname or last name").fill(applicant["APPLICANT_GRANDFATHER_MOM_SIDE_LAST_NAME"])
        page.get_by_role("textbox", name="Given name or first name").click()
        page.get_by_role("textbox", name="Given name or first name").fill(applicant["APPLICANT_GRANDFATHER_MOM_SIDE_FIRST_NAME"])
        # POP-UP Add a Grandparent > Relationship
        page.get_by_label("Relationship").select_option("12")
        # POP-UP Add a Grandparent > Date of Birth (DOB)
        page.get_by_label("Select year").select_option(str(applicant["APPLICANT_GRANDFATHER_MOM_SIDE_DOB"].year))
        page.get_by_label("Select month").select_option(str(applicant["APPLICANT_GRANDFATHER_MOM_SIDE_DOB"].month).zfill(2))
        page.get_by_label("Select day").select_option(str(applicant["APPLICANT_GRANDFATHER_MOM_SIDE_DOB"].day))
        # POP-UP Add a Grandparent > Country of birth
        page.get_by_role("combobox", name="Country or territory of birth").click()
        page.get_by_role("combobox", name="Country or territory of birth").fill("Ukraine")
        page.get_by_text("Ukraine", exact=True).click()
        page.get_by_role("combobox", name="Citizenship undefined").click()
        page.get_by_role("combobox", name="Citizenship undefined").fill("Ukraine")
        page.get_by_text("Ukraine", exact=True).click()
        # POP-UP Add a Grandparent > They live with you ?
        page.locator("#addressSameAsYours_radio-button-01-input").first.click(force=True)
        # POP-UP Add a Grandparent > Save & Close POP-UP
        page.get_by_role("button", name="Save").click()

        # POP-UP Add a Grandparent #4 >
        page.get_by_role("button", name="Add Tell us about your").click()
        # POP-UP Add a Grandparent > First Name & Last Name
        page.get_by_role("textbox", name="Surname or last name").click()
        page.get_by_role("textbox", name="Surname or last name").fill(applicant["APPLICANT_GRANDMOTHER_MOM_SIDE_LAST_NAME"])
        page.get_by_role("textbox", name="Given name or first name").click()
        page.get_by_role("textbox", name="Given name or first name").fill(applicant["APPLICANT_GRANDMOTHER_MOM_SIDE_FIRST_NAME"])
        # POP-UP Add a Grandparent > Relationship
        page.get_by_label("Relationship").select_option("13")
        # POP-UP Add a Grandparent > Date of Birth (DOB)
        page.get_by_label("Select year").select_option(str(applicant["APPLICANT_GRANDMOTHER_MOM_SIDE_DOB"].year))
        page.get_by_label("Select month").select_option(str(applicant["APPLICANT_GRANDMOTHER_MOM_SIDE_DOB"].month).zfill(2))
        page.get_by_label("Select day").select_option(str(applicant["APPLICANT_GRANDMOTHER_MOM_SIDE_DOB"].day))
        # POP-UP Add a Grandparent > Country of Birth
        page.get_by_role("combobox", name="Country or territory of birth").click()
        page.get_by_role("combobox", name="Country or territory of birth").fill("Ukraine")
        page.get_by_text("Ukraine", exact=True).click()
        # POP-UP Add a Grandparent > Citizenship
        page.get_by_role("combobox", name="Citizenship undefined").click()
        page.get_by_role("combobox", name="Citizenship undefined").fill("Ukraine")
        page.get_by_text("Ukraine", exact=True).click()
        # POP-UP Add a Grandparent > They live with you ?
        page.locator("#addressSameAsYours_radio-button-01-input").first.click(force=True)
        # POP-UP Add a Grandparent > Save & Close POP-UP
        page.get_by_role("button", name="Save").click()

        step_logger( title=f"Page-20 : Grandparents {applicant_nbr}", expect="Something", actual="This thing", image_path=f"20 Grandparents {applicant_nbr}", page=page,)

        # Save and continue application
        page.get_by_role("button", name="Save and continue").click()


        # PAGE-20A : HEAD OF FAMILY - GUARDIAN ?
        # -----------------------------------------------------------------------------
        # for Single Applicants only, ask if they have a Guardian because they might be under 18 years old (bug ? why not ask depending on DOB provided ?). 
        # If yes, ask for Guardian's details.
        if(applicant["APPLICANT_GROUP_APPLICATION"]=="No"):
            HAS_GUARDIAN = {"Yes": "01", "No": "02"}
            APPLICANT_HAS_GUARDIAN = "Yes"

            GUARDIAN_RELATIONSHIP = {"Family": "704", "Friend of family": "705", "Non-governmental organization": "727", 
                                     "Other organization": "707", "Provincial child welfare": "706"}
            APPLICANT_GUARDIAN_RELATIONSHIP = "Family"

            # Do you have a Guardian ? Yes, No ?
            page.locator(f"#hasGuardian_radio-button-{HAS_GUARDIAN[APPLICANT_HAS_GUARDIAN]}").click(force=True)
            # if yes, provide Guardian details
            if(APPLICANT_HAS_GUARDIAN=="Yes"):
                page.locator(f"#claimantRelationship_radio-button-{GUARDIAN_RELATIONSHIP[APPLICANT_GUARDIAN_RELATIONSHIP]}").click(force=True)
                
                # if the Guardian is an Organization/Not Family, ask Name :
                if(APPLICANT_GUARDIAN_RELATIONSHIP in ["Non-governmental organization", "Other organization", "Provincial child welfare"]):
                    page.get_by_role("combobox", name="Choose the organization your").click()
                    page.get_by_role("option", name="Child and Family All Nations").click()

                # Guardian First name and last name
                page.get_by_role("textbox", name="Surname or last name Enter").click()
                page.get_by_role("textbox", name="Surname or last name Enter").fill("GuardianFirstName")
                page.get_by_role("textbox", name="Given name or first name").click()
                page.get_by_role("textbox", name="Given name or first name").fill("GuardianLastName")

                # Guardian Address
                page.locator("input#cpAddress_residentialAddressCustodian").click(force=True)
                page.locator("input#cpAddress_residentialAddressCustodian").fill("234 lyse-daniel")
                page.locator("input#cpAddress_residentialAddressCustodian").press("s")
                page.locator("span.mat-option-text").click()
                
            # Save and continue application
            page.get_by_role("button", name="Save and continue").click()


        # PAGE-21 : HEAD OF FAMILY - ADDITIONAL FAMILY MEMBERS
        # -----------------------------------------------------------------------------
        # Family members in Canada ? Yes, No ?
        page.locator(f"#haveAdditionalFamilyMember_radio-button-{applicant["HAS_FAMILY_IN_CANADA"][applicant["APPLICANT_HAS_FAMILY_IN_CANADA"]]}-input").click(force=True)
        if(applicant["APPLICANT_HAS_FAMILY_IN_CANADA"]=="Yes"):
            # POP-UP Add Family already in Canada >
            #page.get_by_role("button", name="Add Family members in Canada").click()
            page.locator("#additionalFamilyMembers_add_button").click(force=True)
            # POP-UP Add Family already in Canada > Last Name & First Name
            page.get_by_role("textbox", name="Surname or last name").click()
            page.get_by_role("textbox", name="Surname or last name").fill("uncle-in-canada-last-name")
            page.locator("#firstName_input").click()
            page.locator("#firstName_input").fill("uncle-in-canada-fitst-name")
            # POP-UP Add Family already in Canada > Relationship
            page.get_by_role("textbox", name="Relationship").click()
            page.get_by_role("textbox", name="Relationship").fill("uncle cousin")
            # POP-UP Add Family already in Canada > Gender
            page.locator("#gender_radio-button-01").click()
            page.locator("#gender_radio-button-02").click()
            page.locator("#gender_radio-button-04").click()
            # POP-UP Add Family already in Canada > Date of Birth (DOB) of Family member
            page.get_by_label("Select year").select_option("2026")
            page.get_by_label("Select month").select_option("01")
            page.get_by_label("Select day").select_option("1")
            # POP-UP Add Family already in Canada > Country of Birth (COB)
            page.get_by_role("combobox", name="Country or territory of birth").click()
            page.get_by_role("combobox", name="Country or territory of birth").fill("ukrain")
            page.get_by_label("Country or territory of birth", exact=True).get_by_text("Ukraine").click()
            # POP-UP Add Family already in Canada > Citizenship
            page.get_by_label("Citizenship").select_option("059")
            # POP-UP Add Family already in Canada > Do you know their Aress ?
            page.locator("#doYouknowAddress_radio-button-01").click()
            page.get_by_role("combobox", name="Address lookup Start typing").click()
            page.get_by_role("combobox", name="Address lookup Start typing").fill("234 lys")
            page.get_by_role("combobox", name="Address lookup Start typing").press("e")
            page.locator("span.mat-option-text").click()
            # POP-UP Add Family already in Canada > Save & Close POP-UP
            page.get_by_role("button", name="Save").click()

        step_logger( title=f"Page-21 : Additional Family Members {applicant_nbr}", expect="Something", actual="This thing", image_path=f"21 Additional Family Members{applicant_nbr}", page=page,)

        # Save and continue application
        page.get_by_role("button", name="Save and continue").click()


        # PAGE-22 : TRAVEL TO CANADA    - REVIEW !!!!! I crossed at not an official port of entry !!!!
        # -----------------------------------------------------------------------------
        # When did you most recently enter Canada
        page.get_by_label("Select year").select_option("2010")
        page.get_by_label("Select month").select_option("01")
        page.get_by_label("Select day").select_option("1")
        # Where did you cross the border ?
        page.locator(f"#borderCrossInCanada_radio-button-{applicant["HOW_ENTERED_CANADA"][applicant["APPLICANT_HOW_ENTERED_CANADA"]]}").click(force=True)
        if(applicant["APPLICANT_HOW_ENTERED_CANADA"]=="I entered where border service officers work"):
            # How did you arrive in Canada ?
            page.locator(f"#modeOfArrivalInCanada_radio-button-{applicant["TRANSPORT_USED"][applicant["APPLICANT_TRANSPORT_USED"]]}").click(force=True)

        # Where/Location did you enter Canada ?
        if(applicant["APPLICANT_TRANSPORT_USED"]=="Airport"):
            page.locator("#ticketNumber_input").fill("Ticket number 12345")
        page.locator("#portOfEntryInCanada_input").fill("Unknown")

        # When entered Canada, did you show officers a passport ?
        page.locator(f"#showPassport_radio-button-{applicant["SHOWED_CBSA_PASSPORT"][applicant["APPLICANT_SHOWED_CBSA_PASSPORT"]]}").click(force=True)
        if(applicant["APPLICANT_SHOWED_CBSA_PASSPORT"]=="Yes"):
            # Was it your own authentic passport ? Yes, No
            page.locator(f"#ownAuthenticPassport_radio-button-{applicant["SHOWED_AUTHENTIC_PASSPORT"][applicant["APPLICANT_SHOWED_AUTHENTIC_PASSPORT"]]}-input").click(force=True)
            # if did not show authentic passport, what was used ?
            if(applicant["APPLICANT_SHOWED_AUTHENTIC_PASSPORT"]=="No"):
                page.locator("#nonAuthenticPassport_select").select_option(applicant["NON_AUTHENTIC_PASSPORT"][applicant["APPLICANT_NON_AUTHENTIC_PASSPORT"]])

        if(applicant["APPLICANT_SHOWED_CBSA_PASSPORT"]=="No"):
            # How did you enter Canada without being examined by officers ?
            page.locator("#illegalEntryInCanada_select").select_option(applicant["ILLEGAL_ENTRY_METHOD"][applicant["APPLICANT_ILLEGAL_ENTRY_METHOD"]])
            # If select 'Other', provide details :
            if(applicant["APPLICANT_ILLEGAL_ENTRY_METHOD"]=="Other"):
                page.locator("#entryInCanadaDetails_input").fill("I did something special to hide and get inside Canada")

        # Route to Canada
        page.get_by_text("Tell us how you travelled to").click()

        # POP-UP Travel Route to Canada >
        page.get_by_role("button", name="Add Route to Canada").click()
        # POP-UP Travel Route to Canada > Mode of Travel ? 
        page.locator("#modeOfTravel_radio-button-02").click()
        # POP-UP Travel Route to Canada > Date Started Travel
        page.get_by_role("group", name="* Date you left  (required)").get_by_label("Select year").select_option("2025")
        page.get_by_role("group", name="* Date you left  (required)").get_by_label("Select month").select_option("01")
        page.get_by_role("group", name="* Date you left  (required)").get_by_label("Select day").select_option("1")
        # POP-UP Travel Route to Canada > Country of travel started from
        page.get_by_role("combobox", name="Country or territory you left").click()
        page.get_by_role("combobox", name="Country or territory you left").fill("ukrain")
        page.get_by_text("Ukraine").click()
        # POP-UP Travel Route to Canada > City Travel Started from ?
        page.locator("#fromCity_input").click()
        page.locator("#fromCity_input").fill("kiev")
        # POP-UP Travel Route to Canada > Airport you flew out of ?
        page.locator("#fromAirport_input").fill("International Airport of Kiev")
        # POP-UP Travel Route to Canada > Date Arrived ?
        page.get_by_role("group", name="* Date you arrived  (required)").get_by_label("Select year").select_option("2026")
        page.get_by_role("group", name="* Date you arrived  (required)").get_by_label("Select month").select_option("01")
        page.get_by_role("group", name="* Date you arrived  (required)").get_by_label("Select day").select_option("1")
        # POP-UP Travel Route to Canada > Country Arrived to ?
        page.get_by_role("combobox", name="Country or territory you arrived in undefined").click()
        page.get_by_role("combobox", name="Country or territory you arrived in undefined").fill("canada")
        page.get_by_text("Canada", exact=True).click()
        # POP-UP Travel Route to Canada > City Arrived to ?
        page.locator("#toCity_input").click()
        page.locator("#toCity_input").fill("halifax")
        # POP-UP Travel Route to Canada > Province Arrived to ?
        #page.get_by_role("combobox", name="Province undefined").click()
        page.locator("#toProvince_input").click()
        page.locator("#toProvince_input").fill("Nova Scotia")
        # POP-UP Travel Route to Canada > Airport you landed into ?
        page.locator("#toAirport_input").fill("Airport of Montreal")
        # POP-UP Travel Route to Canada > Close POP-UP
        page.get_by_role("button", name="Save").click()

        step_logger( title=f"Page-22 : Canada Border Crossing {applicant_nbr}", expect="Something", actual="This thing", image_path=f"22 Canada Border Crossing {applicant_nbr}", page=page,)

        # Save and continue application
        page.get_by_role("button", name="Save and continue").click()


        # PAGE-23 : HEAD OF FAMILY - SOMEONE ASSISTED YOU
        # -----------------------------------------------------------------------------
        # Did someone help you come to Canada ?
        page.locator(f"#someoneAssistYou_radio-button-{applicant["SOMEONE_ASSISTED_YOU"][applicant["APPLICANT_SOMEONE_ASSISTED_YOU"]]}").click(force=True)
        if(applicant["APPLICANT_SOMEONE_ASSISTED_YOU"]=="Yes"):
            # POP-UP Person Assisted You > 
            page.get_by_role("button", name="Add Provide details of help").click()
            # POP-UP Person Assisted You > Last Name & First Name
            page.get_by_role("textbox", name="Surname or last name").click()
            page.get_by_role("textbox", name="Surname or last name").fill(applicant["APPLICANT_SOMEONE_ASSISTED_YOU_LAST_NAME"])
            page.get_by_role("textbox", name="Given name or first name If").click()
            page.get_by_role("textbox", name="Given name or first name If").fill(applicant["APPLICANT_SOMEONE_ASSISTED_YOU_FIRST_NAME"])
            # POP-UP Person Assisted You > Relationship
            page.get_by_role("textbox", name="Relationship").click()
            page.get_by_role("textbox", name="Relationship").fill(applicant["APPLICANT_SOMEONE_ASSISTED_YOU_RELATIONSHIP"])
            # POP-UP Person Assisted You > What type of Assistance/Help ?
            page.locator("#typeOfAssistance_select").select_option(applicant["SOMEONE_ASSISTED_YOU_HELP"][applicant["APPLICANT_SOMEONE_ASSISTED_YOU_HELP"]])
            # POP-UP Person Assisted You > 
            page.locator(f"#paidForAssistance_radio-button-{applicant["SOMEONE_ASSISTED_YOU_PAID_THEM"][applicant["APPLICANT_SOMEONE_ASSISTED_YOU_PAID_THEM"]]}").click(force=True)
            if(applicant["APPLICANT_SOMEONE_ASSISTED_YOU_PAID_THEM"]=="Yes"):
                # POP-UP Person Assisted You > Amount paid ex.: 500$ CAD
                page.get_by_role("textbox", name="Amount you paid them Write").click()
                page.get_by_role("textbox", name="Amount you paid them Write").fill(applicant["APPLICANT_SOMEONE_ASSISTED_YOU_PAID_SUM"])
            # POP-UP Person Assisted You > You know their Address ?
            page.locator(f"#knowAddress_radio-button-{applicant["SOMEONE_ASSISTED_YOU_KNOW_THEIR_ADDRESS"][applicant["APPLICANT_SOMEONE_ASSISTED_YOU_KNOW_THEIR_ADDRESS"]]}").click(force=True)
            if(applicant["APPLICANT_SOMEONE_ASSISTED_YOU_KNOW_THEIR_ADDRESS"]=="Yes"):
                # POP-UP Person Assisted You > Country of Someone who assisted you
                page.get_by_role("combobox", name="Country or territory undefined").click()
                page.get_by_role("combobox", name="Country or territory undefined").fill(applicant["APPLICANT_SOMEONE_ASSISTED_YOU_COUNTRY"])
                page.get_by_text("Canada", exact=True).click()
                # POP-UP Person Assisted You > Address of someone who assisted you
                page.get_by_role("combobox", name="Address lookup Start typing").click()
                page.get_by_role("combobox", name="Address lookup Start typing").fill(applicant["APPLICANT_SOMEONE_ASSISTED_YOU_ADDRESS"])
                page.get_by_role("combobox", name="Address lookup Start typing").press("s")
                page.locator("span.mat-option-text").click()
            # POP-UP Person Assisted You > Save & Close POP-UP
            page.get_by_role("button", name="Save").click()

        step_logger( title=f"Page-23 : Someone Assisted You {applicant_nbr}", expect="Something", actual="This thing", image_path=f"23 Someone Assisted You {applicant_nbr}", page=page,)

        # Save and continue application
        page.get_by_role("button", name="Save and continue").click()


        # PAGE-24 : HEAD OF FAMILY - TRAVELED TO OTHER COUNTRIES
        # -----------------------------------------------------------------------------
        # Countries you travelled to outside where you live or are citizen of ?
        page.locator(f"#traveledToOtherCountries_radio-button-{applicant["FOREIGN_COUNTRIES_VISITED"][applicant["APPLICANT_FOREIGN_COUNTRIES_VISITED"]]}").click(force=True)
        if(applicant["APPLICANT_FOREIGN_COUNTRIES_VISITED"]=="Yes"):
            # POP-UP Add Country Visited > 
            page.get_by_role("button", name="Add Travel details").click()
            # POP-UP Add Country Visited > Date Travel Started to Foreign Country
            page.get_by_role("group", name="* Date travel started  (").get_by_label("Select year").select_option(str(applicant["APPLICANT_FOREIGN_COUNTRIES_VISITED_START_DATE"].year))
            page.get_by_role("group", name="* Date travel started  (").get_by_label("Select month").select_option(str(applicant["APPLICANT_FOREIGN_COUNTRIES_VISITED_START_DATE"].month).zfill(2))
            # POP-UP Add Country Visited > Date Travel Ended to Foreign Country
            page.get_by_role("group", name="* Date travel ended  (").get_by_label("Select year").select_option(str(applicant["APPLICANT_FOREIGN_COUNTRIES_VISITED_END_DATE"].year))
            page.get_by_role("group", name="* Date travel ended  (").get_by_label("Select month").select_option(str(applicant["APPLICANT_FOREIGN_COUNTRIES_VISITED_END_DATE"].month).zfill(2))
            # POP-UP Add Country Visited > Foreign Country Visited ex.: Poland
            page.get_by_role("combobox", name="Country or territory undefined").click()
            page.get_by_role("combobox", name="Country or territory undefined").fill(applicant["APPLICANT_FOREIGN_COUNTRIES_VISITED_COUNTRY"])
            page.locator("span.mat-option-text").click()
            # POP-UP Add Country Visited > Location/City Visited ex.: Warsaw
            page.get_by_role("textbox", name="Location This is the location").click()
            page.get_by_role("textbox", name="Location This is the location").fill(applicant["APPLICANT_FOREIGN_COUNTRIES_VISITED_CITY"])
            # POP-UP Add Country Visited > Purpose of Travel ex.: Tourism
            page.get_by_role("textbox", name="Purpose of travel").click()
            page.get_by_role("textbox", name="Purpose of travel").fill(applicant["APPLICANT_FOREIGN_COUNTRIES_VISITED_PURPOSE"])
            # POP-UP Add Country Visited > Status in country Visited
            page.get_by_label("Status in this country or").select_option(applicant["VISITED_COUNTRY_STATUS"][applicant["APPLICANT_VISITED_COUNTRY_STATUS"]])
            if(applicant["APPLICANT_VISITED_COUNTRY_STATUS"]=="Other"):
                # POP-UP Add Country Visited > Other Status description
                page.locator("#travelHistoryOther_input").click()
                page.locator("#travelHistoryOther_input").fill(applicant["APPLICANT_VISITED_COUNTRY_STATUS_OTHER"])
            # POP-UP Add Country Visited > Close POP-UP !
            page.get_by_role("button", name="Save").click()


        # Countries you were refused entry, ordered to leave ?
        page.locator(f"#travelHistoryRefusedVisa_radio-button-{applicant["FOREIGN_COUNTRIES_REFUSED_YOU"][applicant["APPLICANT_FOREIGN_COUNTRIES_REFUSED_YOU"]]}").click()
        if(applicant["APPLICANT_FOREIGN_COUNTRIES_REFUSED_YOU"]=="Yes"):
            # POP-UP Add Countries you were Refused by > 
            page.get_by_role("button", name="Add Refusals, entries denied").click()
            # POP-UP Add Countries you were Refused by > Date Refused
            page.get_by_label("Select year").select_option(str(applicant["APPLICANT_FOREIGN_COUNTRIES_REFUSAL_DATE"].year))
            page.get_by_label("Select month").select_option(str(applicant["APPLICANT_FOREIGN_COUNTRIES_REFUSAL_DATE"].month).zfill(2))
            page.get_by_label("Select day").select_option(str(applicant["APPLICANT_FOREIGN_COUNTRIES_REFUSAL_DATE"].day))
            # POP-UP Add Countries you were Refused by > Country Refused you
            page.get_by_role("combobox", name="Country or territory undefined").click()
            page.get_by_role("combobox", name="Country or territory undefined").fill(applicant["APPLICANT_FOREIGN_COUNTRIES_REFUSED_TO"])
            page.get_by_text(applicant["APPLICANT_FOREIGN_COUNTRIES_REFUSED_TO"]).click()
            # POP-UP Add Countries you were Refused by > Details why this country Refused you ?
            page.get_by_role("textbox", name="Details").click()
            page.get_by_role("textbox", name="Details").fill(applicant["APPLICANT_FOREIGN_COUNTRIES_REFUSAL_REASON"])
            # POP-UP Add Countries you were Refused by >  Save & Close POP-UP
            page.get_by_role("button", name="Save").click()

        step_logger( title=f"Page-24 : Other Countries Visited {applicant_nbr}", expect="Something", actual="This thing", image_path=f"24 Other Countries Visited {applicant_nbr}", page=page,)

        # Save and continue application
        page.get_by_role("button", name="Save and continue").click()


        # PAGE-25 : HEAD OF FAMILY - EMPLOYMENT HISTORY
        # -----------------------------------------------------------------------------
        # Check App won't allow to move forward without submitting last 10year record of work

        # POP-UP Add a Job Experience > 
        page.get_by_role("button", name="Add Employment and other").click()
        # POP-UP Add a Job Experience > Date started this work
        page.get_by_role("group", name="* Date started  (required)").get_by_label("Select year").select_option(str(applicant["APPLICANT_JOB_START_DATE"].year))
        page.get_by_role("group", name="* Date started  (required)").get_by_label("Select month").select_option(str(applicant["APPLICANT_JOB_START_DATE"].month).zfill(2))
        # POP-UP Add a Job Experience > this is current job ?
        # if this is current job, checkmark, and no end date
        if(applicant["APPLICANT_JOB_IS_CURRENT"]):
            page.locator("span.mat-checkbox-inner-container").click(force=True)
        # if not current job, provide job 'End Date'
        if(not applicant["APPLICANT_JOB_IS_CURRENT"]):
            page.get_by_role("group", name="* Date ended  (required)").get_by_label("Select year").select_option(str(applicant["APPLICANT_JOB_END_DATE"].year))
            page.get_by_role("group", name="* Date ended  (required)").get_by_label("Select month").select_option(str(applicant["APPLICANT_JOB_END_DATE"].month).zfill(2))
        # POP-UP Add a Job Experience > Job Occupation ex.: Agriculture, farming
        page.locator("#occupation_input").fill(applicant["APPLICANT_JOB_OCCUPATION"])
        page.locator("span.mat-option-text").click()
        # POP-UP Add a Job Experience > Job title ex.: Africulture and horticulture workers
        page.locator("#jobTitle_input").fill(applicant["APPLICANT_JOB_TITLE"])
        page.locator("span.mat-option-text").click()
        # POP-UP Add a Job Experience > Job company's name ex.: Farming Co. Ukraine
        page.get_by_role("textbox", name="Company or employer name").click()
        page.get_by_role("textbox", name="Company or employer name").fill(applicant["APPLICANT_JOB_COMPANY"])
        # POP-UP Add a Job Experience > Job responsibilities ex.: Fram the land
        page.get_by_role("textbox", name="Responsibilities Enter").click()
        page.get_by_role("textbox", name="Responsibilities Enter").fill(applicant["APPLICANT_JOB_RESPONSIBILITIES"])
        # POP-UP Add a Job Experience > Job Country ex.: Ukraine
        page.get_by_role("combobox", name="Country or territory undefined").click()
        page.get_by_role("combobox", name="Country or territory undefined").fill(applicant["APPLICANT_JOB_COUNTRY"])
        page.locator("span.mat-option-text").click()
        # POP-UP Add a Job Experience > Job City ex.: Kiev
        page.get_by_role("textbox", name="City or town").click()
        page.get_by_role("textbox", name="City or town").fill(applicant["APPLICANT_JOB_CITY"])
        # POP-UP Add a Job Experience > Job Address ex.: 123 Maidan Street
        page.get_by_role("textbox", name="Street address Enter the").click()
        page.get_by_role("textbox", name="Street address Enter the").fill(applicant["APPLICANT_JOB_ADDRESS"])
        # POP-UP Add a Job Experience > Save & Close POP-UP
        page.get_by_role("button", name="Save").click()

        step_logger( title=f"Page-25 : Employment History {applicant_nbr}", expect="Something", actual="This thing", image_path=f"25 Employment History {applicant_nbr}", page=page,)

        # Save and continue application
        page.get_by_role("button", name="Save and continue").click()


        # PAGE-26 : HEAD OF FAMILY - EDUCATION HISTORY
        # -----------------------------------------------------------------------------
        # Have you studied at a Post-Secondary School

        page.locator(f"#hadPostSecondary_radio-button-{applicant["POST_SECONDARY"][applicant["APPLICANT_POST_SECONDARY"]]}-input").click(force=True)
        if(applicant["APPLICANT_POST_SECONDARY"]=="Yes"):
            # POP-UP Education >
            page.locator("button#educationDetails_add_button").click(force=True)
            # POP-UP Education > School/Institution Name ?
            page.get_by_role("textbox", name="School or institution name").click()
            page.get_by_role("textbox", name="School or institution name").fill(applicant["APPLICANT_POST_SECONDARY_INSTITUTION"])
            # POP-UP Education > Date Started Studies
            page.get_by_role("group", name="* Date studies started  (").get_by_label("Select year").select_option(str(applicant["APPLICANT_POST_SECONDARY_START_DATE"].year))
            page.get_by_role("group", name="* Date studies started  (").get_by_label("Select month").select_option(str(applicant["APPLICANT_POST_SECONDARY_START_DATE"].month).zfill(2))
            if(applicant["APPLICANT_POST_SECONDARY_CURRENTLY"]):
                # POP-UP Education > Currently Studying this program ? check mark, and no 'End Date'
                page.locator(".mat-checkbox-inner-container").click()
            if(not applicant["APPLICANT_POST_SECONDARY_CURRENTLY"]):
                # POP-UP Education > Date Finished Studies
                page.get_by_role("group", name="* Date studies ended  (").get_by_label("Select year").select_option(str(applicant["APPLICANT_POST_SECONDARY_END_DATE"].year))
                page.get_by_role("group", name="* Date studies ended  (").get_by_label("Select month").select_option(str(applicant["APPLICANT_POST_SECONDARY_END_DATE"].month).zfill(2))
            # POP-UP Education > Level of Study ? ex.: Primary School
            page.get_by_role("combobox", name="Level of study undefined").click()
            page.get_by_role("combobox", name="Level of study undefined").fill(applicant["APPLICANT_LEVEL_OF_STUDY"])
            page.locator("span.mat-option-text").click()
            # POP-UP Education > Field of Study ? ex.: 
            page.locator("#fieldOfStudy_input").click()
            page.locator("#fieldOfStudy_input").fill(applicant["APPLICANT_FIELD_OF_STUDY"])
            page.locator("span.mat-option-text").click()
            # POP-UP Education > Holds a Diploma ? Yes or No
            page.locator(f"#hadCertOrDiploma_radio-button-{applicant["POST_SECONDARY_DIPLOMA"][applicant["APPLICANT_POST_SECONDARY_DIPLOMA"]]}").click(force=True)
            if(applicant["APPLICANT_POST_SECONDARY_DIPLOMA"]=="Yes"):
                # POP-UP Education > Diploma title ex.: Masters in Agriculture
                page.get_by_role("textbox", name="What is the degree, diploma").click()
                page.get_by_role("textbox", name="What is the degree, diploma").fill(applicant["APPLICANT_POST_SECONDARY_DIPLOMA_TITLE"])
            # POP-UP Education > Country of institution ex.: Ukraine
            page.get_by_role("combobox", name="Country or territory undefined").click()
            page.get_by_role("combobox", name="Country or territory undefined").fill(applicant["APPLICANT_POST_SECONDARY_COUNTRY"])
            page.get_by_text(applicant["APPLICANT_POST_SECONDARY_COUNTRY"]).click()
            # POP-UP Education > City of institution ex.: Kiev
            page.get_by_role("textbox", name="City or town").click()
            page.get_by_role("textbox", name="City or town").fill(applicant["APPLICANT_POST_SECONDARY_CITY"])
            # POP-UP Education > Address of institution
            page.get_by_role("textbox", name="Street address Enter the").click()
            page.get_by_role("textbox", name="Street address Enter the").fill(applicant["APPLICANT_POST_SECONDARY_ADDRESS"])
            # POP-UP Education > Save & Close POP-UP !
            page.get_by_role("button", name="Save").click()

        step_logger( title=f"Page-26 : Education History {applicant_nbr}", expect="Something", actual="This thing", image_path=f"26 Education History {applicant_nbr}", page=page,)

        # Save and continue application
        page.get_by_role("button", name="Save and continue").click()


        # PAGE-27 : HEAD OF FAMILY - SERVED IN A MILITARY
        # -----------------------------------------------------------------------------
        # Does your country of origin have mandatory military service ?
        page.locator(f"#mandatoryMilitaryCountry_radio-button-{applicant["COUNTRY_HAS_MANDATORY_MILITARY_SERVICE"][applicant["APPLICANT_COUNTRY_HAS_MANDATORY_MILITARY_SERVICE"]]}-input").click(force=True)
        # Did you serve in a military, militia...etc
        page.locator(f"#servedMilitaryOrOther_radio-button-{applicant["SERVED_IN_MILITARY"][applicant["APPLICANT_SERVED_IN_MILITARY"]]}").click(force=True)
        # If did NOT serve in any Military, provide explanation
        
        # REMOVED IN R38 BUILD #2
        #if(applicant["APPLICANT_SERVED_IN_MILITARY"]=="No"):
        #    page.get_by_role("textbox", name="Provide an explanation").click()
        #    page.get_by_role("textbox", name="Provide an explanation").fill("Never dealt with the military")
        
        if(applicant["APPLICANT_SERVED_IN_MILITARY"]=="Yes"):
            # POP-UP Add Military positions > 
            page.get_by_role("button", name="Add Military positions").click()
            # POP-UP Add Military positions > 
            page.get_by_role("textbox", name="Name of group").click()
            page.get_by_role("textbox", name="Name of group").fill(applicant["APPLICANT_MILITARY_SERVICE_GROUP"])
            # POP-UP Add Military positions > Military Rank ?
            page.get_by_role("textbox", name="Your rank").click()
            page.get_by_role("textbox", name="Your rank").fill(applicant["APPLICANT_MILITARY_SERVICE_RANK"])
            # POP-UP Add Military positions > Date Military service started ?
            page.get_by_role("group", name="* Date started  (required)").get_by_label("Select year").select_option(str(applicant["APPLICANT_MILITARY_SERVICE_DATE_START"].year))
            page.get_by_role("group", name="* Date started  (required)").get_by_label("Select month").select_option(str(applicant["APPLICANT_MILITARY_SERVICE_DATE_START"].month).zfill(2))
            if(applicant["APPLICANT_MILITARY_SERVICE_CURRENTLY"]):
                # POP-UP Add Military positions > 
                page.locator(".mat-checkbox-inner-container").click()
            if(not applicant["APPLICANT_MILITARY_SERVICE_CURRENTLY"]):
                # POP-UP Add Military positions > 
                page.get_by_role("group", name="* Date ended  (required)").get_by_label("Select year").select_option(str(applicant["APPLICANT_MILITARY_SERVICE_DATE_END"].year))
                page.get_by_role("group", name="* Date ended  (required)").get_by_label("Select month").select_option(str(applicant["APPLICANT_MILITARY_SERVICE_DATE_END"].month).zfill(2))
                # POP-UP Add Military positions > Reason your service ended ?
                page.get_by_label("Reason your service ended").select_option(applicant["MILITARY_SERVICE_END_REASON"][applicant["APPLICANT_MILITARY_SERVICE_END_REASON"]])
                if(applicant["APPLICANT_MILITARY_SERVICE_END_REASON"]=="Discharged (please provide reason)"):
                    # POP-UP Add Military positions > Reason service ended
                    page.get_by_role("textbox", name="Tell us why your service ended").click()
                    page.get_by_role("textbox", name="Tell us why your service ended").fill(applicant["APPLICANT_MILITARY_SERVICE_END_REASON_DISCHARGED"])
                if(applicant["APPLICANT_MILITARY_SERVICE_END_REASON"]=="Employment terminated (please provide reason)"):
                    # POP-UP Add Military positions > Reason service ended
                    page.get_by_role("textbox", name="Tell us why your service ended").click()
                    page.get_by_role("textbox", name="Tell us why your service ended").fill(applicant["APPLICANT_MILITARY_SERVICE_END_REASON_TERMINATED"])
                if(applicant["APPLICANT_MILITARY_SERVICE_END_REASON"]=="Other (please provide reason)"):
                    # POP-UP Add Military positions > Reason service ended
                    page.get_by_role("textbox", name="Tell us why your service ended").click()
                    page.get_by_role("textbox", name="Tell us why your service ended").fill(applicant["APPLICANT_MILITARY_SERVICE_END_REASON_OTHER"])
            # POP-UP Add Military positions > was your service mandatory or you volunteered ?
            page.locator(f"#conscriptionService_radio-button-{applicant["MILITARY_SERVICE_TYPE"][applicant["APPLICANT_MILITARY_SERVICE_TYPE"]]}").click(force=True)
            # POP-UP Education > Save & Close POP-UP !
            page.get_by_role("button", name="Save").click()

            # Answer additional questions if you did serve in a military > 
            # Were you involved in Military Combat ?
            page.locator(f"#militaryCombatService_radio-button-{applicant["INVOLVED_IN_COMBAT"][applicant["APPLICANT_INVOLVED_IN_COMBAT"]]}").click()
            page.get_by_role("textbox", name="Include details below").click()
            page.get_by_role("textbox", name="Include details below").fill(applicant["APPLICANT_INVOLVED_IN_COMBAT_DETAILS"])
            # Did you participate in Arrests, Interrogations, or Detentions ?
            page.locator(f"#involvedInArrestsOrDetentions_radio-button-{applicant["PARTICIPATED_IN_ARRESTS"][applicant["APPLICANT_PARTICIPATED_IN_ARRESTS"]]}").click()
            page.get_by_role("textbox", name="Include details of your").click()
            page.get_by_role("textbox", name="Include details of your").fill(applicant["APPLICANT_PARTICIPATED_IN_ARRESTS_REASON"])
            # Was there Protest and Riots during your service ?
            page.locator(f"#involvedInCivilUnrest_radio-button-{applicant["SERVED_DURING_PROTESTS"][applicant["APPLICANT_SERVED_DURING_PROTESTS"]]}").click()
            page.locator("#detailsAboutCivilUnrest_txtArea").click()
            page.locator("#detailsAboutCivilUnrest_txtArea").fill(applicant["APPLICANT_SERVED_DURING_PROTESTS_REASON"])
            # Did you witness or participate in ill treatment of prisoners or civilians ?
            page.locator(f"#witnessIllTreatment_radio-button-{applicant["PRISONERS_ILL_TREATMENT"][applicant["APPLICANT_PRISONERS_ILL_TREATMENT"]]}").click()
            page.locator("#detailsAboutWitnessIllTreatment_txtArea").click()
            page.locator("#detailsAboutWitnessIllTreatment_txtArea").fill(applicant["APPLICANT_PRISONERS_ILL_TREATMENT_REASON"])
            # Did you receive medals for your service ?
            page.locator(f"#receivedMedalsorAwards_radio-button-{applicant["RECEIVED_MEDALS"][applicant["APPLICANT_RECEIVED_MEDALS"]]}").click()
            page.get_by_role("textbox", name="Include the name(s), date(s").click()
            page.get_by_role("textbox", name="Include the name(s), date(s").fill(applicant["APPLICANT_RECEIVED_MEDALS_REASON"])
            # Did you receive special training ?
            page.locator(f"#receivedSpecialTraining_radio-button-{applicant["MILITARY_TRAINING"][applicant["APPLICANT_MILITARY_TRAINING"]]}").click()
            page.get_by_role("textbox", name="Indicate type(s), location(s").click()
            page.get_by_role("textbox", name="Indicate type(s), location(s").fill(applicant["APPLICANT_MILITARY_TRAINING_REASON"])

        step_logger( title=f"Page-26 : Served In A Military {applicant_nbr}", expect="Something", actual="This thing", image_path=f"27 Served in a Military {applicant_nbr}", page=page,)

        # Save and continue application
        page.get_by_role("button", name="Save and continue").click()


        # PAGE-27A : HEAD OF FAMILY - MILITARY POSTS OR UNITS HISTORY
        # -----------------------------------------------------------------------------
        # if applicant declared having served in a Military in previous section, they need to provide more info (additional PAGE-27A)
        if(applicant["APPLICANT_SERVED_IN_MILITARY"]=="Yes"):
            # Alert Message 
            expect(page.locator("div.content div.title")).to_contain_text("The following rank(s) need posts or units assigned:")
            expect(page.locator("div.content div.body")).to_contain_text(applicant["APPLICANT_MILITARY_SERVICE_RANK"])
            # next button disabled
            expect(page.get_by_role("button", name="Save and continue")).to_be_disabled()
            # For each Military positions/Rank 'APPLICANT_MILITARY_SERVICE_RANK' Add details >
            page.get_by_role("button", name="Add").click()
            # POP-UP Military Unit Details > Rank(s) declared previously ex.: "1" = Sargent ...etc
            page.get_by_label("Which rank is this post for?").select_option("1")
            # POP-UP Military Unit Details > Type of Unit
            page.get_by_role("textbox", name="Type of unit").click()
            page.get_by_role("textbox", name="Type of unit").fill(applicant["APPLICANT_UNIT_TYPE"])
            # POP-UP Military Unit Details > Name of Unit
            page.locator("#nameOfUnit_input").click()
            page.get_by_role("textbox", name="Name of unit").fill(applicant["APPLICANT_UNIT_NAME"])
            # POP-UP Military Unit Details > Position Title
            page.get_by_role("textbox", name="Title").click()
            page.get_by_role("textbox", name="Title").fill(applicant["APPLICANT_MILITARY_TITLE"])
            # POP-UP Military Unit Details > Start Date
            page.get_by_role("group", name="* Date started  (required)").get_by_label("Select year").select_option(str(applicant["APPLICANT_MILITARY_UNIT_START_DATE"].year))
            page.get_by_role("group", name="* Date started  (required)").get_by_label("Select month").select_option(str(applicant["APPLICANT_MILITARY_UNIT_START_DATE"].month).zfill(2))
            # POP-UP Military Unit Details > End Date
            page.get_by_role("group", name="* Date ended  (required)").get_by_label("Select year").select_option(str(applicant["APPLICANT_MILITARY_UNIT_END_DATE"].year))
            page.get_by_role("group", name="* Date ended  (required)").get_by_label("Select month").select_option(str(applicant["APPLICANT_MILITARY_UNIT_END_DATE"].month).zfill(2))
            # POP-UP Military Unit Details > Military Service Type ? Mandatory or Volunteer
            page.locator(f"#conscriptionService_radio-button-{applicant["MILITARY_SERVICE_TYPE"][applicant["APPLICANT_MILITARY_SERVICE_TYPE"]]}-input").click(force=True)
            # POP-UP Military Unit Details > Number of people you supervised ?
            page.get_by_role("textbox", name="Number of people you").click()
            page.get_by_role("textbox", name="Number of people you").fill(applicant["APPLICANT_MILITARY_PEOPLE_SUPERVISED"])
            # POP-UP Military Unit Details > Military Country
            page.get_by_role("combobox", name="Country or territory undefined").click()
            page.get_by_role("combobox", name="Country or territory undefined").fill(applicant["APPLICANT_MILITARY_COUNTRY"])
            page.get_by_text(applicant["APPLICANT_MILITARY_COUNTRY"]).click()
            # POP-UP Military Unit Details > Military City
            page.get_by_role("textbox", name="City or town").click()
            page.get_by_role("textbox", name="City or town").fill(applicant["APPLICANT_MILITARY_CITY"])
            # POP-UP Military Unit Details > Military Base/Office Location
            page.get_by_role("textbox", name="Base or office").click()
            page.get_by_role("textbox", name="Base or office").fill(applicant["APPLICANT_MILITARY_BASE_OFFICE"])
            # POP-UP Military Unit Details >
            page.get_by_role("textbox", name="Name and rank of your immediate supervising officer").click()
            page.get_by_role("textbox", name="Name and rank of your immediate supervising officer").fill(applicant["APPLICANT_MILITARY_SUPERVISING_OFFICER"])
            # POP-UP Military Unit Details >
            page.get_by_role("textbox", name="Name and rank of your unit or").click()
            page.get_by_role("textbox", name="Name and rank of your unit or").fill(applicant["APPLICANT_MILITARY_REGIMENT_COMMANDER"])
            # POP-UP Military Unit Details >
            page.get_by_role("textbox", name="Name and rank of your operational group or corps commander").click()
            page.get_by_role("textbox", name="Name and rank of your operational group or corps commander").fill(applicant["APPLICANT_MILITARY_OPS_COMMANDER"])
            # POP-UP Military Unit Details >
            page.get_by_role("textbox", name="Your duties").click()
            page.get_by_role("textbox", name="Your duties").fill(applicant["APPLICANT_MILITARY_DUTIES"])
            # POP-UP Military Unit Details > Save & Close POP-UP
            page.get_by_role("button", name="Save").click()

            step_logger( title=f"Page-27A : Military Posts or Units History {applicant_nbr}", expect="Something", actual="This thing", image_path=f"27A Military Posts or units history {applicant_nbr}", page=page,)

            # Save and continue application
            page.get_by_role("button", name="Save and continue").click()


        # PAGE-28 : HEAD OF FAMILY - POLICE HISTORY
        # -----------------------------------------------------------------------------
        # Did you serve in any police force or law enforcement ?
        page.locator(f"#servedInPolice_radio-button-{applicant["POLICE_SERVICE"][applicant["APPLICANT_POLICE_SERVICE"]]}").click(force=True)
        if(applicant["APPLICANT_POLICE_SERVICE"]=="Yes"):
            # POP-UP Add Police position > 
            page.get_by_role("button", name="Add Police positions").click()
            # POP-UP Add Police position > Police Rank
            page.get_by_role("textbox", name="Rank").click()
            page.get_by_role("textbox", name="Rank").fill(applicant["APPLICANT_POLICE_RANK"])
            # POP-UP Add Police position > Police Start Date
            page.get_by_role("group", name="* Date started  (required)").get_by_label("Select year").select_option(str(applicant["APPLICANT_POLICE_START_DATE"].year))
            page.get_by_role("group", name="* Date started  (required)").get_by_label("Select month").select_option(str(applicant["APPLICANT_POLICE_START_DATE"].month).zfill(2))
            if(applicant["APPLICANT_POLICE_CURRENTLY"]):
                # POP-UP Add Police position > current job ? if yes, no End Date
                page.locator(".mat-checkbox-inner-container").click()
            if(not applicant["APPLICANT_POLICE_CURRENTLY"]):
                # POP-UP Add Police position > Police Date End
                page.get_by_role("group", name="* Date ended  (required)").get_by_label("Select year").select_option(str(applicant["APPLICANT_POLICE_END_DATE"].year))
                page.get_by_role("group", name="* Date ended  (required)").get_by_label("Select month").select_option(str(applicant["APPLICANT_POLICE_END_DATE"].month).zfill(2))
                # POP-UP Add Police position > Reason Police Service Ended ?
                page.get_by_role("combobox", name="Reason your service ended").click()
                page.get_by_text(applicant["APPLICANT_POLICE_ENDED_REASON"]).click()
                # POP-UP Add Police position >
                if(applicant["APPLICANT_POLICE_ENDED_REASON"]=="Discharged (please provide reason for discharge)"):
                    # POP-UP Add Police position > Reason Discharged
                    page.get_by_role("textbox", name="Tell us why your service ended").click()
                    page.get_by_role("textbox", name="Tell us why your service ended").fill("Discharged cuz")
                if(applicant["APPLICANT_POLICE_ENDED_REASON"]=="Employment terminated (please provide reason why)"):
                    # POP-UP Add Police position > Reason Terminated
                    page.get_by_role("textbox", name="Tell us why your service ended").click()
                    page.get_by_role("textbox", name="Tell us why your service ended").fill("Terminated job cuz")
                if(applicant["APPLICANT_POLICE_ENDED_REASON"]=="Other (please provide details)"):
                    # POP-UP Add Police position > Reason Other
                    page.get_by_role("textbox", name="Tell us why your service ended").click()
                    page.get_by_role("textbox", name="Tell us why your service ended").fill("other reason cuz")
            # POP-UP Add Police position > 
            page.locator(f"#conscriptionService_radio-button-{applicant["MANDATORY_SERVICE"][applicant["APPLICANT_POLICE_MANDATORY_SERVICE"]]}-input").click(force=True)
            # POP-UP Military Unit Details > Save & Close POP-UP
            page.get_by_role("button", name="Save").click()


            # Additional questions > If served in Police, Answer extra questions
            page.wait_for_load_state("networkidle")
            page.wait_for_timeout(1000)
            # Additional questions > 
            page.locator(f"#militaryCombatService_radio-button-{applicant["POLICE_COMBAT"][applicant["APPLICANT_POLICE_COMBAT"]]}").click(force=True)
            page.get_by_role("textbox", name="Provide more details Include").click()
            page.get_by_role("textbox", name="Provide more details Include").fill(applicant["APPLICANT_POLICE_COMBAT_REASON"])
            # Additional questions > 
            page.locator(f"#involvedInArrestsOrDetentions_radio-button-{applicant["POLICE_ARRESTS"][applicant["APPLICANT_POLICE_ARRESTS"]]}").click(force=True)
            page.get_by_role("textbox", name="Include details of your").click()
            page.get_by_role("textbox", name="Include details of your").fill(applicant["APPLICANT_POLICE_ARRESTS_REASON"])
            # Additional questions > 
            page.locator(f"#involvedInCivilUnrest_radio-button-{applicant["POLICE_PROTESTS"][applicant["APPLICANT_POLICE_PROTESTS"]]}").click(force=True)
            page.locator("#detailsAboutCivilUnrest_txtArea").click()
            page.locator("#detailsAboutCivilUnrest_txtArea").fill(applicant["APPLICANT_POLICE_PROTESTS_REASON"])
            # Additional questions > 
            page.locator(f"#witnessIllTreatment_radio-button-{applicant["POLICE_ILL_TREATMENT"][applicant["APPLICANT_POLICE_ILL_TREATMENT"]]}").click(force=True)
            page.locator("#detailsAboutWitnessIllTreatment_txtArea").click()
            page.locator("#detailsAboutWitnessIllTreatment_txtArea").fill(applicant["APPLICANT_POLICE_ILL_TREATMENT_REASON"])
            # Additional questions > 
            page.locator(f"#receivedMedalsorAwards_radio-button-{applicant["POLICE_MEDALS"][applicant["APPLICANT_POLICE_MEDALS"]]}").click(force=True)
            page.get_by_role("textbox", name="Include the name(s), date(s").click()
            page.get_by_role("textbox", name="Include the name(s), date(s").fill(applicant["APPLICANT_POLICE_MEDALS_REASON"])
            # Additional questions > 
            page.locator(f"#receivedSpecialTraining_radio-button-{applicant["POLICE_TRAINING"][applicant["APPLICANT_POLICE_TRAINING"]]}").click(force=True)
            page.get_by_role("textbox", name="Indicate type(s), location(s").click()
            page.get_by_role("textbox", name="Indicate type(s), location(s").fill(applicant["APPLICANT_POLICE_TRAINING_REASON"])

        step_logger( title=f"Page-28 : Served in a Police {applicant_nbr}", expect="Something", actual="This thing", image_path=f"28 Served in a Police {applicant_nbr}", page=page,)

        # Save and continue application
        page.get_by_role("button", name="Save and continue").click()


        # PAGE-28A : HEAD OF FAMILY - POLICE POSTS OR UNITS HISTORY
        # -----------------------------------------------------------------------------

        # if applicant declared having served for a Police Force in previous section, they need to provide more info (additional PAGE-28A)
        if(applicant["APPLICANT_POLICE_SERVICE"]=="Yes"):
            # Alert Message 
            expect(page.locator("div.content div.title")).to_contain_text("The following rank(s) need posts or units assigned:")
            expect(page.locator("div.content div.body")).to_contain_text(applicant["APPLICANT_POLICE_RANK"])
            # next button disabled
            expect(page.get_by_role("button", name="Save and continue")).to_be_disabled()

            # POP-UP Police Job Details > For each POLICE positions/Rank 'APPLICANT_POLICE_RANK' Add details >
            # POP-UP Police Job Details >
            page.get_by_role("button", name="Add").click()
            # POP-UP Police Job Details > Police Rank ex.: APPLICANT_POLICE_RANK="Police Chief"
            page.get_by_label("Which rank is this post for?").select_option("1")
            # POP-UP Police Job Details > Police Jurisdiction ?
            page.get_by_role("textbox", name="Jurisdiction Municipal,").click()
            page.get_by_role("textbox", name="Jurisdiction Municipal,").fill(applicant["APPLICANT_POLICE_JURISDICTION"])
            # POP-UP Police Job Details > Police Unit name ?
            page.get_by_role("textbox", name="Name of unit").click()
            page.get_by_role("textbox", name="Name of unit").fill(applicant["APPLICANT_POLICE_UNIT"])
            # POP-UP Police Job Details > Police Job Title ?
            page.get_by_role("textbox", name="Your title").click()
            page.get_by_role("textbox", name="Your title").fill(applicant["APPLICANT_POLICE_TITLE"])
            # POP-UP Police Job Details > Date Police Job Started ?
            page.get_by_role("group", name="* Date started  (required)").get_by_label("Select year").select_option(str(applicant["APPLICANT_POLICE_START_DATE"].year))
            page.get_by_role("group", name="* Date started  (required)").get_by_label("Select month").select_option(str(applicant["APPLICANT_POLICE_START_DATE"].month).zfill(2))
            # POP-UP Police Job Details > Date Police job ended ?
            page.get_by_role("group", name="* Date ended  (required)").get_by_label("Select year").select_option(str(applicant["APPLICANT_POLICE_END_DATE"].year))
            page.get_by_role("group", name="* Date ended  (required)").get_by_label("Select month").select_option(str(applicant["APPLICANT_POLICE_END_DATE"].month).zfill(2))
            # POP-UP Police Job Details > Polic Employees you supervised ?
            page.locator("input#nbrOfPeopleSupervised_input").click()
            page.get_by_role("textbox", name="Number of people you").fill(applicant["APPLICANT_POLICE_EMPLOYEES"])
            # POP-UP Police Job Details > Police Country ?
            page.get_by_role("combobox", name="Country or territory undefined").click()
            page.get_by_role("combobox", name="Country or territory undefined").fill(applicant["APPLICANT_POLICE_COUNTRY"])
            page.get_by_text(applicant["APPLICANT_POLICE_COUNTRY"]).click()
            # POP-UP Police Job Details > Police City ?
            page.get_by_role("textbox", name="City or town").click()
            page.get_by_role("textbox", name="City or town").fill(applicant["APPLICANT_POLICE_CITY"])
            # POP-UP Police Job Details >Police Base office ?
            page.get_by_role("textbox", name="Base or office").click()
            page.get_by_role("textbox", name="Base or office").fill(applicant["APPLICANT_POLICE_OFFICE"])
            # POP-UP Police Job Details >
            page.get_by_role("textbox", name="Name and rank of your immediate supervising officer").click()
            page.get_by_role("textbox", name="Name and rank of your immediate supervising officer").fill(applicant["APPLICANT_POLICE_SUPERVISOR"])
            # POP-UP Police Job Details >
            page.get_by_role("textbox", name="Name and rank of your unit or").click()
            page.get_by_role("textbox", name="Name and rank of your unit or").fill(applicant["APPLICANT_POLICE_COMMANDER"])
            # POP-UP Police Job Details >
            page.get_by_role("textbox", name="Your duties").click()
            page.get_by_role("textbox", name="Your duties").fill(applicant["APPLICANT_POLICE_DUTIES"])
            # POP-UP Police Job Details > Save & Close POP-UP
            page.get_by_role("button", name="Save").click()

            step_logger( title=f"Page-28A : Police Units {applicant_nbr}", expect="Something", actual="This thing", image_path=f"28A Police Units {applicant_nbr}", page=page,)

            # Save and continue application
            page.get_by_role("button", name="Save and continue").click()


        # PAGE-29 : HEAD OF FAMILY - HELD GOVERNMENT POSITION
        # -----------------------------------------------------------------------------
        page.locator(f"#hadGovernmentPosition_radio-button-{applicant["GOVERNMENT_POSITION"][applicant["APPLICANT_GOVERNMENT_POSITION"]]}").click(force=True)
        if(applicant["APPLICANT_GOVERNMENT_POSITION"]=="Yes"):
            # POP-UP Add Government position > 
            page.get_by_role("button", name="Add Government positions").click()
            # POP-UP Add Government position > 
            page.get_by_role("textbox", name="Department, ministry, or").click()
            page.get_by_role("textbox", name="Department, ministry, or").fill(applicant["APPLICANT_GOVERNMENT_MINISTRY"])
            # POP-UP Add Government position > Date Started work in government ?
            page.get_by_role("group", name="* Date started  (required)").get_by_label("Select year").select_option(str(applicant["APPLICANT_GOVERNMENT_DATE_START"].year))
            page.get_by_role("group", name="* Date started  (required)").get_by_label("Select month").select_option(str(applicant["APPLICANT_GOVERNMENT_DATE_START"].month).zfill(2))
            # POP-UP Add Government position > Currently in government ? if yes, no End Date required
            if(applicant["APPLICANT_GOVERNMENT_CURRENTLY"]):
                page.locator(".mat-checkbox-inner-container").click()
            # POP-UP Add Government position > if not in government currently, what Date Ended work in government ?
            if(not applicant["APPLICANT_GOVERNMENT_CURRENTLY"]):
                page.get_by_role("group", name="* Date ended  (required)").get_by_label("Select year").select_option(str(applicant["APPLICANT_GOVERNMENT_DATE_END"].year))
                page.get_by_role("group", name="* Date ended  (required)").get_by_label("Select month").select_option(str(applicant["APPLICANT_GOVERNMENT_DATE_END"].month).zfill(2))
                # POP-UP Add Government position > Reason you left government ?
                page.get_by_label("Reason your service ended").select_option(applicant["GOVERNMENT_ENDED"][applicant["APPLICANT_GOVERNMENT_ENDED"]])
                if(applicant["APPLICANT_GOVERNMENT_ENDED"]=="Discharged (please provide reason for discharge)"):
                    page.get_by_role("textbox", name="Tell us why your service ended").click()
                    page.get_by_role("textbox", name="Tell us why your service ended").fill("i was discharged for no reason")
                if(applicant["APPLICANT_GOVERNMENT_ENDED"]=="Employment terminated (please provide reason why)"):
                    page.get_by_role("textbox", name="Tell us why your service ended").click()
                    page.get_by_role("textbox", name="Tell us why your service ended").fill("job terminated cuz stuff")
                if(applicant["APPLICANT_GOVERNMENT_ENDED"]=="Other (please provide details)"):
                    page.get_by_role("textbox", name="Tell us why your service ended").click()
                    page.get_by_role("textbox", name="Tell us why your service ended").fill("other reasons cuz")
            # POP-UP Add Government position > Save & close POP-UP !
            page.get_by_role("button", name="Save").click()

            # ADDITIONAL QUESTIONS - If Held Government Positions(s), Answer Extra Question(s)
            page.wait_for_load_state("networkidle")
            page.wait_for_timeout(1000)

            # Involved in Combat ?
            page.locator(f"#involvedInCombatService_radio-button-{applicant["GOVERNMENT_COMBAT"][applicant["APPLICANT_GOVERNMENT_COMBAT"]]}").click(force=True)
            page.get_by_role("textbox", name="Provide more details Include").click()
            page.get_by_role("textbox", name="Provide more details Include").fill(applicant["APPLICANT_GOVERNMENT_COMBAT_REASON"])
            # Involved in Arrests/Detentions ?
            page.locator(f"#involvedInArrestsOrDetentions_radio-button-{applicant["GOVERNMENT_ARRESTING"][applicant["APPLICANT_GOVERNMENT_ARRESTING"]]}").click(force=True)
            page.get_by_role("textbox", name="Include details of your").click()
            page.get_by_role("textbox", name="Include details of your").fill(applicant["APPLICANT_GOVERNMENT_ARRESTING_REASON"])
            # Involved in Civil Unrest, Riots, Protests ?
            page.locator(f"#involvedInCivilUnrest_radio-button-{applicant["GOVERNMENT_PROTESTS"][applicant["APPLICANT_GOVERNMENT_PROTESTS"]]}").click(force=True)
            page.locator("#detailsAboutCivilUnrest_txtArea").click()
            page.locator("#detailsAboutCivilUnrest_txtArea").fill(applicant["APPLICANT_GOVERNMENT_PROTESTS_REASON"])
            # Involved in Civil Unrest, Riots, Protests ?
            page.locator(f"#witnessIllTreatment_radio-button-{applicant["GOVERNMENT_ILL_TREATMENT"][applicant["APPLICANT_GOVERNMENT_ILL_TREATMENT"]]}").click(force=True)
            page.locator("#detailsAboutWitnessIllTreatment_txtArea").click()
            page.locator("#detailsAboutWitnessIllTreatment_txtArea").fill(applicant["APPLICANT_GOVERNMENT_ILL_TREATMENT_REASON"])
            # Received Medals or Awards ?
            page.locator(f"#receivedMedalsorAwards_radio-button-{applicant["GOVERNMENT_MEDALS"][applicant["APPLICANT_GOVERNMENT_MEDALS"]]}").click(force=True)
            page.get_by_role("textbox", name="Include the name(s), date(s").click()
            page.get_by_role("textbox", name="Include the name(s), date(s").fill(applicant["APPLICANT_GOVERNMENT_MEDALS_REASON"])
            # Received Special Training ?
            page.locator(f"#receivedSpecialTraining_radio-button-{applicant["GOVERNMENT_TRAINING"][applicant["APPLICANT_GOVERNMENT_TRAINING"]]}").click(force=True)
            page.get_by_role("textbox", name="Indicate type(s), location(s").click()
            page.get_by_role("textbox", name="Indicate type(s), location(s").fill(applicant["APPLICANT_GOVERNMENT_TRAINING_REASON"])

        step_logger( title=f"Page-29 : Served in Government {applicant_nbr}", expect="Something", actual="This thing", image_path=f"29 Served in Government {applicant_nbr}", page=page,)

        # Save and continue application
        page.get_by_role("button", name="Save and continue").click()


        # PAGE-29A : HEAD OF FAMILY - HELD GOVERNMENT POSITION DETAILS
        # -----------------------------------------------------------------------------
        # if applicant declared having served in Government in the previous section, they need to provide more info (additional PAGE-29A)
        if(applicant["APPLICANT_GOVERNMENT_POSITION"]=="Yes"):
            # Alert Message 
            expect(page.locator("div.content div.title")).to_contain_text("The following position(s) need posts or units assigned:")
            expect(page.locator("div.content div.body")).to_contain_text(applicant["APPLICANT_GOVERNMENT_MINISTRY"])
            # next button disabled
            expect(page.get_by_role("button", name="Save and continue")).to_be_disabled()

            # POP-UP Add Government Position > 
            page.get_by_role("button", name="Add").click()
            # POP-UP Add Government Position > 
            page.get_by_label("Which department, ministry,").select_option("1")
            # POP-UP Add Government Position > Government Unit ?
            page.get_by_role("textbox", name="Name of unit").click()
            page.get_by_role("textbox", name="Name of unit").fill(applicant["APPLICANT_GOVERNMENT_UNIT"])
            # POP-UP Add Government Position > Government Position Title ?
            page.get_by_role("textbox", name="Your title").click()
            page.get_by_role("textbox", name="Your title").fill(applicant["APPLICANT_GOVERNMENT_TITLE"])
            # POP-UP Add Government Position > Government Rank ?
            page.locator("#rank_input").click()
            page.locator("#rank_input").fill(applicant["APPLICANT_GOVERNMENT_RANK"])
            # POP-UP Add Government Position > Ranks between you and the Minister ?
            page.get_by_role("textbox", name="Number of ranks between you").click()
            page.get_by_role("textbox", name="Number of ranks between you").fill(applicant["APPLICANT_GOVERNMENT_RANKS_BETWEEN"])
            # POP-UP Add Government Position > Total ranks in the Ministry ?
            page.get_by_role("textbox", name="Total number of ranks in the").click()
            page.get_by_role("textbox", name="Total number of ranks in the").fill(applicant["APPLICANT_GOVERNMENT_RANKS_TOTAL"])
            # POP-UP Add Government Position > Start Date with Government
            page.get_by_role("group", name="* Date started  (required)").get_by_label("Select year").select_option(str(applicant["APPLICANT_GOVERNMENT_START_DATE"].year))
            page.get_by_role("group", name="* Date started  (required)").get_by_label("Select month").select_option(str(applicant["APPLICANT_GOVERNMENT_START_DATE"].month).zfill(2))
            if(applicant["APPLICANT_GOVERNMENT_CURRENTLY"]):
                # POP-UP Add Government Position > Currently working in Government ? if yes, checkmark, and no End Date
                page.locator(".mat-checkbox-inner-container").click()
            if(not applicant["APPLICANT_GOVERNMENT_CURRENTLY"]):
                # POP-UP Add Government Position > if not currently with government, what is End Date with Government ? 
                page.get_by_role("group", name="* Date ended  (required)").get_by_label("Select year").select_option(str(applicant["APPLICANT_GOVERNMENT_END_DATE"].year))
                page.get_by_role("group", name="* Date ended  (required)").get_by_label("Select month").select_option(str(applicant["APPLICANT_GOVERNMENT_END_DATE"].month).zfill(2))
            # POP-UP Add Government Position > People under your supervision ?
            page.get_by_role("textbox", name="Number of people you").click()
            page.get_by_role("textbox", name="Number of people you").fill(applicant["APPLICANT_GOVERNMENT_SUBORDINATES"])
            # POP-UP Add Government Position > Government position has financial authority ?
            page.locator(f"#haveFinancialAuthority_radio-button-{applicant["GOVERNMENT_FINANCIAL_AUTHORITY"][applicant["APPLICANT_GOVERNMENT_FINANCIAL_AUTHORITY"]]}").click(force=True)
            if(applicant["APPLICANT_GOVERNMENT_FINANCIAL_AUTHORITY"]=="Yes"):
                # POP-UP Add Government Position > 
                page.get_by_role("textbox", name="Provide details regarding the").click()
                page.get_by_role("textbox", name="Provide details regarding the").fill(applicant["APPLICANT_GOVERNMENT_FINANCIAL_AUTHORITY_DETAILS"])
            # POP-UP Add Government Position > 
            page.get_by_role("combobox", name="Country or territory undefined").click()
            page.get_by_role("combobox", name="Country or territory undefined").fill(applicant["APPLICANT_GOVERNMENT_COUNTRY"])
            page.get_by_text(applicant["APPLICANT_GOVERNMENT_COUNTRY"], exact=True).click()
            # POP-UP Add Government Position > 
            page.get_by_role("textbox", name="City or town").click()
            page.get_by_role("textbox", name="City or town").fill(applicant["APPLICANT_GOVERNMENT_CITY"])
            # POP-UP Add Government Position > Title of immediate Supervisor ?
            page.get_by_role("textbox", name="Name and title of your immediate supervisor").click()
            page.get_by_role("textbox", name="Name and title of your immediate supervisor").fill(applicant["APPLICANT_GOVERNMENT_SUPERVISOR"])
            # POP-UP Add Government Position > Name of department head ?
            page.get_by_role("textbox", name="Name and title of your department head").click()
            page.get_by_role("textbox", name="Name and title of your department head").fill(applicant["APPLICANT_GOVERNMENT_DEPARTMENT_HEAD"])
            # POP-UP Add Government Position > 
            page.get_by_role("textbox", name="Your duties").click()
            page.get_by_role("textbox", name="Your duties").fill(applicant["APPLICANT_GOVERNMENT_DUTIES"])
            # POP-UP Add Government Position > Save & Close POP-UP !
            page.get_by_role("button", name="Save").click()

            step_logger( title=f"Page-29A : Government positions {applicant_nbr}", expect="Something", actual="This thing", image_path=f"29 Government positions {applicant_nbr}", page=page,)

            page.get_by_role("button", name="Save and continue").click()


        # PAGE-30 : HEAD OF FAMILY - CRIMINAL RECORD
        # -----------------------------------------------------------------------------
        # Don't go too quick
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(1500)

        # 1. Criminal Convictions ?
        page.locator(f"#hasBeenConvicted_radio-button-{applicant["CRIMINALITY"][applicant["APPLICANT_CRIMINALITY_CONVICTED"]]}").click(force=True)
        if(applicant["APPLICANT_CRIMINALITY_CONVICTED"]=="Yes"):
            # Add Conviction
            page.get_by_role("button", name="Add Convictions").click()
            # Add Conviction > Crime/Offense description ?
            page.get_by_role("textbox", name="Crime or offence Tell us").click()
            page.get_by_role("textbox", name="Crime or offence Tell us").fill(applicant["APPLICANT_CRIMINALITY_CONVICTED_OFFENCE"])
            # Add Conviction
            page.get_by_role("combobox", name="Country or territory undefined").click()
            page.get_by_role("combobox", name="Country or territory undefined").fill(applicant["APPLICANT_CRIMINALITY_CONVICTED_COUNTRY"])
            page.get_by_text(applicant["APPLICANT_CRIMINALITY_CONVICTED_COUNTRY"]).click()
            # Add Conviction
            page.get_by_role("textbox", name="Location").click()
            page.get_by_role("textbox", name="Location").fill(applicant["APPLICANT_CRIMINALITY_CONVICTED_LOCATION"])
            # Add Conviction > Date of Conviction
            page.get_by_label("Select year").select_option(str(applicant["APPLICANT_CRIMINALITY_CONVICTED_DATE"].year))
            page.get_by_label("Select month").select_option(str(applicant["APPLICANT_CRIMINALITY_CONVICTED_DATE"].month).zfill(2))
            page.get_by_label("Select day").select_option(str(applicant["APPLICANT_CRIMINALITY_CONVICTED_DATE"].day))
            # Add Conviction
            for item in applicant["APPLICANT_CRIMINALITY_CONVICTED_PENALTIES"]:
                page.get_by_role("combobox", name="Penalty for this crime").click()
                page.get_by_text(item).click()
                #page.locator("span").filter(has_text=item).first.click()
            if("Jail or prison sentence" in applicant["APPLICANT_CRIMINALITY_CONVICTED_PENALTIES"]):
                page.get_by_role("textbox", name="Length of jail or prison").click()
                page.get_by_role("textbox", name="Length of jail or prison").fill("2")
            if("Probation" in applicant["APPLICANT_CRIMINALITY_CONVICTED_PENALTIES"]):
                page.get_by_role("textbox", name="Length of probation Enter the").click()
                page.get_by_role("textbox", name="Length of probation Enter the").fill("4")
            if("Fine" in applicant["APPLICANT_CRIMINALITY_CONVICTED_PENALTIES"]):
                page.get_by_role("textbox", name="Fine amount Enter the total").click()
                page.get_by_role("textbox", name="Fine amount Enter the total").fill("500")
            if("Other penalty" in applicant["APPLICANT_CRIMINALITY_CONVICTED_PENALTIES"]):
                page.get_by_role("textbox", name="What penalty did you get?").click()
                page.get_by_role("textbox", name="What penalty did you get?").fill("i got a penalty of so and so")

            page.get_by_role("button", name="Save").click()


        # Don't go too quick
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(2000)

        # 2. Arrested ?
        page.locator(f"#hasBeenArrested_radio-button-{applicant["CRIMINALITY"][applicant["APPLICANT_CRIMINALITY_ARRESTED"]]}").click(force=True)
        if(applicant["APPLICANT_CRIMINALITY_ARRESTED"]=="Yes"):
            # POP-UP Add Arrest > 
            page.get_by_role("button", name="Add Arrests and detentions").click()
            # POP-UP Add Arrest > Reason for Arrest
            page.get_by_role("textbox", name="Reason for arrest or detention").click()
            page.get_by_role("textbox", name="Reason for arrest or detention").fill(applicant["APPLICANT_CRIMINALITY_ARRESTED_REASON"])
            # POP-UP Add Arrest > Country of Arrest
            page.get_by_role("combobox", name="Country or territory undefined").click()
            page.get_by_role("combobox", name="Country or territory undefined").fill(applicant["APPLICANT_CRIMINALITY_ARRESTED_COUNTRY"])
            page.get_by_text(applicant["APPLICANT_CRIMINALITY_ARRESTED_COUNTRY"], exact=True).click()
            # POP-UP Add Arrest > Location of Arrest
            page.get_by_role("textbox", name="Location").click()
            page.get_by_role("textbox", name="Location").fill(applicant["APPLICANT_CRIMINALITY_ARRESTED_LOCATION"])
            # POP-UP Add Arrest > Start Date of Arrest
            page.get_by_role("group", name="* Date detained  (required)").get_by_label("Select year").select_option(str(applicant["APPLICANT_CRIMINALITY_ARRESTED_START_DATE"].year))
            page.get_by_role("group", name="* Date detained  (required)").get_by_label("Select month").select_option(str(applicant["APPLICANT_CRIMINALITY_ARRESTED_START_DATE"].month).zfill(2))
            page.get_by_role("group", name="* Date detained  (required)").get_by_label("Select day").select_option(str(applicant["APPLICANT_CRIMINALITY_ARRESTED_START_DATE"].day))
            # POP-UP Add Arrest > End Date of Arrest
            page.get_by_role("group", name="* Date released  (required)").get_by_label("Select year").select_option(str(applicant["APPLICANT_CRIMINALITY_ARRESTED_END_DATE"].year))
            page.get_by_role("group", name="* Date released  (required)").get_by_label("Select month").select_option(str(applicant["APPLICANT_CRIMINALITY_ARRESTED_END_DATE"].month).zfill(2))
            page.get_by_role("group", name="* Date released  (required)").get_by_label("Select day").select_option(str(applicant["APPLICANT_CRIMINALITY_ARRESTED_END_DATE"].day))
            # POP-UP Add Arrest > Save & Close POP-UP !
            page.get_by_role("button", name="Save").click()


        # Don't go too quick
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(2000)

        # 3. Charged with a Crime ?
        page.locator(f"#hasBeenCharged_radio-button-{applicant["CRIMINALITY"][applicant["APPLICANT_CRIMINALITY_CHARGED"]]}").click(force=True)
        if(applicant["APPLICANT_CRIMINALITY_CHARGED"]=="Yes"):
            # POP-UP Add Arrest > 
            page.get_by_role("button", name="Add Charges").click()
            # POP-UP Add Arrest > Crime you were charged with ?
            page.get_by_role("textbox", name="Crime or offence Tell us").click()
            page.get_by_role("textbox", name="Crime or offence Tell us").fill(applicant["APPLICANT_CRIMINALITY_CHARGED_CRIME"])
            # POP-UP Add Arrest > Country where you were charged ?
            page.get_by_role("combobox", name="Country or territory undefined").click()
            page.get_by_role("combobox", name="Country or territory undefined").fill(applicant["APPLICANT_CRIMINALITY_CHARGED_COUNTRY"])
            page.get_by_text(applicant["APPLICANT_CRIMINALITY_CHARGED_COUNTRY"], exact=True).click()
            # POP-UP Add Arrest > Location you were charged ?
            page.get_by_role("textbox", name="Location").click()
            page.get_by_role("textbox", name="Location").fill(applicant["APPLICANT_CRIMINALITY_CHARGED_LOCATION"])
            # POP-UP Add Arrest > Date Crime Committed
            page.get_by_role("group", name="* Date crime committed  (").get_by_label("Select year").select_option(str(applicant["APPLICANT_CRIMINALITY_CHARGED_DATE_CRIME"].year))
            page.get_by_role("group", name="* Date crime committed  (").get_by_label("Select month").select_option(str(applicant["APPLICANT_CRIMINALITY_CHARGED_DATE_CRIME"].month).zfill(2))
            page.get_by_role("group", name="* Date crime committed  (").get_by_label("Select day").select_option(str(applicant["APPLICANT_CRIMINALITY_CHARGED_DATE_CRIME"].day))
            # POP-UP Add Arrest > Date Charged with the Crime
            page.get_by_role("group", name="* Date charged  (required)").get_by_label("Select year").select_option(str(applicant["APPLICANT_CRIMINALITY_CHARGED_DATE"].year))
            page.get_by_role("group", name="* Date charged  (required)").get_by_label("Select month").select_option(str(applicant["APPLICANT_CRIMINALITY_CHARGED_DATE"].month).zfill(2))
            page.get_by_role("group", name="* Date charged  (required)").get_by_label("Select day").select_option(str(applicant["APPLICANT_CRIMINALITY_CHARGED_DATE"].day))
            # POP-UP Add Arrest > Save & Close POP-UP !
            page.get_by_role("button", name="Save").click()


        # Don't go too quick
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(2000)

        # 4. Guilty/Committed a Crime ?
        page.locator(f"#hasCommittedCrime_radio-button-{applicant["CRIMINALITY"][applicant["APPLICANT_CRIMINALITY_CRIME"]]}").click(force=True)
        if(applicant["APPLICANT_CRIMINALITY_CRIME"]=="Yes"):
            # POP-UP Add Arrest > 
            page.get_by_role("button", name="Add Crimes committed").click()
            # POP-UP Add Arrest > Crime committed ?
            page.get_by_role("textbox", name="Crime or offence Tell us").click()
            page.get_by_role("textbox", name="Crime or offence Tell us").fill(applicant["APPLICANT_CRIMINALITY_CRIME_OFFENSE"])
            # POP-UP Add Arrest > Country Crime was committed
            page.get_by_role("combobox", name="Country or territory undefined").click()
            page.get_by_role("combobox", name="Country or territory undefined").fill(applicant["APPLICANT_CRIMINALITY_CRIME_COUNTRY"])
            page.get_by_text(applicant["APPLICANT_CRIMINALITY_CRIME_COUNTRY"], exact=True).click()
            # POP-UP Add Arrest > Location Crime was committed
            page.get_by_role("textbox", name="Location").click()
            page.get_by_role("textbox", name="Location").fill(applicant["APPLICANT_CRIMINALITY_CRIME_LOCATION"])
            # POP-UP Add Arrest > Year Crime was commited
            page.get_by_label("Select year").select_option(str(applicant["APPLICANT_CRIMINALITY_CRIME_DATE"].year))
            page.get_by_label("Select month").select_option(str(applicant["APPLICANT_CRIMINALITY_CRIME_DATE"].month).zfill(2))
            page.get_by_label("Select day").select_option(str(applicant["APPLICANT_CRIMINALITY_CRIME_DATE"].day))
            # POP-UP Add Arrest > Save & Close POP-UP !
            page.get_by_role("button", name="Save").click()

        step_logger( title=f"Page-30 : Criminal Record {applicant_nbr}", expect="Something", actual="This thing", image_path=f"30 Criminal Record {applicant_nbr}", page=page,)

        # Save and continue application
        page.get_by_role("button", name="Save and continue").click()


        # PAGE-31 : HEAD OF FAMILY - POLITICAL AFFILIATIONS
        # -----------------------------------------------------------------------------
        # Don't go too quick
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(1000)

        # 1 of 5 Member of a political organization ?
        page.locator(f"#isMember_radio-button-{applicant["POLITICAL_ORG"][applicant["APPLICANT_POLITICAL_ORG"]]}").click()
        if(applicant["APPLICANT_POLITICAL_ORG"]=="Yes"):
            # POP-UP Add Political Org > 
            page.get_by_role("button", name="Add Organizations supported").click()
            # POP-UP Add Political Org > Start Date
            page.get_by_role("group", name="* Date you became a member or").get_by_label("Select year").select_option("2025")
            page.get_by_role("group", name="* Date you became a member or").get_by_label("Select month").select_option("01")
            # POP-UP Add Political Org > End Date
            page.get_by_role("group", name="Date you stopped being a").get_by_label("Select year").select_option("2026")
            page.get_by_role("group", name="Date you stopped being a").get_by_label("Select month").select_option("01")
            # POP-UP Add Political Org > 
            page.get_by_role("textbox", name="Organization name").click()
            page.get_by_role("textbox", name="Organization name").fill("organization for the liberation of Luhansk & Donetsk Republics")
            # POP-UP Add Political Org > 
            page.get_by_role("textbox", name="Organization name").click()
            page.get_by_role("textbox", name="Organization name").fill("organization for the liberation of Luhansk Donetsk Republics")
            # POP-UP Add Political Org > 
            page.get_by_role("textbox", name="Type of organization Include").click()
            page.get_by_role("textbox", name="Type of organization Include").fill("org objective and mission is for peace in da world")
            # POP-UP Add Political Org > 
            page.get_by_role("textbox", name="Your activities Include").click()
            page.get_by_role("textbox", name="Your activities Include").fill("head of executive and financial support for freedo")
            # POP-UP Add Political Org > 
            page.get_by_role("textbox", name="City or town").click()
            page.get_by_role("textbox", name="City or town").fill("kiev's neighborhoods and whatnot")
            # POP-UP Add Political Org > 
            page.get_by_role("combobox", name="Country or territory undefined").click()
            page.get_by_role("combobox", name="Country or territory undefined").fill("ukraine")
            page.get_by_text("Ukraine").click()
            # POP-UP Add Political Org > Save & Close POP-UP !
            page.get_by_role("button", name="Save").click()

        # Don't go too quick
        #page.wait_for_load_state("networkidle")
        #page.wait_for_timeout(1000)

        # 2 of 5 Supported political organization ?
        page.locator(f"#hasSupportedOrganizations_radio-button-{applicant["ARMED_STRUGGLE_ORG"][applicant["APPLICANT_ARMED_STRUGGLE_ORG"]]}").click()
        if(applicant["APPLICANT_ARMED_STRUGGLE_ORG"]=="Yes"):
            # POP-UP Add Armed Struggle Org > 
            page.get_by_role("button", name="Add Organizations that use or").click()
            # POP-UP Add Armed Struggle Org > 
            page.get_by_role("group", name="* Date you became a member or").get_by_label("Select year").select_option("2025")
            page.get_by_role("group", name="* Date you became a member or").get_by_label("Select month").select_option("01")
            # POP-UP Add Armed Struggle Org > 
            page.get_by_role("group", name="Date you stopped being a").get_by_label("Select year").select_option("2025")
            page.get_by_role("group", name="Date you stopped being a").get_by_label("Select month").select_option("03")
            # POP-UP Add Armed Struggle Org > 
            page.get_by_role("textbox", name="Organization name").click()
            page.get_by_role("textbox", name="Organization name").fill("my political org name")
            # POP-UP Add Armed Struggle Org > 
            page.get_by_role("textbox", name="Type of organization Include").click()
            page.get_by_role("textbox", name="Type of organization Include").fill("my type of org")
            # POP-UP Add Armed Struggle Org > 
            page.get_by_role("textbox", name="Your activities Include").click()
            page.get_by_role("textbox", name="Your activities Include").fill("my activities")
            # POP-UP Add Armed Struggle Org > 
            page.get_by_role("textbox", name="City or town").click()
            page.get_by_role("textbox", name="City or town").fill("my city or town")
            # POP-UP Add Armed Struggle Org > 
            page.get_by_role("combobox", name="Country or territory undefined").click()
            page.get_by_role("combobox", name="Country or territory undefined").fill("Ukraine")
            page.get_by_text("Ukraine").click()
            # POP-UP Add Armed Struggle Org > 
            page.get_by_role("button", name="Save").click()

        # 3 of 5 Criminal Organization ?
        page.locator(f"#organizationCriminal_radio-button-{applicant["CRIMINAL_ORG"][applicant["APPLICANT_CRIMINAL_ORG"]]}").click()
        if(applicant["APPLICANT_CRIMINAL_ORG"]=="Yes"):
            # POP-UP Add Criminal Organization >
            page.get_by_role("button", name="Add Organizations engaged in").click()
            # POP-UP Add Criminal Organization >
            page.get_by_role("group", name="* Date you became a member  (").get_by_label("Select year").select_option("2025")
            page.get_by_role("group", name="* Date you became a member  (").get_by_label("Select month").select_option("01")
            # POP-UP Add Criminal Organization >
            page.get_by_role("group", name="Date you stopped being a").get_by_label("Select year").select_option("2026")
            page.get_by_role("group", name="Date you stopped being a").get_by_label("Select month").select_option("01")
            # POP-UP Add Criminal Organization >
            page.get_by_role("textbox", name="Organization name").click()
            page.get_by_role("textbox", name="Organization name").fill("organizationz namez")
            # POP-UP Add Criminal Organization >
            page.get_by_role("textbox", name="Type of organization Include").click()
            page.get_by_role("textbox", name="Type of organization Include").fill("type of organizationz")
            # POP-UP Add Criminal Organization >
            page.get_by_role("textbox", name="Your activities Include").click()
            page.get_by_role("textbox", name="Your activities Include").fill("my activities at organizationz")
            # POP-UP Add Criminal Organization >
            page.get_by_role("textbox", name="City or town").click()
            page.get_by_role("textbox", name="City or town").fill("my city or my townz")
            # POP-UP Add Criminal Organization >
            page.get_by_role("combobox", name="Country or territory undefined").click()
            page.get_by_role("combobox", name="Country or territory undefined").fill("Ukraine")
            page.get_by_text("Ukraine").click()
            # POP-UP Add Criminal Organization >
            page.get_by_role("button", name="Save").click()
        
        # 4 of 5 ill Treastment ?
        page.locator(f"#illTreatment_radio-button-{applicant["ILL_TREATMENT"][applicant["APPLICANT_ILL_TREATMENT"]]}").click()
        if(applicant["APPLICANT_ILL_TREATMENT"]=="Yes"):
            # POP-UP Add witness to ill treatment > 
            page.get_by_role("button", name="Add Incidents of ill").click()
            # POP-UP Add witness to ill treatment > 
            page.get_by_role("group", name="* Date incident began  (").get_by_label("Select year").select_option("2025")
            page.get_by_role("group", name="* Date incident began  (").get_by_label("Select month").select_option("01")
            # POP-UP Add witness to ill treatment > 
            page.get_by_role("group", name="* Date incident ended  (").get_by_label("Select year").select_option("2026")
            page.get_by_role("group", name="* Date incident ended  (").get_by_label("Select month").select_option("01")
            # POP-UP Add witness to ill treatment > 
            page.get_by_role("textbox", name="Branch, unit of service, or").click()
            page.get_by_role("textbox", name="Branch, unit of service, or").fill("my branch, unit of service or perpetrator")
            # POP-UP Add witness to ill treatment > 
            page.get_by_role("textbox", name="City or town").click()
            page.get_by_role("textbox", name="City or town").fill("my city or town name is sri jayawardenepura kotte and reykjavik")
            # POP-UP Add witness to ill treatment > 
            page.get_by_role("combobox", name="Country or territory undefined").click()
            page.get_by_role("combobox", name="Country or territory undefined").fill("Ukraine")
            page.get_by_text("Ukraine").click()
            # POP-UP Add witness to ill treatment > 
            page.get_by_role("textbox", name="Details Include information").click()
            page.get_by_role("textbox", name="Details Include information").fill("details about the incident, what happened, what i witnessed and if i participated, whatever happened, not my fault man")
            # POP-UP Add witness to ill treatment > 
            page.get_by_role("textbox", name="Your rank (if applicable) (").click()
            page.get_by_role("textbox", name="Your rank (if applicable) (").fill("my rank is supreme leader of the galaxy")
            # POP-UP Add witness to ill treatment > 
            page.get_by_role("textbox", name="Your commanding officer (if").click()
            page.get_by_role("textbox", name="Your commanding officer (if").fill("my commanding officer is Darth Vader")
            # POP-UP Add witness to ill treatment > 
            page.get_by_role("button", name="Save").click()

        # 5 of 5 Advocated Armed Struggle ?
        page.locator(f"#advocatedArmedStruggle_radio-button-{applicant["ARMED_STRUGGLE"][applicant["APPLICANT_ARMED_STRUGGLE"]]}").click()
        if(applicant["APPLICANT_ARMED_STRUGGLE"]=="Yes"):
            page.get_by_role("textbox", name="Times you have used, planned").click()
            page.get_by_role("textbox", name="Times you have used, planned").fill("one time dis guy insulted me, so i gave long speech to entire audience " \
            "to start armed struggle and violence to reach political social and religious objective to kick him out. i regret notin man")

        step_logger( title=f"Page-31 : Political Affiliations {applicant_nbr}", expect="Something", actual="This thing", image_path=f"31 Political Affiliations {applicant_nbr}", page=page,)

        # Save and continue application
        page.get_by_role("button", name="Save and continue").click()



        # PAGE-32 : HEAD OF FAMILY - REFUSALS (GREEN CARD, VISA, US VISA)
        # -----------------------------------------------------------------------------
        # Don't go too quick
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(1000)
        
        # 1. Has US Green Card ?
        page.locator(f"#hasGreenCard_radio-button-{applicant["GREEN_CARD"][applicant["APPLICANT_GREEN_CARD"]]}").click()
        if(applicant["APPLICANT_GREEN_CARD"]=="Yes"):
            # POP-UP Add US Green Card details > Permanent Resident of the US ? Green Card Number ?
            page.get_by_role("textbox", name="What is the United States").click()
            page.get_by_role("textbox", name="What is the United States").fill(applicant["APPLICANT_GREEN_CARD_NUMBER"])
            # POP-UP Add US Green Card details > Green Card Expiry ?
            page.get_by_label("Select year").select_option(str(applicant["APPLICANT_GREEN_CARD_EXPIRY"].year))
            page.get_by_label("Select month").select_option(str(applicant["APPLICANT_GREEN_CARD_EXPIRY"].month).zfill(2))
            page.get_by_label("Select day").select_option(str(applicant["APPLICANT_GREEN_CARD_EXPIRY"].day))

        # 2. Current Status in Canada ?
        page.get_by_label("What is your current status").select_option(applicant["CANADIAN_STATUS"][applicant["APPLICANT_CANADIAN_STATUS"]])
        if(applicant["APPLICANT_CANADIAN_STATUS"] in ["Permanent Resident", "Visitor - With a visa", "Student", "Worker", "Temporary Resident Permit Holder", "Protected person"]):
            # Immigration Status Document's Number ? [ letter U followed by 9 digits ]
            # Study Permit (IMM 1442) ; Work Permit (IMM 1442) ; Visitor Record (IMM 1442) ; Temporary Resident Permit (TRP)
            page.get_by_role("textbox", name="What is the number on your").click()
            page.get_by_role("textbox", name="What is the number on your").fill("U123456789")

        # Have Applied for a TRV ? Temporary Resident Visa in Canada ?
        page.locator(f"#haveAppliedVisa_radio-button-{applicant["TRV_APPLIED"][applicant["APPLICANT_TRV_APPLIED"]]}").click(force=True)
        if(applicant["APPLICANT_TRV_APPLIED"]=="Yes"):
            # POP-UP Add TRV Application > 
            page.get_by_role("button", name="Add Canadian visa applications").click()
            # POP-UP Add TRV Application > Date of TRV Application ?
            page.locator("#dateVisaAppliedYear_sltDateYear").select_option(str(applicant["APPLICANT_TRV_DATE"].year))
            page.locator("#dateVisaAppliedMonth_sltDateMonth").select_option(str(applicant["APPLICANT_TRV_DATE"].month).zfill(2))
            page.locator("#dateVisaAppliedDay_sltDateDay").select_option(str(applicant["APPLICANT_TRV_DATE"].day))
            # POP-UP Add TRV Application > Canadian office you applied to ?
            page.get_by_role("textbox", name="Which Canadian office did you").click()
            page.get_by_role("textbox", name="Which Canadian office did you").fill(applicant["APPLICANT_TRV_OFFICE_APPLIED"])
            # POP-UP Add TRV Application > Type of Visa applied for ?
            page.get_by_label("Type of Canadian visa applied").select_option(applicant["TRV_TYPE"][applicant["APPLICANT_TRV_TYPE"]])
            # POP-UP Add TRV Application > Was the TRV Application Accepted ?
            page.locator(f"#hasVisaAccepted_radio-button-{applicant["TRV_ACCEPTED"][applicant["APPLICANT_TRV_ACCEPTED"]]}").click()
            # POP-UP Add TRV Application > 
            if(applicant["APPLICANT_TRV_ACCEPTED"]=="Yes"):
                # TRV ISSUE DATE :
                page.get_by_role("group", name="* Date your visa was issued").get_by_label("Select year").select_option(str(applicant["APPLICANT_TRV_DATE_ISSUE"].year))
                page.get_by_role("group", name="* Date your visa was issued").get_by_label("Select month").select_option(str(applicant["APPLICANT_TRV_DATE_ISSUE"].month).zfill(2))
                page.get_by_role("group", name="* Date your visa was issued").get_by_label("Select day").select_option(str(applicant["APPLICANT_TRV_DATE_ISSUE"].day))
                # TRV EXPIRY DATE :
                page.get_by_role("group", name="* Expiry date of visa  (").locator("#dateVisaExpiryYear_sltDateYear").select_option(str(applicant["APPLICANT_TRV_DATE_EXPIRY"].year))
                page.get_by_role("group", name="* Expiry date of visa  (").locator("#dateVisaExpiryMonth_sltDateMonth").select_option(str(applicant["APPLICANT_TRV_DATE_EXPIRY"].month).zfill(2))
                page.get_by_role("group", name="* Expiry date of visa  (").locator("#dateVisaExpiryDay_sltDateDay").select_option(str(applicant["APPLICANT_TRV_DATE_EXPIRY"].day))
            if(applicant["APPLICANT_TRV_ACCEPTED"]=="No"):
                # TRV REFUSAL DATE : 
                page.get_by_role("group", name="* Date visa application was").get_by_label("Select year").select_option(str(applicant["APPLICANT_TRV_DATE_REFUSAL"].year))
                page.get_by_role("group", name="* Date visa application was").get_by_label("Select month").select_option(str(applicant["APPLICANT_TRV_DATE_REFUSAL"].month).zfill(2))
                page.get_by_role("group", name="* Date visa application was").get_by_label("Select day").select_option(str(applicant["APPLICANT_TRV_DATE_REFUSAL"].day))
                # TRV REFUSAL REASON :
                page.get_by_role("textbox", name="Reason for visa refusal").fill(applicant["APPLICANT_TRV_REFUSAL_REASON"])
            # POP-UP Add TRV Application > Consent info provided on TRV app complete, true, and correct ? 
            page.locator(f"#confirmConsent_radio-button-{applicant["TRV_CONSENT"][applicant["APPLICANT_TRV_CONSENT"]]}").click(force=True)
            # POP-UP Add TRV Application > Save & Close POP-UP !
            page.get_by_role("button", name="Save").click()

        # Don't go too quick
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(1000)

        # 3. Holds US non-immigrant Visa ?
        page.locator(f"#holdUSVisa_radio-button-{applicant["US_VISA"][applicant["APPLICANT_US_VISA"]]}").click(force=True)
        if(applicant["APPLICANT_US_VISA"]=="Yes"):
            # US Non-Immigrant Visa number ?
            page.get_by_role("textbox", name="Non-immigrant visa number").click()
            page.get_by_role("textbox", name="Non-immigrant visa number").fill(applicant["APPLICANT_US_VISA_NUMBER"])
            # US Non-Immigrant Visa Expiry Date ? 
            page.get_by_role("group", name="* Non-immigrant visa expiry").get_by_label("Select year").select_option(str(applicant["APPLICANT_US_VISA_EXPIRY"].year))
            page.get_by_role("group", name="* Non-immigrant visa expiry").get_by_label("Select month").select_option(str(applicant["APPLICANT_US_VISA_EXPIRY"].month).zfill(2))
            page.get_by_role("group", name="* Non-immigrant visa expiry").get_by_label("Select day").select_option(str(applicant["APPLICANT_US_VISA_EXPIRY"].day))

        step_logger( title=f"Page-32 : Refusals {applicant_nbr}", expect="Something", actual="This thing", image_path=f"32 Refusals {applicant_nbr}", page=page,)

        # Save and continue application
        page.get_by_role("button", name="Save and continue").click()


        # PAGE-32A : HEAD OF FAMILY - REFUSALS | Canadian Visa Assistance | DID SOMEONE HELP YOU GET THIS TRV ?
        # -----------------------------------------------------------------------------
        if(applicant["APPLICANT_TRV_APPLIED"]=="Yes"):
            # Don't go too quick
            page.wait_for_load_state("networkidle")
            page.wait_for_timeout(1000)
            
            page.locator(f"#someoneAssistYou_radio-button-{applicant["TRV_ACCEPTED_HELP"][applicant["APPLICANT_TRV_ACCEPTED_HELP"]]}").click(force=True)
            if(applicant["APPLICANT_TRV_ACCEPTED_HELP"]=="Yes"):
                # POP-UP Add person helped you get TRV > 
                page.get_by_role("button", name="Add Canadian visa assistance").click()
                # POP-UP Add person helped you get TRV > Last Name ?
                page.get_by_role("textbox", name="Surname or last name").click()
                page.get_by_role("textbox", name="Surname or last name").fill(applicant["APPLICANT_TRV_ACCEPTED_HELP_LAST_NAME"])
                # POP-UP Add person helped you get TRV > First Name ?
                page.get_by_role("textbox", name="Given name or first name").click()
                page.get_by_role("textbox", name="Given name or first name").fill(applicant["APPLICANT_TRV_ACCEPTED_HELP_FIRST_NAME"])
                # POP-UP Add person helped you get TRV > Email ?
                page.get_by_role("textbox", name="Email address").click()
                page.get_by_role("textbox", name="Email address").fill(applicant["APPLICANT_TRV_ACCEPTED_HELP_EMAIL"])
                # POP-UP Add person helped you get TRV > Phone ?
                page.get_by_role("textbox", name="Telephone numbers").click()
                page.get_by_role("textbox", name="Telephone numbers").fill(applicant["APPLICANT_TRV_ACCEPTED_HELP_PHONE"])
                # POP-UP Add person helped you get TRV > Relationship ?
                page.get_by_role("textbox", name="Your relationship to this").click()
                page.get_by_role("textbox", name="Your relationship to this").fill(applicant["APPLICANT_TRV_ACCEPTED_HELP_RELATIONSHIP"])
                # POP-UP Add person helped you get TRV > 
                page.get_by_label("Type of help").select_option(applicant["TRV_ACCEPTED_HELP_TYPE"][applicant["APPLICANT_TRV_ACCEPTED_HELP_TYPE"]])
                if(applicant["APPLICANT_TRV_ACCEPTED_HELP_TYPE"]=="Other"):
                    page.get_by_role("textbox", name="Other Type of help").click()
                    page.get_by_role("textbox", name="Other Type of help").fill(applicant["APPLICANT_TRV_ACCEPTED_HELP_TYPE_OTHER"])
                # POP-UP Add person helped you get TRV > 
                page.get_by_role("combobox", name="Select all the visas that").click()
                page.locator(".dropdown-option").filter(has_text=applicant["APPLICANT_TRV_OFFICE_APPLIED"]).click(force=True)
                # POP-UP Add person helped you get TRV > Paid the person that helped you ?
                page.locator(f"#paidForAssistance_radio-button-{applicant["TRV_ACCEPTED_HELP_PAID"][applicant["APPLICANT_TRV_ACCEPTED_HELP_PAID"]]}").click(force=True)
                # POP-UP Add person helped you get TRV > Save & Close POP-UP !
                page.get_by_role("button", name="Save").click()

            step_logger( title=f"Page-32A : TRV Assistance {applicant_nbr}", expect="Something", actual="This thing", image_path=f"32A TRV Assistance {applicant_nbr}", page=page,)

            # Save and continue application
            page.get_by_role("button", name="Save and continue").click()


        # PAGE-33 : HEAD OF FAMILY - ACCOMODATION(S)
        # -----------------------------------------------------------------------------
        # Don't go too quick
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(1000)

        for item in applicant["APPLICANT_ACCOMODATIONS"]:
            page.get_by_role("combobox", name="Do you need accommodation for").click()
            page.get_by_text(item).click()

        if(applicant["APPLICANT_ACCOMODATIONS_OTHER"]):
            page.get_by_role("textbox", name="Do you need any other").click()
            page.get_by_role("textbox", name="Do you need any other").fill(applicant["APPLICANT_ACCOMODATIONS_OTHER"])

        step_logger( title=f"Page-33 : Accomodations {applicant_nbr}", expect="Something", actual="This thing", image_path=f"33 Accomodations {applicant_nbr}", page=page,)

        # Save and continue application
        page.get_by_role("button", name="Save and continue").click()


        # PAGE-34 : HEAD OF FAMILY - SUMMARY | !!!!!!!!!!!!!!! TO FINISH ? TODO ? !!!!!!!!!!!!!!!
        # -----------------------------------------------------------------------------
        # Don't go too quick
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(1000)

        # TODO ? Review all Summary items match inputs ????

        step_logger( title=f"Page-34 : Summary {applicant_nbr}", expect="Something", actual="This thing", image_path=f"34 Summary {applicant_nbr}", page=page,)

        # Save and continue application
        page.get_by_role("button", name="Save and continue").click()


        # PAGE-35 : HEAD OF FAMILY - UPLOAD DOCUMENTS : TRAVEL DOCS & OPTIONALS
        # -----------------------------------------------------------------------------
        # Don't go too quick
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(2000)

        # 1. Count number of files to upload <input type=file> in the Optional Documents Table
        total_Required_dummy_PDFs = page.locator("table#tblSupportingDocs").locator('input[type="file"]').count()
        total_Optional_dummy_PDFs = page.locator("table#tblOptDocs").locator('input[type="file"]').count()

        total_dummy_PDFs = total_Required_dummy_PDFs + total_Optional_dummy_PDFs

        # 2. Use 'tempfile' temporary directory context manager
        with tempfile.TemporaryDirectory() as tmpdir:
            file_paths = []
            
            # 3. Create the dummy PDFs inside the temp folder
            for i in range(total_dummy_PDFs):
                file_path = os.path.join(tmpdir, f"dummy{i+1}.pdf")
                with open(file_path, "wb") as f:
                    f.write(b"%PDF-1.4\n%EOF")
                file_paths.append(file_path)

            # 4. Upload Required PDF files
            for item in range(total_Required_dummy_PDFs):
                # don't go too fast
                page.wait_for_load_state("networkidle")
                page.wait_for_timeout(1500)

                # upload the PDF document
                page.locator("table#tblSupportingDocs").locator('input[type="file"]').nth(item).set_input_files(file_paths[item])

                # don't go too fast
                page.wait_for_load_state("networkidle")
                page.wait_for_timeout(1500)

            # 4. Upload Optional PDF files
            for item in range(total_Optional_dummy_PDFs):
                # don't go too fast
                page.wait_for_load_state("networkidle")
                page.wait_for_timeout(1500)

                # upload the PDF document
                page.locator("table#tblOptDocs").locator('input[type="file"]').nth(item).set_input_files(file_paths[item])

                # don't go too fast
                page.wait_for_load_state("networkidle")
                page.wait_for_timeout(1500)

        step_logger( title=f"Page-35 : Upload Documents {applicant_nbr}", expect="Something", actual="This thing", image_path=f"35 Upload Documents {applicant_nbr}", page=page,)

        # Save and continue application
        page.get_by_role("button", name="Save and continue").click()


    # PAGE-9B : MANAGE GROUP - ALL GROUP MEMBERS SUBMITTED
    # -----------------------------------------------------------------------------
    # only if its a group application, confirm that all members have submitted their applications, otherwise
    # for single applicants, skip this page and continue to the next page
    if(applicant["APPLICANT_GROUP_APPLICATION"]=="Yes"):    
        # Expect status of all (ex.: 4) members to be 'COMPLETE'
        complete_icons = page.locator("p.status-icon.complete")
        complete_texts = page.locator("span.status-text", has_text="Complete")
        expect(complete_icons).to_have_count(len(applicants_group))
        expect(complete_texts).to_have_count(len(applicants_group))

        step_logger( title=f"Page-9B : All Group Submitted {applicant_nbr}", expect="Something", actual="This thing", image_path=f"9B All Group Submitted {applicant_nbr}", page=page,)

        # Submit the Applications to IRCC
        page.get_by_role("button", name="Save and continue").click()


    # PAGE-36A : CLIENT ATTESTATION : CLIENTS APPROVE REPRESENTATIVE'S APPLICATION
    # -----------------------------------------------------------------------------
    # Don't go too quick
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(5000)

    # if the applicant is the Representative, each client (single or group application) will sign the 'Client Attestation' page 
    # for accuracy of the information provided by their representative in the application

    # if the main applicant is a Representative, then they will sign on behalf of the Head of Family and/or Group Members
    if(applicants_group[0]["APPLICANT_LOGIN_AS"]=="Representative"):
        
        # 1. The number of files to upload are 1 'Client Attestation' for each client
        #total_PDFs = page.locator("table#tblAttestationDocs").locator('input[type="file"]')
        #total_PDFs.wait_for(state="attached")
        #total_attestation_PDFs = total_PDFs.count()

        #total_attestation = page.locator("table#tblAttestationDocs button[id^='attest_upload']")
        #total_attestation.wait_for(state="attached")
        #total_attestation_buttons = total_attestation.count()

        total_dummy_PDFs = len(applicants_group)

        # 2. Use 'tempfile' temporary directory context manager
        with tempfile.TemporaryDirectory() as tmpdir:
            file_paths = []
            
            # 3. Create the dummy PDFs inside the temp folder
            for n in range(total_dummy_PDFs):
                file_path = os.path.join(tmpdir, f"attestation{n+1}.pdf")
                with open(file_path, "wb") as f:
                    f.write(b"%PDF-1.4\n%EOF")
                file_paths.append(file_path)

            nbr = 0

            # 4. Upload Required PDF files
            for pdf in range(total_dummy_PDFs):
                # don't go too fast
                page.wait_for_load_state("networkidle")
                page.wait_for_timeout(5000)

                # Download the 'Attestation document'
                page.locator(f"#name_{nbr}").click(force=True)
                nbr = nbr + 1 

                page.wait_for_load_state("networkidle")
                page.wait_for_timeout(2000)

                # upload the PDF document
                file_input = page.locator("table#tblAttestationDocs").locator('input[type="file"]').nth(pdf)
                file_input.wait_for(state="attached")
                #button_status = page.locator("table#tblAttestationDocs button[id^='attest_upload']").nth(pdf)
                
                file_input.set_input_files(file_paths[pdf])
                #button_status.set_input_files(file_paths[pdf])

                #expect(button_status).to_have_text("Change file") 

                # Dispatch the change event to wake up Angular's form validation
                file_input.evaluate("el => el.dispatchEvent(new Event('change', { bubbles: true }))")
                file_input.evaluate("el => el.dispatchEvent(new Event('input', { bubbles: true }))")


                # don't go too fast
                page.wait_for_load_state("networkidle")
                page.wait_for_timeout(5000)

            # don't go too fast
            page.wait_for_load_state("networkidle")
            page.wait_for_timeout(5000)
            
            # Submit Attestations - Keep inside 'with' otherwise temp. PDFs get deleted too early
            page.get_by_role("button", name="Save and continue").click(force=True)


    # PAGE-36B : CONSENT AND DECLARATION
    # -----------------------------------------------------------------------------
    # Sign consent and Declaration using the name of the applicant : Head of Family or Representative
    expect(page.locator("h1")).to_contain_text("Consent and declaration")

    if(applicants_group[0]["APPLICANT_LOGIN_AS"] == "Client"):
        # Sign The Application With Head of Family's Name :
        page.get_by_role("textbox", name="Full Name To electronically").click()
        page.get_by_role("textbox", name="Full Name To electronically").fill(applicants_group[0]["APPLICANT_FIRST_NAME"] + " " + applicants_group[0]["APPLICANT_LAST_NAME"])   #Sign as ex.:  "HeadOfFamily-John Carlson"

    if(applicants_group[0]["APPLICANT_LOGIN_AS"] == "Representative"):
        # Sign The Application with Representative's Name :
        #email = applicants_group[0]["CLOUD_PORTAL_REPRESENTATIVE_USERNAME"]
        #name_part = email.split('@')[0]
        #first_name, last_name = name_part.split('.')
        
        # Sign The Application With Representative's Name :
        page.get_by_role("textbox", name="Full Name To electronically").click()
        page.get_by_role("textbox", name="Full Name To electronically").fill("Representative-" + applicants_group[0]["APPLICANT_FIRST_NAME"] + " " + applicants_group[0]["APPLICANT_LAST_NAME"])   #Sign as ex.:  "Representative-John Carlson"

    step_logger( title=f"Page-36 : Consent and Declaration {applicant_nbr}", expect="Something", actual="This thing", image_path=f"36 Consent and Declaration {applicant_nbr}", page=page,)

    page.get_by_role("button", name="Submit application").click()


    # PAGE-37 : CONFIRM SUBMISSION
    # -----------------------------------------------------------------------------
    expect(page.locator("h1")).to_contain_text("Confirm submission of application(s)")

    step_logger( title=f"Page-37 : Confirm Submission {applicant_nbr}", expect="Something", actual="This thing", image_path=f"37 Confirm Submission {applicant_nbr}", page=page,)

    page.get_by_role("button", name="Submit application").click(force=True)


    # PAGE-38 : CONFIRMATION PART-1 REF-CLM APPLICATION IS COMPLETE
    # -----------------------------------------------------------------------------
    # This is a Bug, they have different messages depending on type of login and if its group or not. 
    # Should be same message for all cases
    """
    if(applicants_group[0]["APPLICANT_LOGIN_AS"] == "Representative"):
        # for Single Applicants:
        expect(page.locator("h1")).to_contain_text("Part 1 of your Refugee Claim Application has been successfully submitted.")

    if(applicants_group[0]["APPLICANT_LOGIN_AS"] == "Client"):
        # for Group Applicants:
        expect(page.locator("h1")).to_contain_text("Your applications have been submitted.")
    """

    step_logger( title=f"Page-38 : REF-CLM Part-1 Completed {applicant_nbr}", expect="Something", actual="This thing", image_path=f"38 REF-CLM Part-1 Completed {applicant_nbr}", page=page,)

    # Exit REF-CLM Application
    page.get_by_role("button", name="Exit transaction").click()
    page.get_by_role("button", name="Exit").click()


    # PAGE-3B : HOMEPAGE - GET APPLICATIONS NUMBERS
    # -----------------------------------------------------------------------------

    # 1. If logged as a Client
    # -----------------------------------------------------------------------------
    if(applicants_group[0]["APPLICANT_LOGIN_AS"] == "Client"):

        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(2000)

        max_wait_seconds = 300
        retry_interval = 10
        deadline = time.time() + max_wait_seconds

        while True:
            all_found = True

            for person in applicants_group:
                # Skip if we already found this person's application number in a previous loop
                if person["APPLICANT_APPLICATION_NUMBER"] is not None:
                    continue

                # Construct the exact string shown in the 'Applicant name' column
                # e.g., "Allison HeadOfFamily-Andrew" (or Last + First depending on table order)
                full_name = f"{person['APPLICANT_FIRST_NAME']} {person['APPLICANT_LAST_NAME']}"

                print(full_name)

                # Find the row containing this applicant's name
                row = page.locator("#divApplicationSubmitted table tbody tr", has_text=full_name)

                print(row)

                if row.count() > 0:
                    # Application number is in the 2nd column (index 1)
                    # Note: Use .inner_text() and strip out any hidden mobile screen-reader labels if present
                    raw_text = row.locator("td").nth(1).inner_text()
                    print("raw_text: ", raw_text)

                    app_number = raw_text.replace("Application number", "").strip()
                    print("app_number: ", app_number)
                    
                    person["APPLICANT_APPLICATION_NUMBER"] = app_number
                else:
                    person["APPLICANT_APPLICATION_NUMBER"] = None
                    all_found = False

            # Exit loop early if every applicant has been found, or if 1 minute has passed
            if all_found or time.time() >= deadline:
                break

            print(
                "Some applicants not found yet. Waiting 10s and refreshing..."
                f" ({int(deadline - time.time())}s left)"
            )
            page.wait_for_timeout(retry_interval * 1000)
            page.reload(wait_until="networkidle")


    # 2. If logged as a Representative :
    # -----------------------------------------------------------------------------
    # If this is a Representative Cloud Portal Account, use the search tool to find each applicant's App#
    if(applicants_group[0]["APPLICANT_LOGIN_AS"] == "Representative"):
        
        max_wait_seconds = 300
        retry_interval = 10
        deadline = time.time() + max_wait_seconds

        while True:
            all_found = True

            #first = {"APPLICANT_FIRST_NAME": "HeadOfFamily-Richard", "APPLICANT_LAST_NAME": "Farrell", "APPLICANT_APPLICATION_NUMBER": None}
            #second = {"APPLICANT_FIRST_NAME": "HeadOfFamily-Johnny", "APPLICANT_LAST_NAME": "Chan", "APPLICANT_APPLICATION_NUMBER": None}
            #third = {"APPLICANT_FIRST_NAME": "HeadOfFamily-Andrew", "APPLICANT_LAST_NAME": "Hanson", "APPLICANT_APPLICATION_NUMBER": None}
            #applicants_group = [first, second, third]
            
            for person in applicants_group:

                # Skip if we already found this person's application number in a previous loop
                if person["APPLICANT_APPLICATION_NUMBER"] is not None:
                    continue

                # Construct the exact string shown in the 'Applicant name' column
                # e.g., "Allison HeadOfFamily-Andrew" (or Last + First depending on table order)
                full_name = f"{person['APPLICANT_FIRST_NAME']} {person['APPLICANT_LAST_NAME']}"

                print(full_name)

                # 1. Search for Person
                applicant_field = page.get_by_role("textbox", name="Applicant name: (optional)")
                if not applicant_field.is_visible():
                    page.get_by_role("button", name="Search all my clients").click()
                applicant_field.click()
                applicant_field.fill(person["APPLICANT_LAST_NAME"])        # HeadOfFamily-Richard Farrell

                #page.get_by_role("button", name="Search all my clients").click()
                #page.get_by_role("textbox", name="Applicant name: (optional)").click()
                #page.get_by_role("textbox", name="Applicant name: (optional)").fill(person["APPLICANT_LAST_NAME"])        # HeadOfFamily-Richard Farrell
                
                page.get_by_label("Application type:").select_option("22285")                         # Type of Application = Refugee Claim
                page.get_by_label("Application status:").select_option("ApplicationStatus.EligibilityCheckInProgress")  # ApplicationStatus.InProgress  ;   ApplicationStatus.Submitted     ;      ApplicationStatus.EligibilityCheckInProgress
                page.get_by_role("button", name="Search", exact=True).click()

                page.wait_for_load_state("networkidle")
                page.wait_for_timeout(3000)
                
                # 2. Find 
                row = page.locator(".divTableContent table tbody tr", has_text=full_name)
                # Find the row containing this applicant's name
                #row = page.locator("#divApplicationSubmitted table tbody tr", has_text=full_name)

                #print(row.inner_text())

                if row.count() > 0:
                    # Application number is in the 2nd column (index 1)
                    # Note: Use .inner_text() and strip out any hidden mobile screen-reader labels if present
                    raw_text = row.locator("td").nth(3).inner_text()
                    print("raw_text: ", raw_text)

                    app_number = raw_text.replace("Application number", "").strip()
                    print("app_number: ", app_number)
                    
                    person["APPLICANT_APPLICATION_NUMBER"] = app_number

                    if(app_number == "Not available"):
                        person["APPLICANT_APPLICATION_NUMBER"] = None
                        all_found = False
                else:
                    person["APPLICANT_APPLICATION_NUMBER"] = None
                    all_found = False

            # Exit loop early if every applicant has been found, or if 1 minute has passed
            if all_found or time.time() >= deadline:
                break

            print(
                "Some applicants not found yet. Waiting 10s and refreshing..."
                f" ({int(deadline - time.time())}s left)"
            )
            page.wait_for_timeout(retry_interval * 1000)
            page.reload(wait_until="networkidle")

    




    # PAGE-39 : GCMS LOGIN - CBSA MTL AIRPORT ??   <---- to review !!!
    # -----------------------------------------------------------------------------
    page.goto(env.get("GCMS_URL_ENG"))
    page.get_by_role("textbox", name="User ID").click()
    page.get_by_role("textbox", name="User ID").fill(env.get("GCMS-USER_CBSA_MTL-Airport"))
    page.get_by_role("textbox", name="Password").click()
    page.get_by_role("textbox", name="Password").fill(env.get("GCMS_PASSWORD"))

    step_logger( title="Page-39 : GCMS LOGIN AS GATINEAU PASSPORT USER ROLE", expect="Something", actual="This thing", image_path="39 GCMS Login", page=page,)

    page.get_by_role("link", name="Login", exact=True).click()


    # PAGE-40 : GCMS TERMS & CONDITIONS
    # -----------------------------------------------------------------------------
    expect(page.get_by_role("heading")).to_contain_text("Term and Conditions")

    step_logger( title="Page-40 : TERMS & CONDITIONS", expect="Something", actual="This thing", image_path="40 GCMS Terms & Conditions", page=page,)
    
    page.get_by_role("button", name=f"{applicants_group[0]["APPLICANT_TERMS_CONDITIONS"]}").click()

    # If conditions are declined, exit the test case
    if applicants_group[0]["APPLICANT_TERMS_CONDITIONS"] == "Decline":
        return


    # PAGE-41 : GCMS HOMEPAGE - CBSA MTL AIRPORT
    # -----------------------------------------------------------------------------
    # don't go too fast
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(1000)

    step_logger( title="Page-41 : GCMS HOMEPAGE", expect="Something", actual="This thing", image_path="41 GCMS Homepage", page=page,)

    # Confirm GCMS welcome message is for 'CBSA Motnreal airport'
    expect(page.locator("#s_4_l_salutation")).to_contain_text("Montreal")

    # if GCMS top menu is not open/hidden, click on the arrow to open it
    file_in_menubar = page.get_by_role("menubar").filter(has_text="File")
    if not file_in_menubar.is_visible():
        page.get_by_role("navigation", name="Application Menu").get_by_role("link").click()

    # Get GCMS current 'version.build'
    page.get_by_role("menuitem", name="Help").click()
    with page.expect_popup() as page1_info:
        page.get_by_role("menuitem", name="About GCMS").click()
    page1 = page1_info.value
    # get the value such: "Version: 38.00.00.06.01"
    version_text = page1.locator("body p", has_text="Version:").inner_text()
    # get the GCMS Version.Build such as "38.00.00.06.01"
    applicants_group[0]["GCMS_VERSION"] = version_text.split("Version:")[-1].strip()
    #applicant["GCMS_VERSION"] = re.search(r'Version:\s*([\d.]+)', version_text)
    page1.close()


    # PAGE-42 : GCMS IMM VIEW > PROSPECTIVE APP#    :    'X'L400001234
    # -----------------------------------------------------------------------------
    page.get_by_role("link", name="IMM", exact=True).click()
    #page.get_by_role("button", name="All Office Applications List:Query").click()
    #page.get_by_role("region", name="All Office Applications List").get_by_role("textbox", name="App/Case #").fill( 'X' + applicants_group[0]["APPLICANT_APPLICATION_NUMBER"] )        # Prospective state has X : " 'X'L400005580 "
    #page.get_by_role("button", name="All Office Applications List:Go").click()

    app_num = 'X' + applicants_group[0]["APPLICANT_APPLICATION_NUMBER"]             #   " 'X'L400005580 "
    #list_region = page.get_by_role("region", name="All Office Applications List")
    list_region = page.locator("[id=\"1_s_2_l_CIC_Application_Number\"]")

    for attempt in range(18):  # 18 attempts * 10 seconds = 180 seconds (3 minutes)
        page.get_by_role("button", name="All Office Applications List:Query").click()
        list_region.get_by_role("textbox", name="App/Case #").fill(app_num)
        page.get_by_role("button", name="All Office Applications List:Go").click()
        
        # Wait briefly for Siebel's "Loading..." AJAX request to finish
        page.wait_for_timeout(1500)
        
        # Exit the loop immediately once the record appears
        if page.locator("[id=\"1_s_2_l_CIC_Application_Status\"]").is_visible():
            break
            
        # Stop with an error if the 18th attempt (3 minutes) also fails
        if attempt == 17:
            raise TimeoutError(f"Record {app_num} not found after 3 minutes.")
            
        # Wait 10 seconds before re-running the query
        page.wait_for_timeout(10000)

    # click away, then click on App# to open
    page.locator("[id=\"1_s_2_l_CIC_Application_Status\"]").click()
    page.get_by_role("link", name=f"X{applicants_group[0]["APPLICANT_APPLICATION_NUMBER"]}").click()


    # PAGE-43 : GCMS IMM > BIOMETRIC = 'EXEMPT - OTHER'
    # -----------------------------------------------------------------------------
    page.wait_for_timeout(2000)

    # 1. Exempt Biometrics ?
    page.get_by_role("combobox", name="Assessment").click()
    page.locator("[id=\"s_1_1_7_0_icon\"]").click()
    page.get_by_role("listitem").get_by_text("Exempt - Other", exact=True).click()
    # describe why
    page.get_by_role("textbox", name="Other Description").click()
    page.get_by_role("textbox", name="Other Description").fill("no particular reason")
    # Save
    page.get_by_role("button", name="REF-CLM Form: Menu").click()
    page.get_by_role("menuitem", name="Save Record [Ctrl+S]").click()


    # PAGE-45 : GCMS IMM > AUTOMATION ACTIVITIES
    # -----------------------------------------------------------------------------

    # 2. Automation Activities
    page.get_by_label("Third Level View Bar").select_option("tabScreen20")
    page.locator("[id=\"1_s_11_l_CIC_Activity_Status\"]").click()
    page.locator("[id=\"s_11_2_15_0_icon\"]").click()
    page.get_by_role("listitem").get_by_text("New Client", exact=True).click()
    # Save
    page.get_by_role("button", name="Activities List: Menu", exact=True).click()
    page.get_by_role("menuitem", name="Save Record [Ctrl+S]").click()
    page.reload()

    # 3. Promote application ?
    page.wait_for_timeout(2000)
    page.get_by_role("button", name="REF-CLM Form:Promote").click()
    page.reload()
    # expect(??????? Status = Open, not )

    # PAGE-45 : GCMS IMM > ELIGIBILITY > MEDICAL 
    # -----------------------------------------------------------------------------

    # Cancel Medical 
    page.get_by_role("link", name="Admissibilities").click()
    page.get_by_role("link", name="Medical", exact=True).click()
    page.locator("[id=\"1_s_3_l_CIC_Activity_Status\"]").click()
    page.locator("[id=\"s_3_2_23_0_icon\"]").click()
    page.get_by_role("listitem").get_by_text("Cancelled", exact=True).click()
    # Save
    page.get_by_role("button", name="Admissibility - Medical List: Menu").click()
    page.get_by_role("menuitem", name="Save Record [Ctrl+S]").click()

    """ 
    # Eligibility = Deferred ?
    page.get_by_role("link", name="Eligibility").click()

    #page.get_by_role("main", name="Eligibility").get_by_text("Referred", exact=True).click()
    page.locator("[id=\"1_s_2_l_Status\"]").click()
    page.locator("[id=\"s_2_2_28_0_icon\"]").click()
    page.get_by_role("listitem").get_by_text("Cancelled", exact=True).click()


    # PAGE-44 : GCMS IMM > ADMISSIBILITIES > CRIMINALITY
    # -----------------------------------------------------------------------------

    # 2. IMM > Admissibilities >  Criminality > 
    page.get_by_role("link", name="Admissibilities").click()
    page.get_by_role("link", name="Criminality").click()
    # Cancel Criminality Check
    page.locator("[id=\"1_s_3_l_CIC_Activity_Status\"]").click()
    page.locator("[id=\"s_3_2_15_0_icon\"]").click()
    #page.get_by_role("listitem").get_by_text("Cancelled", exact=True).click()
    # Save record
    page.get_by_role("button", name="Admissibility - Criminality List: Menu").click()
    page.get_by_role("menuitem", name="Save Record [Ctrl+S]").click()

    """
    page.pause()








# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 
#                              SCENARIOS FRENCH                               #
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 

def main_asylum_fr(page, env, step_logger, request, scenario):

    applicants_group = scenario["applicants_group"]

    # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 
    #                            HOW MANY APPLICATIONS ?                          #
    # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 
    # Default is 1 ; Use for Data Creation [ for Allen Burke ]                    #
    N = 100
    # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #


    # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 
    #                           TEST CASE STARTS NOW...                           #
    # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 

    for applicant_nbr, applicant in enumerate(applicants_group):

        # PAGE-1 TO PAGE-8 : FOR THE HEAD OF FAMILY [FIRST APPLICANT]. NOT OTHER MEMBERS
        # -----------------------------------------------------------------------------
        if(applicant["APPLICANT_RELATION_TO_HEAD_OF_FAMILY"]=="Head of Family"):

            # PAGE-1 : LOGIN
            # -----------------------------------------------------------------------------
            page.goto(env.get("CLOUD_PORTAL_URL_FR"))

            # Login as Client
            if(applicant["APPLICANT_LOGIN_AS"]=="Client"):
                page.pause()
                page.get_by_role("textbox", name="Adresse courriel").click()
                page.get_by_role("textbox", name="Adresse courriel").fill(env.get("CLOUD_PORTAL_CLIENT_USERNAME"))
                page.get_by_role("textbox", name="Mot de passe").click()
                page.get_by_role("textbox", name="Mot de passe").fill(env.get("CLOUD_PORTAL_CLIENT_PASSWORD"))

            # Login as Representative
            if(applicant["APPLICANT_LOGIN_AS"]=="Representative"):
                page.get_by_role("textbox", name="Adresse courriel").click()
                page.get_by_role("textbox", name="Adresse courriel").fill(env.get("CLOUD_PORTAL_REPRESENTATIVE_USERNAME"))
                page.get_by_role("textbox", name="Mot de passe").click()
                page.get_by_role("textbox", name="Mot de passe").fill(env.get("CLOUD_PORTAL_REPRESENTATIVE_PASSWORD"))

            step_logger( title="Page-1 : SE CONNECTER", expect="Something", actual="This thing", image_path="1 se connecter", page=page,)

            step_logger( title="Page-1 : SE CONNECTER", expect="Something", actual="This thing", image_path="1 se connecter", page=page,)
            # logger.info("Login to Cloud Portal")

            page.get_by_role("button", name="Se connecter").click()


            # PAGE-2 : TERMS & CONDITIONS
            # -----------------------------------------------------------------------------
            if(applicant["APPLICANT_TERMS_AGREEMENT"]=="Yes"):
                step_logger( title="Page-2 : Avis", expect="Something", actual="This thing", image_path="2 Avis", page=page,)
                page.locator("#btnIAgree").click(force=True)
            if(applicant["APPLICANT_TERMS_AGREEMENT"]=="No"):
                page.locator("#btnIDoNotAccept").click(force=True)
                page.locator("#btnExit").click(force=True)
                return
            #logger.info("Accept Terms & Conditions")
