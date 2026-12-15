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

import importlib

#@pytest.mark.title("7 REF > Regression-1 : Individual (adult) - By Applicant")
#@pytest.mark.ado_test_case(1264146)
def get_scenario1_regression_data():

    # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 
    #                            TEST CASE DESCRIPTION                            #
    # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 

    """
    ADO Item: Work Item #0000000
    Scenario: Login to TEMPO, Create an Adult application abroad (PMAP)
              Process application in GCMS
    """

    # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 
    #                      DEFAULT APPLICANT'S DATA INPUTS...                     #
    # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 

    # Generates the massive 500+ field dictionary.
    # Evaluated fresh every time it is called to ensure random data.
    fake=Faker()

    # page-3
    #application_creation_date = today.strftime("%B %#d, %Y")

    # page-6
    applicant_existing_date_of_birth = fake.date_between(start_date="-80y", end_date="-20y")

    # page-9
    applicant_last_name = fake.last_name_male()
    applicant_first_name = fake.first_name_male()


    # page-15
    applicant_passport_issue_date = fake.date_between(start_date="-10y", end_date="-1y")
    applicant_passport_expiry_date = fake.date_between(start_date=applicant_passport_issue_date, end_date="+10y")

    # page-32
    applicant_trv_date=fake.date_between(start_date="-1y", end_date="-90d")
    applicant_trv_date_issue=fake.date_between(start_date=applicant_trv_date, end_date="-30d")
    applicant_trv_date_expiry=fake.date_between(start_date="+1y", end_date="+10y")
    applicant_trv_date_refusal=fake.date_between(start_date=applicant_trv_date, end_date="-30d")


    # the default applicant dictionary is used to create the Head of Family, Spouse, Son, Daughter, etc. applicants in the group application.
    DEFAULT_APPLICANT = {

        # DATA INPUTS - PAGE-1 : TEMPO LOGIN
        # -----------------------------------------------------------------------------
        "LOGIN_AS" : ["Client", "Representative"],
        "APPLICANT_LOGIN_AS" : "Client",  # !!! IMPORTANT ANSWER !!!


        # DATA INPUTS - PAGE-2 : WELCOME TO TEMPO
        # -----------------------------------------------------------------------------
        "MENU" : {"Search", "New passport application", "Supplementary services", "Reporting", "Distribution", "Message Centre - no unread"},
        
        "APPLICANT_MENU" : "New passport application",

        "NEW_PPT_APPLICATION" : {"Regular passport - Simplified renewal":"PpitRenewAdultSimple", 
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
                                 "Groups - Create a group":"ppit-group"},
        
        "APPLICANT_NEW_PPT_APPLICATION" : "Regular passport - Adult",


        # DATA INPUTS - PAGE-33 : ACCOMODATIONS
        # -----------------------------------------------------------------------------
        "ACCOMODATIONS":{"Deaf or hard of hearing", "Blind or has a visual", "Mobility impairment (uses a wheelchair, cane, etc.)", "Unable to understand the"},
        "APPLICANT_ACCOMODATIONS":["Mobility impairment (uses a wheelchair, cane, etc.)", "Unable to understand the proceeding"],
        "APPLICANT_ACCOMODATIONS_OTHER":"yes i need help getting my ref claim help me"     # to skip, set as : APPLICANT_ACCOMODATIONS_OTHER="" 

    }


    # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 
    #            TEST CASE SCENARIO OVERRIDES 'DEFAULT_APPLICANT' ANSWERS         #
    # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 
    
    # 1. Head of Family
    head_of_family = {
        **DEFAULT_APPLICANT,
    }

    # 2. Spouse
    spouse = {
        **DEFAULT_APPLICANT,
    }

    # 3. Son
    son1 = {
        **DEFAULT_APPLICANT,
    }

    # 4. Daughter
    daughter1 = {
        **DEFAULT_APPLICANT,
    }

    # Group Applicants
    applicants_group = [head_of_family]

    return {"scenario_name": "Single (Adult), By Applicant", "applicants_group": applicants_group} 

