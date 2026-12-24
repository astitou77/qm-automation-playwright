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
def get_python_app_scenario1_data():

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

    # page-4
    applicant_date_required = fake.date_between(start_date="+1M", end_date="+3M").strftime("%Y/%m/%d")      # 1 to 3 months in the future in format (e.g., "2026/12/23")

    # page-5
    applicant_last_name = fake.last_name_male()
    applicant_first_name = fake.first_name_male()
    applicant_dob = fake.date_between(start_date="-87y", end_date="-18y").strftime("%Y/%m/%d")


    # the default applicant dictionary is used to create the Head of Family, Spouse, Son, Daughter, etc. applicants in the group application.
    DEFAULT_APPLICANT = {

        # DATA INPUTS - PAGE-1 : GCMS LOGIN - GATINEAU PASSPORT USER ROLE
        # -----------------------------------------------------------------------------
        # N/A

        # DATA INPUTS - PAGE-2 : GCMS TERMS & CONDITIONS
        # -----------------------------------------------------------------------------
        "TERMS_AND_CONDITIONS" : ["Accept", "Decline"],
        "APPLICANT_TERMS_CONDITIONS" : "Accept",

        # DATA INPUTS - PAGE-3 : GCMS HOMEPAGE - GATINEAU PASSPORT USER ROLE
        # -----------------------------------------------------------------------------
        "GCMS_VERSION": None,                        # initialized by the 'main' script ex.: 38.00.00.06.01
        
        # DATA INPUTS - PAGE-4 : GCMS PPT VIEW > NEW
        # -----------------------------------------------------------------------------
        "SUBCATEGORY": ["Adult", "Child", "Renewal"],
        "APPLICANT_SUBCATEGORY": "Adult",

        "RECEIVED_VIA": ["Canada Post - RA", "CXP", "Drop-Box", "Email", "ESDC - RA", 
                        "In-Person", "Mail", "Mail - US", "Member of Parliament", "On-line"],
        "APPLICANT_APP_RECEIVED_VIA": "In-Person",

        "APPLICANT_DATE_REQUIRED": applicant_date_required,

        "APPLICANT_PRIMARY_OFFICE": "Not Generated Yet",
        "APPLICANT_APPLICATION_NUMBER": "Not Generated Yet",
        "APPLICANT_APPLICATION_STATUS": "Not Generated Yet",
        "APPLICANT_COST_RECOVERY": "Not Generated Yet",

        # DATA INPUTS - PAGE-5 : LINK APPLICATION TO A CLIENT
        # -----------------------------------------------------------------------------
        "APPLICANT_FIRST_NAME": applicant_first_name,
        "APPLICANT_LAST_NAME": applicant_last_name,

        "GENDER": ["Male", "Female", "Unknown", "Another gender"],
        "APPLICANT_GENDER": "Male",

        "APPLICANT_DOB": applicant_dob,

        "APPLICANT_COB": "Canada",
        "APPLICANT_PLACE_OF_BIRTH": "Montreal",

        # DATA INPUTS - PAGE-6 : PPT > UPLOAD DOCS
        # -----------------------------------------------------------------------------
        "CORRESPONDENCE_TYPE": {"PPT DEC":"61", "PPT CMB":"75", "PPT CRM":"76", "PPT Child App": "60", 
        "PPT Application Forms": "58", "PPT Admissibility": "52", "PPT Passport": "62", "PPT Other": "57"},
        "APPLICANT_CORRESPONDENCE_TYPE": "PPT DEC",

        "CORRESPONDENCE_ITEM": ["Documentary Evidence of Citize", "Long Form Birth Certificate", "Birth registration/certificate", 
        "Registration Birth Abroad", "Citizenship Certificate", "Naturalisation Certificate", "Certificate of Retention"],
        "APPLICATION_CORRESPONDENCE_ITEM": "Birth registration/certificate",

        "RECEIVED_VIA": {"Delivered in Person": "03", "Mail": "06", "Online": "14", "ESDC - RA": "16", "Canada Post - RA": "17", 
        "Member of Parliament": "18", "Drop-Box": "19", "Mail - US": "20", "Telephone": "21", "Webform": "22", "WebJourney": "25"},
        "APPLICANT_DOC_RECEIVED_VIA": "Delivered in Person",

        "APPLICANT_DOCUMENT_NUMBER": "31797561",

        "COUNTRY_OF_ISSUE": {"CAN (Canada)": "511", "AUS (Australia)": "305", "NZL (New Zealand)": "339", "USA (United States of America)": "461", "MAR (Morocco)": "133"},
        "APPLICANT_COUNTRY_OF_ISSUE": "CAN (Canada)",

        "PROVINCE_OF_ISSUE": {"Alberta": "09", "British Columbia": "11", "Manitoba": "07", "New Brunswick": "04", "Newfoundland and Labrador": "01", "Northwest Territories": "10", 
        "Nova Scotia": "03", "Nunavut": "64", "Ontario": "06", "Prince Edward Island": "02", "Quebec": "05", "Saskatchewan": "08", "Yukon": "12"},
        "APPLICANT_PROVINCE_OF_ISSUE": "Ontario",

        "APPLICANT_DOC_ISSUE_DATE": "2026/01/12",
        "APPLICANT_DOC_EXPIRY_DATE": "2028/06/12",


        # DATA INPUTS - PAGE-10 : CLIENTS & PARTIES > GUARANTOR (MUST HAVE EXISTING VALID PASSPORT...)
        # -----------------------------------------------------------------------------
        "APPLICANT_GUARANTOR_FIRST_NAME_STE": "Mila",
        "APPLICANT_GUARANTOR_LAST_NAME_STE": "QA",
        "APPLICANT_GUARANTOR_FIRST_NAME_STG": "Lin",
        "APPLICANT_GUARANTOR_LAST_NAME_STG": "Yamin",


        # DATA INPUTS - PAGE-16: FEES
        # -----------------------------------------------------------------------------
        "FEES_IPRMS": ["Exempt", "Paid"],
        "APPLICANT_FEES_IPRMS": "Exempt",
        "APPLICANT_FEES_IPRMS_PAID_RECEIPT": "M422546672",
    }


    # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 
    #            TEST CASE SCENARIO OVERRIDES 'DEFAULT_APPLICANT' ANSWERS         #
    # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 
    
    # 1. Head of Family
    head_of_family = {
        **DEFAULT_APPLICANT,
        "APPLICANT_LAST_NAME": "QM-PPT-" + applicant_last_name,
        "APPLICANT_FIRST_NAME": applicant_first_name,
        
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
