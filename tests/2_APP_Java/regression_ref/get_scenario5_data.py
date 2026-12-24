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
def get_scenario5_data():

    # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 
    #                            TEST CASE DESCRIPTION                            #
    # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 

    """
    ADO Item: Work Item #12345
    Scenario: Verify that a registered user can successfully log in using 
              valid credentials and is redirected to the dashboard.
    """

    # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 
    #                      DEFAULT APPLICANT'S DATA INPUTS...                     #
    # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 

    # Generates the massive 500+ field dictionary.
    # Evaluated fresh every time it is called to ensure random data.
    fake=Faker()

    # page-1
    #cloud_portal_url = env.get("CLOUD_PORTAL_URL")
    #cloud_portal_client_username = env.get("CLOUD_PORTAL_CLIENT_USERNAME")
    #cloud_portal_client_password = env.get("CLOUD_PORTAL_CLIENT_PASSWORD")
    #cloud_portal_representative_username = env.get("CLOUD_PORTAL_REPRESENTATIVE_USERNAME")
    #cloud_portal_representative_password = env.get("CLOUD_PORTAL_REPRESENTATIVE_PASSWORD")

    # page-3
    today =  datetime.now()     # specific_date = datetime(2026, 10, 4)
    # Use %#d instead of %-d for Windows
    # formatted_today_date = today.strftime("%B %-d, %Y").replace(" 0", " ")
    application_creation_date = today.strftime("%B %#d, %Y")

    # page-6
    applicant_existing_date_of_birth = fake.date_between(start_date="-80y", end_date="-20y")

    # page-9
    applicant_last_name = fake.last_name_male()
    applicant_first_name = fake.first_name_male()

    # page-10
    EYE_COLOUR_OPTIONS = {'Black':'01', 'Blue': '02', 'Brown': '03', 'Green': '04', 'Hazel': '05', 'Grey': '06', 'Pink': '07', 'Sea Green': '08', 'Other': '09'}
    applicant_eye_color_name = random.choice(list(EYE_COLOUR_OPTIONS.keys()))

    # page-11
    applicant_other_first_name = "OtherName-"+ applicant_first_name

    # page-13
    ircc_interview_locations = ["Calgary IRCC", "Charlottetown IRCC", "Edmonton IRCC", "Etobicoke IRCC", "Fredericton IRCC", "Halifax IRCC", 
                                "Hamilton IRCC", "Kitchener IRCC", "London IRCC", "Montreal Immigration", "Niagara Falls IRCC", "Ottawa IRCC", 
                                "Saskatoon IRCC", "St. John's IRCC", "Vancouver Immigration", "Whitehorse IRCC", "Windsor IRCC", "Winnipeg IRCC", 
                                "Yellowknife IRCC"],
    applicant_interview_location = random.choice(ircc_interview_locations)

    # page-15
    applicant_passport_issue_date = fake.date_between(start_date="-10y", end_date="-1y")
    applicant_passport_expiry_date = fake.date_between(start_date=applicant_passport_issue_date, end_date="+10y")

    applicant_other_country_ppt_issue_date = fake.date_between(start_date="-10y", end_date="-1y")
    applicant_other_country_ppt_expiry_date = fake.date_between(start_date=applicant_other_country_ppt_issue_date, end_date="+10y")

    # page-18
    applicant_dad_dob=fake.date_between(start_date="-70y", end_date="-50y")
    applicant_mom_dob=fake.date_between(start_date="-70y", end_date="-50y")

    # page-20
    #"APPLICANT_GRANDFATHER_DAD_SIDE_DOB":fake.date_of_birth(minimum_age=70, maximum_age=100),
    #"APPLICANT_GRANDMOTHER_DAD_SIDE_DOB": fake.date_of_birth(minimum_age=70, maximum_age=100), 
    #"APPLICANT_GRANDFATHER_MOM_SIDE_DOB": fake.date_of_birth(minimum_age=70, maximum_age=100), 
    #"APPLICANT_GRANDMOTHER_MOM_SIDE_DOB": fake.date_of_birth(minimum_age=70, maximum_age=100),

    # page-24
    applicant_foreign_countries_visited_start_date = fake.date_between(start_date='-10y', end_date='-1d')
    applicant_foreign_countries_visited_end_date = fake.date_between(start_date=applicant_foreign_countries_visited_start_date, end_date='-1d')

    # page-25
    applicant_job_start_date = fake.date_between(start_date='-15y', end_date='-10y')
    applicant_job_end_date = fake.date_between(start_date=applicant_job_start_date, end_date='-1d'), # Not working, needs 10 full last years of work

    # page-26
    applicant_post_secondary_start_date = fake.date_between(start_date='-15y', end_date='-6m')
    applicant_post_secondary_end_date = fake.date_between(start_date=applicant_post_secondary_start_date, end_date='-6m')

    # page-27
    applicant_military_service_date_start = fake.date_between(start_date="-20y", end_date="-1y")
    applicant_military_service_date_end = fake.date_between(start_date=applicant_military_service_date_start, end_date="-1y")

    # page-27a
    applicant_military_unit_start_date=fake.date_between(start_date="-15y", end_date="-5y")
    applicant_military_unit_end_date=fake.date_between(start_date=applicant_military_unit_start_date, end_date="-1y")

    # page-28
    applicant_police_start_date=fake.date_between(start_date="-10y", end_date="-5y")
    applicant_police_end_date=fake.date_between(start_date=applicant_police_start_date, end_date="-1y")

    # page-29
    applicant_government_date_start=fake.date_between(start_date="-10y", end_date="-5y")
    applicant_government_date_end=fake.date_between(start_date=applicant_government_date_start, end_date="-1y")

    # page-29a
    applicant_government_start_date=fake.date_between(start_date="-10y", end_date="-5y")
    applicant_government_end_date=fake.date_between(start_date=applicant_government_start_date, end_date="-5y")

    # page-30
    applicant_criminality_arrested_start_date=fake.date_between(start_date="-10y", end_date="-1y")
    applicant_criminality_arrested_end_date=fake.date_between(start_date=applicant_criminality_arrested_start_date, end_date="-2d")
    applicant_criminality_chargedd_date_crime=fake.date_between(start_date="-10y", end_date="-1y")
    applicant_criminality_charged_date=fake.date_between(start_date=applicant_criminality_chargedd_date_crime, end_date="-2d")

    # page-32
    applicant_trv_date=fake.date_between(start_date="-1y", end_date="-90d")
    applicant_trv_date_issue=fake.date_between(start_date=applicant_trv_date, end_date="-30d")
    applicant_trv_date_expiry=fake.date_between(start_date="+1y", end_date="+10y")
    applicant_trv_date_refusal=fake.date_between(start_date=applicant_trv_date, end_date="-30d")


    # the default applicant dictionary is used to create the Head of Family, Spouse, Son, Daughter, etc. applicants in the group application.
    DEFAULT_APPLICANT = {
        # DATA INPUTS - PAGE-1 : LOGIN
        # -----------------------------------------------------------------------------
        "LOGIN_AS" : ["Client", "Representative"],
        "APPLICANT_LOGIN_AS" : "Client",  # !!! IMPORTANT ANSWER !!!

        # DATA INPUTS - PAGE-2 : TERMS & CONDITIONS
        # -----------------------------------------------------------------------------
        "TERMS_AGREEMENT" : {"Yes", "No"},
        "APPLICANT_TERMS_AGREEMENT" : "Yes",

        # DATA INPUTS - PAGE-3 : PORTAL HOMEPAGE
        # -----------------------------------------------------------------------------
        # TODO : Add this to dictionary
        "APPLICANT_APPLICATION_ID" : None,
        "APPLICANT_APPLICATION_TYPE" : 'Refugee claim',
        "APPLICANT_APPLICATION_NUMBER" : None,       # TODO : Review !!!
        "APPLICANT_APPLICATION_DATE_CREATED" : application_creation_date,

        # DATA INPUTS - PAGE-5 : REPRESENTATIVE = NO
        # -----------------------------------------------------------------------------
        "REPRESENTATIVE" : {"Yes":"01", "No":"02"},
        "APPLICANT_REPRESENTATIVE" : "Yes",                    # !!! IMPORTANT ANSWER !!!
        "REPRESENTATIVE_RELATIONSHIP" : {"Family member":"01", "Friend":"07", "Other":"08"},
        "APPLICANT_REPRESENTATIVE_RELATIONSHIP" : "Other",
        "APPLICANT_REPRESENTATIVE_RELATIONSHIP_OTHER" : "Facebook coordinator Representative",
        "APPLICANT_REPRESENTATIVE_LAST_NAME" : "Representative-"+fake.last_name(),
        "APPLICANT_REPRESENTATIVE_FIRST_NAME" : fake.first_name(),
        "REPRESENTATIVE_TEL_TYPE" : {"Residential":"01", "Cellular":"02", "Other":"05"},
        "APPLICANT_REPRESENTATIVE_TEL_TYPE" : "Cellular",
        "REPRESENTATIVE_TEL_COUNTRY" : {"Canada or the U.S.":"01", "Other":"02"},
        "APPLICANT_REPRESENTATIVE_TEL_COUNTRY" : "Other",
        "APPLICANT_REPRESENTATIVE_TEL_COUNTRY_OTHER" : "200",
        "APPLICANT_REPRESENTATIVE_TELEPHONE_NUMBER" : fake.numerify("##########"),
        "APPLICANT_REPRESENTATIVE_TELEPHONE_EXTENSION" : fake.numerify("####"),
        "APPLICANT_REPRESENTATIVE_ADDRESS_LOOKUP" : "250 Rue Lyse-Daniel",

        # DATA INPUTS - PAGE-6 : NEW OR EXISTING REFUGEE CLAIM = NEW
        # -----------------------------------------------------------------------------
        "EXISTING_REF_CLAIM" : {"Yes":"01", "No":"02"},
        "APPLICANT_EXISTING_REF_CLAIM" : "No",                     # !!! IMPORTANT ANSWER !!!
        "APPLICANT_EXISTING_APPLICATION_NUMBER" : "L123456789",
        "APPLICANT_EXISTING_UCI" : "1234567890",
        "APPLICANT_EXISTING_DATE_OF_BIRTH" : applicant_existing_date_of_birth,

        # DATA INPUTS - PAGE-8 : GROUPS = YES/NO ; DETERMINE DYNAMICALLY**
        # -----------------------------------------------------------------------------
        #"GROUP_APPLICATION" : {"Yes":"01", "No":"02"},
        "APPLICANT_GROUP_APPLICATION" : "Yes",

        # DATA INPUTS - PAGE-9 : MANAGE GROUP - [ Family members Names & Relationship ]
        # -----------------------------------------------------------------------------
        "RELATIONSHIP_TO_HEAD_OF_FAMILY" : {"Head of Family":"00", "Spouse":"01", "Common-Law Partner":"02", "Child":"03", "Son":"04", "Daughter":"05", 
                                            "Step-Son":"06", "Step-Daughter":"07", "Grandchild":"08", "Parent":"09", "Sibling":"10"},
        "APPLICANT_LAST_NAME" : applicant_last_name,
        "APPLICANT_FIRST_NAME" : applicant_first_name,
        "APPLICANT_RELATION_TO_HEAD_OF_FAMILY" : "Head of Family",

        # DATA INPUTS - PAGE-10 : GROUPS PERSONAL INFORMATION - HEAD OF FAMILY
        # -----------------------------------------------------------------------------
        "UNDER_18_SPOUSE_DOB" : fake.date_of_birth(maximum_age=17),
        "APPLICANT_DOB" : fake.date_of_birth(minimum_age=18, maximum_age=100),
        "APPLICANT_SEX" : "Male",
        "GENDER" : {"Male":"2", "Female":"1", "X":"4"},
        "APPLICANT_GENDER" : "Male",
        "SHARE_PRONOUNS": {"Yes":"1", "No":"0"},
        "APPLICANT_SHARE_PRONOUNS" : "Yes",
        "HEIGHT_UNITS": {"In centimetres":"725", "In feet & inches":"726"},
        "APPLICANT_HEIGHT_UNITS" : "In centimetres",
        "APPLICANT_HEIGHT_CM" : fake.random_int(min=150, max=200),
        "APPLICANT_HEIGHT_FT" : fake.random_int(min=4, max=7),
        "APPLICANT_HEIGHT_IN" : fake.random_int(min=0, max=11),
        "EYE_COLOUR_NAME" : {'Black':'01', 'Blue': '02', 'Brown': '03', 'Green': '04', 'Hazel': '05', 'Grey': '06', 'Pink': '07', 'Sea Green': '08', 'Other': '09'},
        "APPLICANT_EYE_COLOUR_NAME" : applicant_eye_color_name,
        "APPLICANT_UCI_OPTIONAL" : "",                                     # OPTIONAL, replace with "" if it might interfere when app reaches GCMS

        # DATA INPUTS - PAGE-11 : OTHER IDENTITIES
        # -----------------------------------------------------------------------------
        "OTHER_NAMES" : {"Yes":"01", "No":"02"},
        "APPLICANT_OTHER_NAMES" : "No",
        "OTHER_NAME_TYPE" : {"Nickname or alias":"01", "Name before marriage or maiden name":"07", "Previous name":"15"},
        "APPLICANT_OTHER_NAME_TYPE" : "Previous name",
        "APPLICANT_OTHER_LAST_NAME" : "OtherName-"+applicant_last_name,
        "APPLICANT_OTHER_FIRST_NAME" : "OtherName-"+applicant_first_name,
        "APPLICANT_OTHER_NAME_USED": False,

        "OTHER_DOB":{"Yes":"01", "No":"02"},
        "APPLICANT_OTHER_DOB":"No", # !!!! TODO TO CORRECT LATER !!!!
        "APPLICANT_OTHER_DOB_DATE":fake.date_between(start_date="-70y", end_date="-20y"),
        "LINKED_NAMES":{applicant_first_name, applicant_other_first_name},
        "APPLICANT_OTHER_DOB_LINKED_NAMES":[applicant_first_name, applicant_other_first_name],

        # DATA INPUTS - PAGE-12 : CONTACT INFORMATION
        # -----------------------------------------------------------------------------
        "APPLICANT_CONTACT_ADDRESS_START_DATE": fake.date_between(start_date="-15y", end_date="-11y"),
        "APPLICANT_CONTACT_ADDRESS_COUNTRY": "Ukraine",
        "APPLICANT_CONTACT_ADDRESS_STREET": "123 Maidan Street, Colombo district",
        "APPLICANT_CONTACT_ADDRESS_CITY": "Sevastopol",
        "APPLICANT_CONTACT_ADDRESS_DETAILS": "Luhansk Province",
        "APPLICANT_CONTACT_ADDRESS_POSTAL": "KW1 V9FF",
        "APPLICANT_CONTACT_ADDRESS_DATE_START": fake.date_between(start_date="-15y", end_date="-11y"),
        "APPLICANT_CONTACT_ADDRESS_DATE_END": fake.date_between(start_date="-60d", end_date="-40d"),
        "CONTACT_STATUS_IN_COUNTRY":{"Citizen":"01", "Foreign National":"02", "Permanent resident":"03", "Protected Person":"04", 
                                "Refugee Claimant":"05", "Student":"06", "Visitor":"07", "Worker":"08"},
        "APPLICANT_CONTACT_STATUS_IN_COUNTRY":"Citizen",
        "MAILING_ADDRESS":{"Yes": "01", "No": "02"},
        "APPLICANT_MAILING_RESIDENTIAL_SAME":"Yes",
        "CONSENT_IRB_EMAIL":{"Yes":"01", "No":"02"},
        "APPLICANT_CONSENT_IRB_EMAIL":"Yes",

        # DATA INPUTS - PAGE-13 : LANGUAGE
        # -----------------------------------------------------------------------------
        "IRCC_INTERVIEW_LOCATIONS":["Calgary IRCC", "Charlottetown IRCC", "Edmonton IRCC", "Etobicoke IRCC", "Fredericton IRCC", 
                                "Halifax IRCC", "Hamilton IRCC", "Kitchener IRCC", "London IRCC", "Montreal Immigration", 
                                "Niagara Falls IRCC", "Ottawa IRCC", "Saskatoon IRCC", "St. John's IRCC", "Vancouver Immigration", 
                                "Whitehorse IRCC", "Windsor IRCC", "Winnipeg IRCC", "Yellowknife IRCC"],
        "APPLICANT_INTERVIEW_LOCATION": applicant_interview_location,

        # DATA INPUTS - PAGE-14 : NATIONALITY & IDENTITY DOCUMENTS
        # -----------------------------------------------------------------------------
        "HOW_BECAME_CITIZEN":{"By Birth": "01", "By Naturalization":"02", "By Descent":"03"},
        "APPLICANT_HOW_BECAME_CITIZEN":"By Birth",
        "STATUS_IN_COUNTRY":{"Citizen": "789", "Permanent Resident":"790", "No Status":"791"},
        "APPLICANT_STATUS_IN_COUNTRY":"Citizen",
        "ADD_PR_COUNTRIES":{"Yes":"01", "No":"02"},
        "APPLICANT_ADDITIONAL_PR_COUNTRIES":"Yes",
        "HAS_NATIONAL_ID_DOC":{"Yes":"01", "No":"02"},
        "APPLICANT_HAS_ID_DOC":"No",
        "NATIONAL_ID_DOC_WHEREABOUTS":{"You have it.":"720", "IRCC or CBSA has it":"719", "Lost, Home, Missing, or Stolen":"721"},
        "APPLICANT_NATIONAL_ID_DOC_WHEREABOUTS":"IRCC or CBSA has it",
        "APPLICANT_NATIONAL_ID_DOC_REASON":"the border agent took my documents at the border or I lost it cant remember",

        # DATA INPUTS - PAGE-15 : TRAVEL DOCUMENT - PASSPORT
        # -----------------------------------------------------------------------------
        "HAS_PASSPORT":{"Yes":"01", "No": "02"},
        "APPLICANT_HAS_PASSPORT":"No",
        "PASSPORT_KIND":{"Regular":"099", "Diplomatic":"02", "Official":"03", "Service":"04"},
        "APPLICANT_PASSPORT_KIND":"Regular",
        "APPLICANT_PASSPORT_COUNTRY_CODE":"UKR (Ukraine)",
        "APPLICANT_PASSPORT_ISSUED_LOCATION":"Ukraine",
        "APPLICANT_PASSPORT_NATIONALITY":"Ukraine",
        "APPLICANT_PASSPORT_NUMBER":"123456789",
        "APPLICANT_PASSPORT_ISSUE_DATE":applicant_passport_issue_date,
        "APPLICANT_PASSPORT_EXPIRY_DATE":applicant_passport_expiry_date,
        "PASSPORT_DOC_HOLDER":{"You have it":"720", "IRCC or CBSA has it":"719", "it's lost, home, missing or stolen":"721"},
        "APPLICANT_PASSPORT_DOC_HOLDER":"IRCC or CBSA has it",
        "APPLICANT_PASSPORT_DOC_HOLDER_IRCC_CBSA":"CBSA and IRCC took my passport not coool",
        "APPLICANT_PASSPORT_DOC_HOLDER_LOST":"not sure why it was lost, back home, missing while stolen and stuff",

        "OTHER_TRAVEL_DOC":{"Yes":"01", "No": "02"},
        "APPLICANT_OTHER_TRAVEL_DOC":"No",
        "OTHER_TRAVEL_DOC_TYPE":{"Certificate of Identity (COI)":"06", "Refugee Travel Document":"07", "Red Cross Travel Document":"08", 
            "Laissez-Passer":"09", "Single Journey Travel Document":"11", "Seaman's Book":"12", 
            "Organization of American States (OAS) Travel Document":"13", "Other travel document":"097"},
        "APPLICANT_OTHER_TRAVEL_DOC_TYPE":"Certificate of Identity (COI)",
        "APPLICANT_OTHER_COUNTRY_CODE":"Ukraine",
        "APPLICANT_OTHER_COUNTRY_TRAVEL":"Ukraine",
        "APPLICANT_OTHER_COUNTRY_TRAVEL_DOC_NUMBER":fake.passport_number(), #fake.bothify(text="??######", letters="ABCDEFGHIJKLMNOPQRSTUVWXYZ")
        "APPLICANT_OTHER_COUNTRY_PPT_ISSUE_DATE":applicant_other_country_ppt_issue_date,
        "APPLICANT_OTHER_COUNTRY_PPT_EXPIRY_DATE":applicant_other_country_ppt_expiry_date,
        "OTHER_HAPPENED":{"You have it":"720", "IRCC or CBSA has it":"719", "Lost, home, missing or stolen":"721"},
        "APPLICANT_OTHER_HAPPENED":"Lost, home, missing or stolen",
        "APPLICANT_OTHER_HAPPENED_IRCC_CBSA":"CBSA & IRCC took my travel doc men, wat da heck man",
        "APPLICANT_OTHER_HAPPENED_LOST_REASON":"not sure why it was lost, back home, missing while stolen and stuff, crazy man, blyat",

        # DATA INPUTS - PAGE-16 : MARITAL STATUS                !!!!!!!!!!! TO REVIEW !!!!!!!!!!!!!!!
        # -----------------------------------------------------------------------------
        # maritalStatus_radio-button-09-input
        "CURRENT_MARITAL_STATUS": {"Annulled Marriage":"09", "Common Law":"03", "Divorced":"04", "Married":"01", 
                                             "Separated":"05", "Single":"02", "Widowed":"06"},
        "APPLICANT_CURRENT_MARITAL_STATUS":"Single",    # Question for Son, Daughter....etc (not Head of family/Spouse)

        "LIVES_WITH_SPOUSE":{"Yes":"01", "No":"02"},
        "APPLICANT_LIVES_WITH_SPOUSE":"Yes",

        "HAD_PREVIOUS_MARRIAGES":{"Yes": "01", "No":"02"},
        "APPLICANT_HAD_PREVIOUS_MARRIAGES":"Yes",

        "MARRIAGE_TYPE":{"Common Law":"03", "Married":"01"},
        "APPLICANT_MARRIAGE_TYPE":"Common Law",

        # DATA INPUTS - PAGE-17 : CHILDREN
        # -----------------------------------------------------------------------------
        "HAS_OTHER_CHILDREN":{"Yes":"01", "No":"02"},
        "APPLICANT_HAS_OTHER_CHILDREN":"No",

        "RELATIONSHIP_TO_OTHER_CHILD":{"Son":"03", "Daughter":"04", "Step-Daughter":"05", "Step-Son":"06"},
        "APPLICANT_RELATIONSHIP_TO_OTHER_CHILD":"Step-Son",

        "OTHER_CHILD_LIVES_WITH_YOU":{"Yes":"01", "No":"02"},
        "APPLICANT_OTHER_CHILD_LIVES_WITH_YOU":"No",

        # DATA INPUTS - PAGE-18  : PARENTS
        # -----------------------------------------------------------------------------
        "APPLICANT_DAD_LAST_NAME":applicant_last_name,
        "APPLICANT_DAD_FIRST_NAME":fake.first_name_male(),
        "RELATIONSHIP_TO_PARENTS":{"Father":"08", "Mother":"07"},
        "APPLICANT_DAD_RELATIONSHIP":"Father",
        "APPLICANT_DAD_DOB":applicant_dad_dob,
        "APPLICANT_DAD_COB":"Ukraine",
        "CITIZENSHIP_COUNTRY":{"Ukraine":"059", "Syria":"210", "Afghanistan":"252", "Iraq":"224", "Eritrea":"162", 
                            "Colombia":"722", "Iran":"223", "Turkey":"045", "Nigeria":"177", "Pakistan":"209", 
                            "India":"205", "Mexico":"501", "Haiti":"654", "DRC Congo":"158", "Somalia":"182"},
        "APPLICANT_DAD_CITIZENSHIP_COUNTRY":"Ukraine",
        "DAD_LIVES_WITH_YOU":{"Yes":"01", "No":"02"},
        "APPLICANT_DAD_LIVES_WITH_YOU":"No",
        "APPLICANT_DAD_LIVES_ELSEWHERE_COUNTRY":"Ukraine",
        "APPLICANT_DAD_LIVES_ELSEWHERE_STREET":"maidan street",
        "APPLICANT_DAD_LIVES_ELSEWHERE_CITY":"kiev city",
        "APPLICANT_DAD_LIVES_ELSEWHERE_DETAILS":"donetsk other address details",
        "APPLICANT_DAD_LIVES_ELSEWHERE_POSTAL_CODE":"k1w29m",

        "APPLICANT_MOM_LAST_NAME":applicant_last_name,
        "APPLICANT_MOM_FIRST_NAME":fake.first_name_female(),
        "RELATIONSHIP_TO_PARENTS":{"Father":"08", "Mother":"07"},
        "APPLICANT_MOM_RELATIONSHIP":"Mother",
        "APPLICANT_MOM_DOB":applicant_mom_dob,
        "APPLICANT_MOM_COB":"Ukraine",
        "CITIZENSHIP_COUNTRY":{"Ukraine":"059", "Syria":"210", "Afghanistan":"252", "Iraq":"224", "Eritrea":"162", 
                            "Colombia":"722", "Iran":"223", "Turkey":"045", "Nigeria":"177", "Pakistan":"209", 
                            "India":"205", "Mexico":"501", "Haiti":"654", "DRC Congo":"158", "Somalia":"182"},
        "APPLICANT_MOM_CITIZENSHIP_COUNTRY":"Ukraine",
        "MOM_LIVES_WITH_YOU":{"Yes":"01", "No":"02"},
        "APPLICANT_MOM_LIVES_WITH_YOU":"No",
        "APPLICANT_MOM_LIVES_ELSEWHERE_COUNTRY":"Ukraine",
        "APPLICANT_MOM_LIVES_ELSEWHERE_STREET":"maidan street",
        "APPLICANT_MOM_LIVES_ELSEWHERE_CITY":"kiev city",
        "APPLICANT_MOM_LIVES_ELSEWHERE_DETAILS":"donetsk other address details",
        "APPLICANT_MOM_LIVES_ELSEWHERE_POSTAL_CODE":"k1w29m",

        # DATA INPUTS - PAGE-19 : SIBLINGS
        # -----------------------------------------------------------------------------
        "HAS_SIBLINGS":{"Yes":"01", "No":"02"},
        "APPLICANT_HAS_SIBLINGS":"Yes",

        "SIBLING_RELATIONSHIP":{"Sister":"11", "Brother":"12", "Half-Sister/Step-Sister":"13", "Half-Brother/Step-Brother":"14"},
        "APPLICANT_SIBLING_RELATIONSHIP":"Brother",

        "SIBLING_LIVES_WITH_YOU":{"Yes":"01", "No":"02"},
        "APPLICANT_SIBLING_LIVES_WITH_YOU":"No",


        # DATA INPUTS - PAGE-20 : GRANDPARENTS
        # -----------------------------------------------------------------------------
        "APPLICANT_GRANDFATHER_DAD_SIDE_LAST_NAME":applicant_last_name,
        "APPLICANT_GRANDFATHER_DAD_SIDE_FIRST_NAME":fake.first_name_male(),
        "APPLICANT_GRANDFATHER_DAD_SIDE_DOB":fake.date_of_birth(minimum_age=70, maximum_age=100),

        "APPLICANT_GRANDMOTHER_DAD_SIDE_LAST_NAME":applicant_last_name,
        "APPLICANT_GRANDMOTHER_DAD_SIDE_FIRST_NAME":fake.first_name_female(),
        "APPLICANT_GRANDMOTHER_DAD_SIDE_DOB": fake.date_of_birth(minimum_age=70, maximum_age=100),  

        "APPLICANT_GRANDFATHER_MOM_SIDE_LAST_NAME":fake.last_name_male(),
        "APPLICANT_GRANDFATHER_MOM_SIDE_FIRST_NAME":fake.first_name_male(),
        "APPLICANT_GRANDFATHER_MOM_SIDE_DOB": fake.date_of_birth(minimum_age=70, maximum_age=100),  

        "APPLICANT_GRANDMOTHER_MOM_SIDE_LAST_NAME":fake.last_name_female(),
        "APPLICANT_GRANDMOTHER_MOM_SIDE_FIRST_NAME":fake.first_name_male(),
        "APPLICANT_GRANDMOTHER_MOM_SIDE_DOB": fake.date_of_birth(minimum_age=70, maximum_age=100),  


        # DATA INPUTS - PAGE-21 : ADDITIONAL FAMILY MEMBERS
        # -----------------------------------------------------------------------------
        "HAS_FAMILY_IN_CANADA":{"Yes":"01", "No":"02"},
        "APPLICANT_HAS_FAMILY_IN_CANADA":"Yes",

        # DATA INPUTS - PAGE-22 : BORDER ENTRY
        # -----------------------------------------------------------------------------
        "HOW_ENTERED_CANADA":{"I entered where border service officers work":"784", 
                            "I crossed at a place that is not an official port of entry":"785"},
        "APPLICANT_HOW_ENTERED_CANADA":"I entered where border service officers work",
        "SHOWED_CBSA_PASSPORT":{"Yes":"01", "No":"02"},
        "APPLICANT_SHOWED_CBSA_PASSPORT":"Yes",

        "MADE_OF_TRAVEL":{"One":"02", "Two":"01", "Three":"03"},

        "TRANSPORT_USED":{"An official border crossing":"786", "Airport":"787", "Marine port":"788"},
        "APPLICANT_TRANSPORT_USED":"Airport",

        "SHOWED_AUTHENTIC_PASSPORT":{"Yes":"01", "No":"02"},
        "APPLICANT_SHOWED_AUTHENTIC_PASSPORT":"No",

        "NON_AUTHENTIC_PASSPORT":{"Fraudulent Passport":"781", "Altered passport":"782", "Another persons passport":"783"},
        "APPLICANT_NON_AUTHENTIC_PASSPORT":"Another persons passport",

        "ILLEGAL_ENTRY_METHOD":{"Hid on a ship or shipping container":"774", "Hid inside a passenger vehicle":"775", 
                            "Hid inside a truck":"776", "Hid inside a Transport container":"777", 
                            "walked or drove through an open area":"778", "Arrived by boat":"779", "Other":"780"},
        "APPLICANT_ILLEGAL_ENTRY_METHOD":"Other",



        # DATA INPUTS - PAGE-23 : SOMEONE ASSISTED YOU
        # -----------------------------------------------------------------------------
        "SOMEONE_ASSISTED_YOU":{"Yes":"01", "No":"02"},
        "APPLICANT_SOMEONE_ASSISTED_YOU":"No",
        "APPLICANT_SOMEONE_ASSISTED_YOU_LAST_NAME":"last-name-person-help-me",
        "APPLICANT_SOMEONE_ASSISTED_YOU_FIRST_NAME":"first-name-person-helped-me",
        "APPLICANT_SOMEONE_ASSISTED_YOU_RELATIONSHIP":"friend from facebook in Canada",
        "SOMEONE_ASSISTED_YOU_HELP":{"Travel Agent":"708", "Facilitator":"709", "Guidance":"710", "Consultant":"710"},
        "APPLICANT_SOMEONE_ASSISTED_YOU_HELP":"Travel Agent",
        "SOMEONE_ASSISTED_YOU_PAID_THEM":{"Yes":"01", "No":"02"},
        "APPLICANT_SOMEONE_ASSISTED_YOU_PAID_THEM":"Yes",
        "APPLICANT_SOMEONE_ASSISTED_YOU_PAID_SUM":"500",
        "SOMEONE_ASSISTED_YOU_KNOW_THEIR_ADDRESS" : {"Yes":"01", "No":"02"},
        "APPLICANT_SOMEONE_ASSISTED_YOU_KNOW_THEIR_ADDRESS":"Yes",
        "APPLICANT_SOMEONE_ASSISTED_YOU_COUNTRY":"Canada",
        "APPLICANT_SOMEONE_ASSISTED_YOU_ADDRESS":"250 Rue Lyse-Daniel", # the 's' is typed separately ? to correct !

        # DATA INPUTS - PAGE-24 : TRAVELLED TO OTHER COUNTRIES
        # -----------------------------------------------------------------------------
        "FOREIGN_COUNTRIES_VISITED":{"Yes":"01", "No":"02"},
        "APPLICANT_FOREIGN_COUNTRIES_VISITED":"No",
        "APPLICANT_FOREIGN_COUNTRIES_VISITED_START_DATE":applicant_foreign_countries_visited_start_date,
        "APPLICANT_FOREIGN_COUNTRIES_VISITED_END_DATE":applicant_foreign_countries_visited_end_date,
        "APPLICANT_FOREIGN_COUNTRIES_VISITED_COUNTRY":"Poland",
        "APPLICANT_FOREIGN_COUNTRIES_VISITED_CITY":"warsaw city",
        "APPLICANT_FOREIGN_COUNTRIES_VISITED_PURPOSE":"Tourism",
        "VISITED_COUNTRY_STATUS":{"Protected Person":"07", "Refugee Claimant":"08", "Visitor":"03", "Worker":"04", "Student":"05", "Other":"06"},
        "APPLICANT_VISITED_COUNTRY_STATUS":"Other",
        "APPLICANT_VISITED_COUNTRY_STATUS_OTHER":"Special Diplomat Visitor Student Protected Preson Ref Claimant and other stuff",

        "FOREIGN_COUNTRIES_REFUSED_YOU":{"Yes":"01", "No":"02"},
        "APPLICANT_FOREIGN_COUNTRIES_REFUSED_YOU":"No",
        "APPLICANT_FOREIGN_COUNTRIES_REFUSAL_DATE":fake.date_between(start_date='-10y', end_date='-1d'),
        "APPLICANT_FOREIGN_COUNTRIES_REFUSED_TO":"Germany, Federal Republic Of",
        "APPLICANT_FOREIGN_COUNTRIES_REFUSAL_REASON":"I went to Berlin initially, and they said I could not stay as a Refugee, not sure why",

        # DATA INPUTS - PAGE-25 : EMPLOYMENT HISTORY
        # -----------------------------------------------------------------------------
        "APPLICANT_JOB_START_DATE":applicant_job_start_date,
        "APPLICANT_JOB_IS_CURRENT":True,
        "APPLICANT_JOB_END_DATE":applicant_job_end_date, # Not working, needs 10 full last years of work
        "APPLICANT_JOB_OCCUPATION":"Agriculture, farming",
        "APPLICANT_JOB_TITLE":"Agriculture and horticulture workers",
        "APPLICANT_JOB_COMPANY":"Farming Co. Ukraine",
        "APPLICANT_JOB_RESPONSIBILITIES":"Farm the land",
        "APPLICANT_JOB_COUNTRY":"Ukraine",
        "APPLICANT_JOB_CITY":"Kiev",
        "APPLICANT_JOB_ADDRESS":"123 Maidan Street",

        # DATA INPUTS - PAGE-26 : EDUCATION HISTORY
        # -----------------------------------------------------------------------------
        "POST_SECONDARY":{"Yes":"01", "No":"02"},
        "APPLICANT_POST_SECONDARY":"No",
        "APPLICANT_POST_SECONDARY_INSTITUTION":"University of Kiev",
        "APPLICANT_POST_SECONDARY_START_DATE":applicant_post_secondary_start_date,
        "APPLICANT_POST_SECONDARY_CURRENTLY":False,
        "APPLICANT_POST_SECONDARY_END_DATE":applicant_post_secondary_end_date,
        "LEVEL_OF_STUDY":{"Primary School":"", "Secondary School":"", "PTC or TCST or DVS or AVS":"", "CEGEP - Pre-university":"", 
                    "College - Certificate":"", "College - Diploma":"", "College - Applied degree":"", "University - Bachelor's Deg.":"", 
                    "University - Master's Deg.":"", "University - Doctorate":"", "University - Other Studies":"", "ESL or FSL":"", 
                    "Other Studies":"", "Not Applicable":"", "Agriculture, Agriculture":"", "":""},
        "APPLICANT_LEVEL_OF_STUDY":"University - Bachelor's Deg.",
        "APPLICANT_FIELD_OF_STUDY":"Agriculture, Agriculture Operations and Related Sciences",
        "POST_SECONDARY_DIPLOMA":{"Yes":"01", "No":"02"},
        "APPLICANT_POST_SECONDARY_DIPLOMA":"Yes",
        "APPLICANT_POST_SECONDARY_DIPLOMA_TITLE":"Masters in Agriculture",
        "APPLICANT_POST_SECONDARY_COUNTRY":"Ukraine",
        "APPLICANT_POST_SECONDARY_CITY":"Kiev",
        "APPLICANT_POST_SECONDARY_ADDRESS":"123 Maidan Street",

        # DATA INPUTS - PAGE-27 : SERVED IN MILITARY
        # -----------------------------------------------------------------------------
        "COUNTRY_HAS_MANDATORY_MILITARY_SERVICE":{"Yes":"01", "No":"02"},
        "APPLICANT_COUNTRY_HAS_MANDATORY_MILITARY_SERVICE":"No",
        "SERVED_IN_MILITARY":{"Yes":"01", "No":"02"},
        "APPLICANT_SERVED_IN_MILITARY":"No",     # Next values are used if this answer is "Yes"
        "APPLICANT_MILITARY_SERVICE_GROUP":"Azov Battalion",
        "APPLICANT_MILITARY_SERVICE_RANK":"Sargent",
        "APPLICANT_MILITARY_SERVICE_DATE_START":applicant_military_service_date_start,
        "APPLICANT_MILITARY_SERVICE_CURRENTLY":False,     # if False, provide End Date, and reason why
        "APPLICANT_MILITARY_SERVICE_DATE_END":applicant_military_service_date_end,
        "MILITARY_SERVICE_END_REASON":{"Completed Mandatory Service":"797", "Deserted or abandoned post":"798", 
                                        "Discharged (please provide reason)":"799", "Resigned to continue working elsewhere":"800",
                                        "Retired, no longer working":"801", "Employment terminated (please provide reason)":"802", 
                                        "Transferred or re-assigned to another job":"803", "Other (please provide reason)":"804"},
        "APPLICANT_MILITARY_SERVICE_END_REASON":"Discharged (please provide reason)",
        "APPLICANT_MILITARY_SERVICE_END_REASON_DISCHARGED":"I finished my service honorably, and was discharged yo",
        "APPLICANT_MILITARY_SERVICE_END_REASON_TERMINATED":"Employment was terminated because war started, and bad economy yo",
        "APPLICANT_MILITARY_SERVICE_END_REASON_OTHER":"I left the war, I was so scared man, it was crazy back there, shit waz crazy",
        "MILITARY_SERVICE_TYPE":{"Mandatory military service":"728", "Volunteer service":"729"},
        "APPLICANT_MILITARY_SERVICE_TYPE":"Mandatory military service",

        "INVOLVED_IN_COMBAT":{"Yes":"01", "No":"02"},
        "APPLICANT_INVOLVED_IN_COMBAT":"Yes",
        "APPLICANT_INVOLVED_IN_COMBAT_DETAILS":"i was involved in combat and combat support operations all da time",

        "PARTICIPATED_IN_ARRESTS":{"Yes":"01", "No":"02"},
        "APPLICANT_PARTICIPATED_IN_ARRESTS":"Yes",
        "APPLICANT_PARTICIPATED_IN_ARRESTS_REASON":"i participated in arrests, interrogations, and detentions every day man",

        "SERVED_DURING_PROTESTS":{"Yes":"01", "No":"02"},
        "APPLICANT_SERVED_DURING_PROTESTS":"Yes",
        "APPLICANT_SERVED_DURING_PROTESTS_REASON":"yes, during my service there was lots of civil unrest, protests and riots every second man",

        "PRISONERS_ILL_TREATMENT":{"Yes":"01", "No":"02"},
        "APPLICANT_PRISONERS_ILL_TREATMENT":"Yes",
        "APPLICANT_PRISONERS_ILL_TREATMENT_REASON":"yes, I was just following orders man, i witnessed and participated in the ill treatment of prisoners and civilians, looting, and desecration of religious buildings, dont judge me man",

        "RECEIVED_MEDALS":{"Yes":"01", "No":"02"},
        "APPLICANT_RECEIVED_MEDALS":"Yes",
        "APPLICANT_RECEIVED_MEDALS_REASON":"I received the medal of honor from president Zavroskyi",

        "MILITARY_TRAINING":{"Yes":"01", "No":"02"},
        "APPLICANT_MILITARY_TRAINING":"Yes",
        "APPLICANT_MILITARY_TRAINING_REASON":"Yes, I received special training from NATO forces in Kiev for years before the war started, i can fight man, im so strong",

        # DATA INPUTS - PAGE-27A : MILITARY POSTS
        # -----------------------------------------------------------------------------
        "APPLICANT_UNIT_TYPE":"Paramilitary unit in Ukraine man, believe me",
        "APPLICANT_UNIT_NAME":"Azov Battalion Unit 12345",
        "APPLICANT_MILITARY_TITLE":"Sargent Chief of da Donetsk unitz",
        "APPLICANT_MILITARY_UNIT_START_DATE":applicant_military_unit_start_date,
        "APPLICANT_MILITARY_UNIT_END_DATE":applicant_military_unit_end_date,
        "MILITARY_SERVICE_TYPE":{"Mandatory military service (conscript)":"728", "Volunteer service":"729"},
        "APPLICANT_MILITARY_SERVICE_TYPE":"Mandatory military service (conscript)",
        "APPLICANT_MILITARY_PEOPLE_SUPERVISED":"38",
        "APPLICANT_MILITARY_COUNTRY":"Ukraine",
        "APPLICANT_MILITARY_CITY":"Kiev City",
        "APPLICANT_MILITARY_BASE_OFFICE":"Kiev outskirts",
        "APPLICANT_MILITARY_SUPERVISING_OFFICER":"Colonel Vladimir Popovskyi",
        "APPLICANT_MILITARY_REGIMENT_COMMANDER":"General Magdanovskyi",
        "APPLICANT_MILITARY_OPS_COMMANDER":"Super General Spaktovskyi",
        "APPLICANT_MILITARY_DUTIES":"Destroy da enemy in da battle man, capich",

        # DATA INPUTS - PAGE-28 : POLICE HISTORY
        # -----------------------------------------------------------------------------
        "POLICE_SERVICE":{"Yes":"01", "No":"02"},
        "APPLICANT_POLICE_SERVICE":"No",
        "APPLICANT_POLICE_RANK":"Police Chief",
        "APPLICANT_POLICE_START_DATE":applicant_police_start_date,
        "APPLICANT_POLICE_CURRENTLY":False,
        "APPLICANT_POLICE_END_DATE":applicant_police_end_date,
        "POLICE_ENDED_REASON":{"Completed Mandatory Service", "Deserted or abandoned post", "Discharged (please provide reason for discharge)", 
                            "Resigned to continue working elsewhere", "Retired, no longer working", "Employment terminated (please provide reason why)", 
                            "Transferred or re-assigned to another job", "Other (please provide details)"},
        "APPLICANT_POLICE_ENDED_REASON":"Discharged (please provide reason for discharge)",
        "MANDATORY_SERVICE":{"Mandatory military service (conscript)":"728", "Volunteer service":"729"},
        "APPLICANT_POLICE_MANDATORY_SERVICE":"Volunteer service",

        "POLICE_COMBAT":{"Yes":"01", "No":"02"},
        "APPLICANT_POLICE_COMBAT":"Yes",
        "APPLICANT_POLICE_COMBAT_REASON":"I was involved in combat and combat support, not my fault, dont judge me",

        "POLICE_ARRESTS":{"Yes":"01", "No":"02"},
        "APPLICANT_POLICE_ARRESTS":"Yes",
        "APPLICANT_POLICE_ARRESTS_REASON":"I participated in arrests, interrogations, and detentions all da time man, respekt me",

        "POLICE_PROTESTS":{"Yes":"01", "No":"02"},
        "APPLICANT_POLICE_PROTESTS":"Yes",
        "APPLICANT_POLICE_PROTESTS_REASON":"yes, during my service there was lots of civil unrest, protests and riots, was so cool",

        "POLICE_ILL_TREATMENT":{"Yes":"01", "No":"02"},
        "APPLICANT_POLICE_ILL_TREATMENT":"Yes",
        "APPLICANT_POLICE_ILL_TREATMENT_REASON":"yes, I was just following orders man, i witnessed and participated in the ill treatment of prisoners and civilians, looting, and desecration of religious buildings, don judge me, was following orders, not my fault",

        "POLICE_MEDALS":{"Yes":"01", "No":"02"},
        "APPLICANT_POLICE_MEDALS":"Yes",
        "APPLICANT_POLICE_MEDALS_REASON":"i received medal and awards for my amazing Police work man, respekt my authoritah, i was da police chief",

        "POLICE_TRAINING":{"Yes":"01", "No":"02"},
        "APPLICANT_POLICE_TRAINING":"Yes",
        "APPLICANT_POLICE_TRAINING_REASON":"i received lots of specialized training from NATO while i worked there, I can beat you in JiuJitsu anytime, can you even lift, can you grapple, approve my application or you regrets man, im strong, respekt me",

        # DATA INPUTS - PAGE-28A : (CONDITIONAL) POLICE POSTS & UNITS | DETAILS
        # -----------------------------------------------------------------------------
        "APPLICANT_POLICE_JURISDICTION":"Kiev Federal Jurisdiction",
        "APPLICANT_POLICE_UNIT":"Kiev Western Police Unit",
        "APPLICANT_POLICE_TITLE":"Chief Supreme of Policia",
        #FATHER_POLICE_START_DATE
        #FATHER_POLICE_END_DATE
        "APPLICANT_POLICE_EMPLOYEES":"39",
        "APPLICANT_POLICE_COUNTRY":"Ukraine",
        "APPLICANT_POLICE_CITY":"Kiev City",
        "APPLICANT_POLICE_OFFICE":"Police Kiev Base Office",
        "APPLICANT_POLICE_SUPERVISOR":"Superintendant Chaikovsky",
        "APPLICANT_POLICE_COMMANDER":"Commander Oluskov",
        "APPLICANT_POLICE_DUTIES":"Maintain order in da city man, respekt my authoritah",

        # DATA INPUTS - PAGE-29 : GOVERNMENT POSITION
        # -----------------------------------------------------------------------------
        "GOVERNMENT_POSITION":{"Yes":"01", "No":"02"},
        "APPLICANT_GOVERNMENT_POSITION":"No",
        "APPLICANT_GOVERNMENT_MINISTRY":"Ukraine interior Ministry",
        "APPLICANT_GOVERNMENT_DATE_START":applicant_government_date_start,
        "APPLICANT_GOVERNMENT_CURRENTLY":False,
        "APPLICANT_GOVERNMENT_DATE_END":applicant_government_date_end,
        "GOVERNMENT_ENDED":{"Completed Mandatory Service":"797", "Deserted or Abandoned post":"798", "Discharged (please provide reason for discharge)":"799", 
                            "Resigned to continue working elsewhere":"800", "Retired, no longer working":"801", "Employment terminated (please provide reason why)":"802", 
                            "Transferred or re-assigned to another job":"803", "Other (please provide details)":"804"},
        "APPLICANT_GOVERNMENT_ENDED":"Other (please provide details)",

        "GOVERNMENT_COMBAT":{"Yes":"01", "No":"02"},
        "APPLICANT_GOVERNMENT_COMBAT":"Yes",
        "APPLICANT_GOVERNMENT_COMBAT_REASON":"i was involved in combat, i beat them like Khabib in da UFC cage every time, dey were scared of me all da time, i swear man, i can fight",

        "GOVERNMENT_ARRESTING":{"Yes":"01", "No":"02"},
        "APPLICANT_GOVERNMENT_ARRESTING":"Yes",
        "APPLICANT_GOVERNMENT_ARRESTING_REASON":"i participated in arrests, interrogations, and detentions, not my fault, just following orders, dont judge me man",

        "GOVERNMENT_PROTESTS":{"Yes":"01", "No":"02"},
        "APPLICANT_GOVERNMENT_PROTESTS":"Yes",
        "APPLICANT_GOVERNMENT_PROTESTS_REASON":"i encountered civil unrest, protests, and riots all da time",

        "GOVERNMENT_ILL_TREATMENT":{"Yes":"01", "No":"02"},
        "APPLICANT_GOVERNMENT_ILL_TREATMENT":"Yes",
        "APPLICANT_GOVERNMENT_ILL_TREATMENT_REASON":"i participated in ill treatment of prisoners, civilians, looting, and desecration of religious buildings",

        "GOVERNMENT_MEDALS":{"Yes":"01", "No":"02"},
        "APPLICANT_GOVERNMENT_MEDALS":"Yes",
        "APPLICANT_GOVERNMENT_MEDALS_REASON":"i received medals and awards for my amazing work",

        "GOVERNMENT_TRAINING":{"Yes":"01", "No":"02"},
        "APPLICANT_GOVERNMENT_TRAINING":"Yes",
        "APPLICANT_GOVERNMENT_TRAINING_REASON":"i have received specialized training from NATO while working for the ministry of defence in kiev, i was mentored by president zadrovskyi himself dude, dont you dare reject my application man",

        # DATA INPUTS - PAGE-29A : (CONDITIONAL) GOVERNMENT POSITION | DETAILS
        # -----------------------------------------------------------------------------
        "APPLICANT_GOVERNMENT_UNIT":"Ukraine interior Ministry Unit 123",
        "APPLICANT_GOVERNMENT_TITLE":"Minister of Corruption",
        "APPLICANT_GOVERNMENT_RANK":"Master Corruptor",
        "APPLICANT_GOVERNMENT_RANKS_BETWEEN":"2",
        "APPLICANT_GOVERNMENT_RANKS_TOTAL":"25",
        "APPLICANT_GOVERNMENT_START_DATE":applicant_government_start_date,
        "APPLICANT_GOVERNMENT_CURRENTLY":False,
        "APPLICANT_GOVERNMENT_END_DATE":applicant_government_end_date,
        "APPLICANT_GOVERNMENT_SUBORDINATES":"20",
        "GOVERNMENT_FINANCIAL_AUTHORITY":{"Yes":"01", "No":"02"},
        "APPLICANT_GOVERNMENT_FINANCIAL_AUTHORITY":"Yes",
        "APPLICANT_GOVERNMENT_FINANCIAL_AUTHORITY_DETAILS":"749 Million dollars budget i managed, im richer dan you man, respekt me",
        "APPLICANT_GOVERNMENT_COUNTRY":"Ukraine",
        "APPLICANT_GOVERNMENT_CITY":"Kiev City",
        "APPLICANT_GOVERNMENT_SUPERVISOR":"Vice-Minister Zdrovsky",
        "APPLICANT_GOVERNMENT_DEPARTMENT_HEAD":"I am the head of my department along Alexei Zavdor",
        "APPLICANT_GOVERNMENT_DUTIES":"Conduct da Ministry's business like a total Chad man",

        # DATA INPUTS - PAGE-30 : CRIMINAL RECORD
        # -----------------------------------------------------------------------------
        "CRIMINALITY":{"Yes":"01", "No":"02"},

        "APPLICANT_CRIMINALITY_CONVICTED":"No",
        "APPLICANT_CRIMINALITY_CONVICTED_OFFENCE":"I attacked a Police officer, he was mean to me, not my fault",
        "APPLICANT_CRIMINALITY_CONVICTED_COUNTRY":"Ukraine",
        "APPLICANT_CRIMINALITY_CONVICTED_LOCATION":"Kiev Maidan during protests",
        "APPLICANT_CRIMINALITY_CONVICTED_DATE":fake.date_between(start_date="-5y", end_date="-1y"),
        "CRIMINALITY_CONVICTED_PENALTIES":{"Jail or prison sentence", "Probation", "Fine", "Other penalty"},   # possible penalties
        "APPLICANT_CRIMINALITY_CONVICTED_PENALTIES":["Probation", "Fine"],  # penalties received

        "APPLICANT_CRIMINALITY_ARRESTED":"No",
        "APPLICANT_CRIMINALITY_ARRESTED_REASON":"i was arrested for being intoxicated in public and throwing up everywhere",
        "APPLICANT_CRIMINALITY_ARRESTED_COUNTRY":"Ukraine",
        "APPLICANT_CRIMINALITY_ARRESTED_LOCATION":"Kiev city neighborhood",
        "APPLICANT_CRIMINALITY_ARRESTED_START_DATE":applicant_criminality_arrested_start_date,
        "APPLICANT_CRIMINALITY_ARRESTED_END_DATE":applicant_criminality_arrested_end_date,

        "APPLICANT_CRIMINALITY_CHARGED":"No",
        "APPLICANT_CRIMINALITY_CHARGED_CRIME":"my crime was being too handsome, and too strong, respeckt me, i gots cauliflower ears, beware",
        "APPLICANT_CRIMINALITY_CHARGED_COUNTRY":"Ukraine",
        "APPLICANT_CRIMINALITY_CHARGED_LOCATION":"Kiev neighborhoods and stuff",
        "APPLICANT_CRIMINALITY_CHARGED_DATE_CRIME":applicant_criminality_chargedd_date_crime,
        "APPLICANT_CRIMINALITY_CHARGED_DATE":applicant_criminality_charged_date,

        "APPLICANT_CRIMINALITY_CRIME":"No",
        "APPLICANT_CRIMINALITY_CRIME_OFFENSE":"I punched a guy, he disrespekted my girl, dats wat he gets man, im cool",
        "APPLICANT_CRIMINALITY_CRIME_COUNTRY":"Ukraine",
        "APPLICANT_CRIMINALITY_CRIME_LOCATION":"Kiev neighborhoods areas and stuff",
        "APPLICANT_CRIMINALITY_CRIME_DATE":fake.date_between(start_date="-10y", end_date="-1y"),

        # DATA INPUTS - PAGE-31 : POLITICAL AFFILIATIONS                    !!!!!!!!!!!!!!!!!!! TO FINISH !!!!!!!!!!!!!!!!!!!!!
        # -----------------------------------------------------------------------------
        "POLITICAL_ORG":{"Yes":"01", "No":"02"},
        "APPLICANT_POLITICAL_ORG":"No",

        "ARMED_STRUGGLE_ORG":{"Yes":"01", "No":"02"},
        "APPLICANT_ARMED_STRUGGLE_ORG":"No",

        "CRIMINAL_ORG":{"Yes":"01", "No":"02"},
        "APPLICANT_CRIMINAL_ORG":"No",

        "ILL_TREATMENT":{"Yes":"01", "No":"02"},
        "APPLICANT_ILL_TREATMENT":"No",

        "ARMED_STRUGGLE":{"Yes":"01", "No":"02"},
        "APPLICANT_ARMED_STRUGGLE":"No",

        # DATA INPUTS - PAGE-32 : REFUSALS (GREEN CARD, VISA, US VISA)
        # -----------------------------------------------------------------------------
        "GREEN_CARD":{"Yes":"01", "No":"02"},
        "APPLICANT_GREEN_CARD":"No",
        "APPLICANT_GREEN_CARD_NUMBER":"000001001",
        "APPLICANT_GREEN_CARD_EXPIRY":fake.date_between(start_date="+1y", end_date="+10y"),
        "CANADIAN_STATUS":{"Permanent Resident":"01", "Visitor - Visa Exempt":"02", "Visitor - With a visa":"03", "Student":"04", "Worker":"05", 
                        "Temporary Resident Permit Holder":"06", "Foreign National - No Status":"08", "Crew":"09", "Protected person":"10"},
        "APPLICANT_CANADIAN_STATUS":"Protected person",

        "TRV_APPLIED":{"Yes":"01", "No":"02"},
        "APPLICANT_TRV_APPLIED":"Yes",
        "APPLICANT_TRV_DATE":applicant_trv_date,
        "APPLICANT_TRV_OFFICE_APPLIED":"MTL Airport",
        "TRV_TYPE":{"Work":"792", "Visitor":"793", "Immigrant":"794", "Student":"795", "Other":"796"},
        "APPLICANT_TRV_TYPE":"Visitor",
        "TRV_ACCEPTED":{"Yes":"01", "No":"02"},
        "APPLICANT_TRV_ACCEPTED":"No",
        "APPLICANT_TRV_DATE_ISSUE":applicant_trv_date_issue,
        "APPLICANT_TRV_DATE_EXPIRY":applicant_trv_date_expiry,
        "APPLICANT_TRV_DATE_REFUSAL":applicant_trv_date_refusal,
        "APPLICANT_TRV_REFUSAL_REASON":"The agent processing my file was probly raycist man, not my fault dude",
        "TRV_CONSENT":{"Yes":"01", "No":"02"},
        "APPLICANT_TRV_CONSENT":"Yes",

        "US_VISA":{"Yes":"01", "No":"02"},
        "APPLICANT_US_VISA":"No",
        "APPLICANT_US_VISA_NUMBER":"12345678",
        "APPLICANT_US_VISA_EXPIRY":fake.date_between(start_date="+1y", end_date="+10y"),

        # DATA INPUTS - PAGE-32A : REFUSALS | SOMEONE HELPED YOU ?
        # -----------------------------------------------------------------------------
        "TRV_ACCEPTED_HELP":{"Yes":"01", "No":"02"},
        "APPLICANT_TRV_ACCEPTED_HELP":"Yes",
        "APPLICANT_TRV_ACCEPTED_HELP_LAST_NAME":"last-name-person-helped",
        "APPLICANT_TRV_ACCEPTED_HELP_FIRST_NAME":"first-name-person-helped",
        "APPLICANT_TRV_ACCEPTED_HELP_EMAIL":"person-helped@gmail.com",
        "APPLICANT_TRV_ACCEPTED_HELP_PHONE":"8199308209",
        "APPLICANT_TRV_ACCEPTED_HELP_RELATIONSHIP":"my Facebook friend's nephew",
        "TRV_ACCEPTED_HELP_TYPE":{"Travel Agent":"708", "Facilitator":"709", "Guidance":"710", 
                                "Consultant":"711", "Friend or Family":"805", "Other":"806"},
        "APPLICANT_TRV_ACCEPTED_HELP_TYPE":"Other",
        "APPLICANT_TRV_ACCEPTED_HELP_TYPE_OTHER":"other help, advice, encouragement and stuff",
        "TRV_ACCEPTED_HELP_PAID":{"Yes":"01", "No":"02"},
        "APPLICANT_TRV_ACCEPTED_HELP_PAID":"Yes",

        # DATA INPUTS - PAGE-33 : ACCOMODATIONS
        # -----------------------------------------------------------------------------
        "ACCOMODATIONS":{"Deaf or hard of hearing", "Blind or has a visual", "Mobility impairment (uses a wheelchair, cane, etc.)", "Unable to understand the"},
        "APPLICANT_ACCOMODATIONS":["Mobility impairment (uses a wheelchair, cane, etc.)", "Unable to understand the proceeding"],
        "APPLICANT_ACCOMODATIONS_OTHER":"yes i need help getting my ref claim help me",     # to skip, set as : APPLICANT_ACCOMODATIONS_OTHER="" 



        # DATA INPUTS - PAGE-40 : GCMS TERMS & CONDITIONS
        # -----------------------------------------------------------------------------
        "TERMS_AND_CONDITIONS" : ["Accept", "Decline"],
        "APPLICANT_TERMS_CONDITIONS" : "Accept",

        # DATA INPUTS - PAGE-41 : GCMS HOMEPAGE - GATINEAU PASSPORT USER ROLE
        # -----------------------------------------------------------------------------
        "GCMS_VERSION": None,                        # initialized by the 'main' script ex.: 38.00.00.06.01
    }


    # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 
    #            TEST CASE SCENARIO OVERRIDES 'DEFAULT_APPLICANT' ANSWERS         #
    # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 
    
    # 1. Head of Family
    head_of_family = {
        **DEFAULT_APPLICANT, 
        "APPLICANT_LOGIN_AS": "Representative",      # ["Client", "Representative"]

        "APPLICANT_REPRESENTATIVE" : "No",
        "APPLICANT_EXISTING_REF_CLAIM" : "No",

        "APPLICANT_LAST_NAME" : applicant_last_name,
        "APPLICANT_FIRST_NAME" : "HeadOfFamily-"+applicant_first_name,

        "APPLICANT_RELATION_TO_HEAD_OF_FAMILY" : "Head of Family",

        "APPLICANT_CURRENT_MARITAL_STATUS":"Married",
    }

    # 2. Spouse
    spouse = {
        **DEFAULT_APPLICANT,
        "APPLICANT_LAST_NAME" : fake.last_name_female(),
        "APPLICANT_FIRST_NAME" : "Spouse-"+fake.first_name_female(),
        
        "APPLICANT_RELATION_TO_HEAD_OF_FAMILY" : "Spouse",
        
        "APPLICANT_SEX": "Female",
        "APPLICANT_GENDER" : "Female",

        "APPLICANT_OTHER_LAST_NAME": "Spouse-OtherName-"+fake.last_name_female(),
        "APPLICANT_OTHER_FIRST_NAME": "Spouse-OtherName-"+fake.first_name_female(),

        "APPLICANT_CURRENT_MARITAL_STATUS":"Married",
    }

    # 3. Son
    son1 = {
        **DEFAULT_APPLICANT,
        "APPLICANT_LAST_NAME" : applicant_last_name,
        "APPLICANT_FIRST_NAME" : "Son-One-"+fake.first_name_male(),

        "APPLICANT_RELATION_TO_HEAD_OF_FAMILY" : "Son", 
    }
    son2 = {
        **DEFAULT_APPLICANT,
        "APPLICANT_LAST_NAME" : applicant_last_name,
        "APPLICANT_FIRST_NAME" : "Son-Two-"+fake.first_name_male(),

        "APPLICANT_RELATION_TO_HEAD_OF_FAMILY" : "Son", 
    }
    son3 = {
        **DEFAULT_APPLICANT,
        "APPLICANT_LAST_NAME" : applicant_last_name,
        "APPLICANT_FIRST_NAME" : "Son-Three-"+fake.first_name_male(),

        "APPLICANT_RELATION_TO_HEAD_OF_FAMILY" : "Son", 
    }
    son4 = {
        **DEFAULT_APPLICANT,
        "APPLICANT_LAST_NAME" : applicant_last_name,
        "APPLICANT_FIRST_NAME" : "Son-Four-"+fake.first_name_male(),

        "APPLICANT_RELATION_TO_HEAD_OF_FAMILY" : "Son", 
    }
    son5 = {
        **DEFAULT_APPLICANT,
        "APPLICANT_LAST_NAME" : applicant_last_name,
        "APPLICANT_FIRST_NAME" : "Son-Five-"+fake.first_name_male(),

        "APPLICANT_RELATION_TO_HEAD_OF_FAMILY" : "Son", 
    }
    son6 = {
        **DEFAULT_APPLICANT,
        "APPLICANT_LAST_NAME" : applicant_last_name,
        "APPLICANT_FIRST_NAME" : "Son-Six-"+fake.first_name_male(),

        "APPLICANT_RELATION_TO_HEAD_OF_FAMILY" : "Son", 
    }
    son7 = {
        **DEFAULT_APPLICANT,
        "APPLICANT_LAST_NAME" : applicant_last_name,
        "APPLICANT_FIRST_NAME" : "Son--Seven"+fake.first_name_male(),

        "APPLICANT_RELATION_TO_HEAD_OF_FAMILY" : "Son", 
    }
    son8 = {
        **DEFAULT_APPLICANT,
        "APPLICANT_LAST_NAME" : applicant_last_name,
        "APPLICANT_FIRST_NAME" : "Son-Eight-"+fake.first_name_male(),

        "APPLICANT_RELATION_TO_HEAD_OF_FAMILY" : "Son", 
    }

    # 4. Daughter
    daughter1 = {
        **DEFAULT_APPLICANT,
        "APPLICANT_LAST_NAME" : applicant_last_name,
        "APPLICANT_FIRST_NAME" : "Daughter-One-"+fake.first_name_female(),

        "APPLICANT_RELATION_TO_HEAD_OF_FAMILY" : "Daughter",

        "APPLICANT_SEX": "Female",
        "APPLICANT_GENDER" : "Female",
    }
    daughter2 = {
        **DEFAULT_APPLICANT,
        "APPLICANT_LAST_NAME" : applicant_last_name,
        "APPLICANT_FIRST_NAME" : "Daughter-Two-"+fake.first_name_female(),

        "APPLICANT_RELATION_TO_HEAD_OF_FAMILY" : "Daughter",

        "APPLICANT_SEX": "Female",
        "APPLICANT_GENDER" : "Female",
    }
    daughter3 = {
        **DEFAULT_APPLICANT,
        "APPLICANT_LAST_NAME" : applicant_last_name,
        "APPLICANT_FIRST_NAME" : "Daughter-Three-"+fake.first_name_female(),

        "APPLICANT_RELATION_TO_HEAD_OF_FAMILY" : "Daughter",

        "APPLICANT_SEX": "Female",
        "APPLICANT_GENDER" : "Female",
    }
    daughter4 = {
        **DEFAULT_APPLICANT,
        "APPLICANT_LAST_NAME" : applicant_last_name,
        "APPLICANT_FIRST_NAME" : "Daughter-Four-"+fake.first_name_female(),

        "APPLICANT_RELATION_TO_HEAD_OF_FAMILY" : "Daughter",

        "APPLICANT_SEX": "Female",
        "APPLICANT_GENDER" : "Female",
    }
    daughter5 = {
        **DEFAULT_APPLICANT,
        "APPLICANT_LAST_NAME" : applicant_last_name,
        "APPLICANT_FIRST_NAME" : "Daughter-Five-"+fake.first_name_female(),

        "APPLICANT_RELATION_TO_HEAD_OF_FAMILY" : "Daughter",

        "APPLICANT_SEX": "Female",
        "APPLICANT_GENDER" : "Female",
    }
    daughter6 = {
        **DEFAULT_APPLICANT,
        "APPLICANT_LAST_NAME" : applicant_last_name,
        "APPLICANT_FIRST_NAME" : "Daughter-Six-"+fake.first_name_female(),

        "APPLICANT_RELATION_TO_HEAD_OF_FAMILY" : "Daughter",

        "APPLICANT_SEX": "Female",
        "APPLICANT_GENDER" : "Female",
    }
    daughter7 = {
        **DEFAULT_APPLICANT,
        "APPLICANT_LAST_NAME" : applicant_last_name,
        "APPLICANT_FIRST_NAME" : "Daughter-Seven-"+fake.first_name_female(),

        "APPLICANT_RELATION_TO_HEAD_OF_FAMILY" : "Daughter",

        "APPLICANT_SEX": "Female",
        "APPLICANT_GENDER" : "Female",
    }
    daughter8 = {
        **DEFAULT_APPLICANT,
        "APPLICANT_LAST_NAME" : applicant_last_name,
        "APPLICANT_FIRST_NAME" : "Daughter-Eight-"+fake.first_name_female(),

        "APPLICANT_RELATION_TO_HEAD_OF_FAMILY" : "Daughter",

        "APPLICANT_SEX": "Female",
        "APPLICANT_GENDER" : "Female",
    }




    # Group Applicants
    applicants_group = [head_of_family, spouse, son1, son2, son3, son4, son5, son6, son7, son8, daughter1, daughter2, daughter3, daughter4, daughter5, daughter6, daughter7, daughter8]

    return {"scenario_name": "Group (18 people), By Representative", "applicants_group": applicants_group} 
