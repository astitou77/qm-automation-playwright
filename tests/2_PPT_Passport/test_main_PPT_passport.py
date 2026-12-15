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
from regression.get_ppt_scenario1_data import get_ppt_scenario1_data

# QM-MAN : Import NEW FEATURE scenarios
# -------------------------------------
#from releases.release_39.get_scenario1_data import get_scenario1_feature_data


# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 
#                                  SCENARIOS                                  #
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 

SCENARIO_CONFIGS = [
    # (data_loader, repeat_count, base_id)
    (
        get_ppt_scenario1_data,
        1,
        1264185,
        "2 PPT GCMS > Regression-1 : PPT Regular Passport - Adult",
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
def test_main_ppt(page, env, step_logger, request, scenario, run_index):

    if(env.get("LANGUAGE") == "FR"):
        pytest.skip(f"Skipping test : Feature not supported in {env.get("LANGUAGE")}")
        #test_main_ppt_fr(page, env, step_logger, request, scenario)
        
    if(env.get("LANGUAGE") == "ENG"):
        #pytest.skip(f"Skipping test : Feature not supported in {env.get("LANGUAGE")}")
        main_ppt_eng(page, env, step_logger, request, scenario)


# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 
#                            TEST STEPS IN ENGLISH                            #
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 

def main_ppt_eng(page, env, step_logger, request, scenario):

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
        
        # PAGE-1 : GCMS LOGIN - GATINEAU PASSPORT USER ROLE
        # -----------------------------------------------------------------------------
        page.goto(env.get("GCMS_URL_ENG"))
        page.get_by_role("textbox", name="User ID").click()
        page.get_by_role("textbox", name="User ID").fill(env.get("GCMS_USER_Passport_User_Role_Gatineau"))
        page.get_by_role("textbox", name="Password").click()
        page.get_by_role("textbox", name="Password").fill(env.get("GCMS_PASSWORD"))

        # page.pause()
        expect(page.get_by_role("strong")).to_contain_text("Immigration, Refugees and Citizenship Canada")


        step_logger(
            title="Page-2 : TERMS & CONDITIONS",
            locator=page.get_by_role("strong"),
            expect="Adnane owns Immigration, Refugees and Citizenship Canada, its his Private Property ;))))",
            image_path="2 GCMS Terms & Conditions",
            page=page,
        )

        #step_logger( title="Page-1 : GCMS LOGIN AS GATINEAU PASSPORT USER ROLE", expect="Something", actual="This thing", image_path="1 GCMS Login", page=page,)

        page.get_by_role("link", name="Login", exact=True).click()


        # PAGE-2 : GCMS TERMS & CONDITIONS
        # -----------------------------------------------------------------------------
        expect(page.get_by_role("heading")).to_contain_text("Term and Conditions")

        step_logger( title="Page-2 : TERMS & CONDITIONS", expect="Something", actual="This thing", image_path="2 GCMS Terms & Conditions", page=page,)
        
        page.get_by_role("button", name=f"{applicant["APPLICANT_TERMS_CONDITIONS"]}").click()

        # If conditions are declined, exit the test case
        if applicant["APPLICANT_TERMS_CONDITIONS"] == "Decline":
            return


        # PAGE-3 : GCMS HOMEPAGE - GATINEAU PASSPORT USER ROLE
        # -----------------------------------------------------------------------------
        # don't go too fast
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(1000)

        step_logger( title="Page-3 : GCMS HOMEPAGE", expect="Something", actual="This thing", image_path="3 GCMS Homepage", page=page,)

        # Confirm GCMS welcome message is for 'Gatineau Passport User'
        expect(page.locator("#s_4_l_salutation")).to_contain_text("Passport User Role")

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
        applicant["GCMS_VERSION"] = version_text.split("Version:")[-1].strip()
        #applicant["GCMS_VERSION"] = re.search(r'Version:\s*([\d.]+)', version_text)
        page1.close()


        # PAGE-4 : GCMS PPT VIEW > NEW
        # -----------------------------------------------------------------------------
        # Open PPT View
        page.get_by_role("link", name="PPT", exact=True).click()

        # Open PPT Second Level View
        page.get_by_role("navigation", name="Second Level View Bar").get_by_role("link", name="PPT").click()

        # Start a New PPT Application
        page.get_by_role("button", name="My Primary Office Applications List:New").click()
        
        # Subcategory = Adult
        page.locator("#s_2_1_5_0_icon").click()
        page.get_by_role("main", name="Application Clients & Parties").get_by_text(applicant["APPLICANT_SUBCATEGORY"]).click()
        
        # Rec'd Via = In-Person
        page.locator("#s_2_1_35_0_icon").click()
        #page.pause()
        #page.get_by_role("main", name="Rec'd Via").get_by_text("In-Person").click()
        page.get_by_role("main", name="Application Clients & Parties").get_by_text(applicant["APPLICANT_APP_RECEIVED_VIA"]).click()

        # Date required = 3weeks (21days) from today
        page.get_by_label("Date Required").click()
        page.get_by_label("Date Required").fill(applicant["APPLICANT_DATE_REQUIRED"])  # "2026/12/25" 
        page.get_by_label("Date Required").press("Tab")

        # Save record
        page.get_by_role("button", name="PPT Form: Menu").click()
        page.get_by_role("menuitem", name="Save Record [Ctrl+S]").click()

        # wait for the app 
        page.wait_for_timeout(2500)

        # TODO : Refresh the page if the App# is still None ?

        applicant["APPLICANT_PRIMARY_OFFICE"] = page.get_by_label("Primary Office").input_value()
        print("Primary Office: ", applicant["APPLICANT_PRIMARY_OFFICE"] )

        applicant["APPLICANT_APPLICATION_NUMBER"] = page.get_by_label("App #").input_value()
        print("App#: ", applicant["APPLICANT_APPLICATION_NUMBER"] )
        
        applicant["APPLICANT_APPLICATION_STATUS"] = page.locator("input[aria-label='App Status']").input_value()        # <--- works in STG....
        #applicant["APPLICANT_APPLICATION_STATUS"] = page.get_by_role("combobox", name="App Status").input_value()
        #applicant["APPLICANT_APPLICATION_STATUS"] = page.get_by_label("App Status").input_value()
        #applicant["APPLICANT_APPLICATION_STATUS"] = page.locator('input[rn="CICApplicationStatus"]').input_value()     # <--- works in STE-B....
        print("App Status: ", applicant["APPLICANT_APPLICATION_STATUS"] )

        applicant["APPLICANT_COST_RECOVERY"] = page.get_by_label("Cost Recovery").input_value()
        print("Cost Recovery: ", applicant["APPLICANT_COST_RECOVERY"] )


        # PAGE-5 : LINK APPLICATION TO A CLIENT
        # -----------------------------------------------------------------------------
        # Under PPT > PPT > Clients & Parties > New Client
        page.get_by_role("button", name="Person List:New").click()

        # Create a New Client
        page.get_by_role("dialog", name="Person").get_by_label("Person List:New").click()

        # Client/Party = PA
        page.locator("#s_3_2_21_0_icon").click()            
        page.get_by_role("main", name="Application Clients & Parties").get_by_text("PA", exact=True).click()

        # Save record
        page.get_by_role("button", name="Person List: Menu").click()
        page.get_by_role("menuitem", name="Save Record [Ctrl+S]").click()
        
        # Open 'Name' box
        page.locator("[id=\"1_s_3_l_CIC_AppAssoc_Person_Full_Name\"]").click()
        #page.get_by_role("gridcell", name="Name Press F2 for Selection").click()
        page.locator("#s_3_2_18_0_icon").click()

        # in the 'Name' Box click on 'New'
        page.get_by_role("button", name="Name List:New").click()
        
        # Last Name
        page.get_by_role("region", name="Name List").get_by_role("textbox", name="Family Name").fill(applicant["APPLICANT_LAST_NAME"])
        #page.get_by_role("row", name="Family Name   Combobox Field").click()
        #page.locator("[id=\"1_s_5_l_CIC_Family_Name\"]").click()
        #page.locator("[id=\"1_s_5_l_CIC_Family_Name\"]").fill(applicant["APPLICANT_LAST_NAME"])
        
        # First Name
        page.locator("[id=\"1_s_5_l_CIC_Given_Name\"]").click()
        page.locator("[id=\"1_s_5_l_CIC_Given_Name\"]").locator("input").fill(applicant["APPLICANT_FIRST_NAME"])
        # Gender
        page.locator("[id=\"1_s_5_l_CIC_Gender\"]").click()
        page.locator("[id=\"s_5_2_31_0_icon\"]").click()
        page.get_by_role("listitem").get_by_text(f"{applicant["APPLICANT_GENDER"]}", exact=True).click()
        # DOB
        page.locator("[id=\"1_s_5_l_CIC_Birth_Date\"]").click()
        page.locator("[id=\"1_s_5_l_CIC_Birth_Date\"]").locator("input").fill(applicant["APPLICANT_DOB"])
        # Country of Birth
        page.locator("[id=\"1_s_5_l_CIC_Country_of_Birth\"]").click()
        page.locator("[id=\"1_s_5_l_CIC_Country_of_Birth\"]").locator("input").fill(applicant["APPLICANT_COB"])
        # Place of Birth 
        page.locator("[id=\"1_s_5_l_CIC_Place_of_Birth\"]").click()
        page.locator("[id=\"1_s_5_l_CIC_Place_of_Birth\"]").locator("input").fill(applicant["APPLICANT_PLACE_OF_BIRTH"])
        # Click OK
        page.get_by_role("button", name="Name List:OK").click()

        # Save PPT > Clients & Parties > 'Person' new record
        page.get_by_role("button", name="Person List: Menu").click()
        page.get_by_role("menuitem", name="Save Record [Ctrl+S]").click()


        ######################
        # REMOVE ?
        ######################
        # re-query the App#
        page.get_by_role("navigation", name="First Level View Bar").get_by_role("link", name="PPT", exact=True).click()
        page.get_by_role("button", name="All Applications List:Query").click()
        page.get_by_role("region", name="All Applications List").get_by_role("textbox", name="App #").fill(applicant["APPLICANT_APPLICATION_NUMBER"])
        page.get_by_role("button", name="All Applications List:Go").click()
        # click away, then on the 
        page.get_by_role("gridcell", name="Combobox Field", description="Prospective").click()
        page.get_by_role("link", name=f"{applicant["APPLICANT_APPLICATION_NUMBER"]}").click()

        ######################
        # REMOVE ?
        ######################

 
        # PAGE-6 : PPT > UPLOAD DOCS : BIRTH CERTIFICATE + PHOTOS
        # -----------------------------------------------------------------------------
        # Click 'Upload Docs'
        with page.expect_popup() as page1_info:
            page.get_by_role("button", name="PPT Form:Upload Docs").click()
        page1 = page1_info.value
        
        # 1. Wait for initial page scripts & Dynamsoft initialization to settle
        page1.wait_for_load_state("networkidle")

        # Close the 'Update Dynamsoft' pop-up if it shows 
        #page1.locator(".dynamsoft-dialog-close").add_locator_handler(dynamsoft_close, lambda: dynamsoft_close.click())

        # Define the locator first
        dynamsoft_close = page1.locator(".dynamsoft-dialog-close")
        # Register the handler on the PAGE (page1), NOT on the locator
        page1.add_locator_handler(dynamsoft_close, lambda: dynamsoft_close.click())


        # PAGE-6A : PPT > UPLOAD DOCS : BIRTH CERTIFICATE
        # -----------------------------------------------------------------------------
        # Correspondence Type = 'PPT DEC'
        page1.get_by_label("Correspondence Type").select_option(applicant["CORRESPONDENCE_TYPE"][applicant["APPLICANT_CORRESPONDENCE_TYPE"]])
        page1.wait_for_load_state("networkidle")
        # Correspondence Item = 'Birth registration/certificate'    
        page1.locator("#ctl00_ContentPlaceHolder1_cboCorrespondenceItem_Input").click()
        page1.get_by_role("option", name=f"{applicant["APPLICATION_CORRESPONDENCE_ITEM"]}").click()
        page1.wait_for_load_state("networkidle")
        # Received Via = 'Delivered in Person'
        page1.get_by_label("Received Via").select_option(applicant["RECEIVED_VIA"][applicant["APPLICANT_DOC_RECEIVED_VIA"]])
        page1.wait_for_load_state("networkidle")
        # Document Number = 31797561
        doc_number = page1.get_by_role("textbox", name="Document Number")
        doc_number.wait_for(state="visible")
        doc_number.fill(str(applicant["APPLICANT_DOCUMENT_NUMBER"]))
        # Country of Issue = CAN (Canada)
        page1.get_by_label("Country Of Issue").select_option(applicant["COUNTRY_OF_ISSUE"][applicant["APPLICANT_COUNTRY_OF_ISSUE"]])
        # Province of issue = ON
        page1.get_by_label("Province Of Issue").select_option(applicant["PROVINCE_OF_ISSUE"][applicant["APPLICANT_PROVINCE_OF_ISSUE"]])
        # Birth Certificate - Issue Date
        page1.locator("#ctl00_ContentPlaceHolder1_IssueDate_dateInput").click()
        page1.locator("#ctl00_ContentPlaceHolder1_IssueDate_dateInput").fill(applicant["APPLICANT_DOC_ISSUE_DATE"])
        # Birth Certificate - Expiry Date
        page1.locator("#ctl00_ContentPlaceHolder1_ExpiryDate_dateInput").click()
        page1.locator("#ctl00_ContentPlaceHolder1_ExpiryDate_dateInput").fill(applicant["APPLICANT_DOC_EXPIRY_DATE"])


        # 1. Click the Upload button
        page1.get_by_role("link", name="Upload one or more images").click()
        # 2. Target the currently visible "Upload Images" RadWindow and its iframe
        upload_dialog = page1.locator(".RadWindow:visible").filter(has_text="Upload Images").last
        expect(upload_dialog).to_be_visible(timeout=15000)
        upload_frame = upload_dialog.frame_locator("iframe")
        #           select_btn = upload_frame.locator(".ruButton, input[type='button']").first
        #           expect(select_btn).to_be_visible(timeout=15000)
        # 3. Wait for the visible Telerik "Select" button AND confirm AsyncUpload1 JS is initialized
        upload_frame.locator("#AsyncUpload1file0").wait_for(state="attached", timeout=15000)
        upload_frame.locator("body").evaluate("""
            () => new Promise(resolve => {
                const check = () => {
                    const uploader = window.$find ? window.$find("AsyncUpload1") : null;
                    if (uploader && uploader._selectedFilesCount !== undefined) {
                        setTimeout(() => resolve(true), 250);
                    } else {
                        setTimeout(check, 50);
                    }
                };
                check();
            })
        """)
        # 4. Set the file directly on the input (does NOT scroll the page) and ensure Telerik registers it
        file_input = upload_frame.locator("#AsyncUpload1file0")
        file_input.set_input_files("tests/2_PPT_Passport/regression/BirthCertificate.txt")
        # 5. Wait for the parent page confirmation label
        expect(page1.locator("#ContentPlaceHolder1_LblUploadDocument")).to_contain_text("Uploaded document to associate to client:", timeout=20000)

        # Helper function to wait until ASP.NET AJAX (Sys.WebForms.PageRequestManager) finishes any active postback
        def wait_for_aspnet_ajax(page):
            page.evaluate("""
                () => new Promise(resolve => {
                    const check = () => {
                        const prm = window.Sys?.WebForms?.PageRequestManager?.getInstance();
                        if (!prm || !prm.get_isInAsyncPostBack()) {
                            resolve(true);
                        } else {
                            setTimeout(check, 50);
                        }
                    };
                    check();
                })
            """)
        # 5. Confirm Telerik uploaded it and wait for the parent page label + AJAX postback to finish
        expect(page1.locator("#ContentPlaceHolder1_LblUploadDocument")).to_contain_text("Uploaded document to associate to client:", timeout=20000)
        wait_for_aspnet_ajax(page1)

        # 1. Wait for the Upload modal to close completely
        expect(page1.locator(".RadWindow:visible").filter(has_text="Upload Images")).to_be_hidden(timeout=15000)

        # 2. Wait until Telerik's RadGrid JS object is fully initialized on the page
        page1.evaluate("""
            () => new Promise(resolve => {
                const check = () => {
                    const grid = window.$find ? window.$find("ctl00_ContentPlaceHolder1_grdClientsDocMode") : null;
                    if (grid && grid.get_masterTableView()) {
                        resolve(true);
                    } else {
                        setTimeout(check, 50);
                    }
                };
                check();
            })
        """)

        # 3. Click the checkbox and confirm Telerik's JS registered the row selection ('rgSelectedRow')
        client_checkbox = page1.locator("#ctl00_ContentPlaceHolder1_grdClientsDocMode_ctl00_ctl04_ClientSelectColumnSelectCheckBox")
        client_row = page1.locator("#ctl00_ContentPlaceHolder1_grdClientsDocMode_ctl00__0")

        client_checkbox.click()

        # If Telerik's JS still missed the first click due to a background rebind, select via Telerik's own API
        if "rgSelectedRow" not in (client_row.get_attribute("class") or ""):
            page1.evaluate("""
                () => {
                    const grid = window.$find("ctl00_ContentPlaceHolder1_grdClientsDocMode");
                    const master = grid.get_masterTableView();
                    master.selectItem(master.get_dataItems()[0].get_element(), true);
                }
            """)

        # 4. Guarantee Telerik officially recorded the selection before clicking Add Document
        expect(client_row).to_have_class(re.compile(r"rgSelectedRow"), timeout=5000)
        expect(client_checkbox).to_be_checked()

        page1.get_by_role("button", name="Add Document").click()

        # 2. Wait for any Telerik RadAjaxLoadingPanel overlay to disappear
        expect(page1.locator(".RadAjax:visible, .raDiv:visible")).to_have_count(0, timeout=15000)




        # 1. Target "Send To GCMS" by exact text (matches <span>, <div>, <a>, or <input>)
        send_btn = page1.get_by_text("Send To GCMS", exact=True)
        expect(send_btn).to_be_visible(timeout=15000)
        send_btn.click()

        # 2. Wait for any Telerik AJAX loading spinner to finish, then assert the success icon directly
        # Increase timeout on expect() instead of using wait_for_timeout(4000)
        expect(page1.locator("#Loading, .raDiv:visible")).to_be_hidden(timeout=30000)
        expect(page1.get_by_role("img", name="Documents uploaded")).to_be_visible(timeout=30000)


        # PAGE-6B : PPT > UPLOAD DOCS : PASSPORT PHOTOS
        # -----------------------------------------------------------------------------
        # Start Upload of Passport Photos
        page1.get_by_role("link", name="Load Passport Photo to GCMS").click()

        # 2. Wait for any Telerik RadAjaxLoadingPanel overlay to disappear
        expect(page1.locator(".RadAjax:visible, .raDiv:visible")).to_have_count(0, timeout=15000)

        # upload images
        #page1.get_by_role("link", name="Upload one or more images").click()

        # 2. Target the currently visible "Upload Images" RadWindow and its iframe
        #upload_dialog2 = page1.locator(".RadWindow:visible").filter(has_text="Upload Images").last
        #expect(upload_dialog2).to_be_visible(timeout=15000)


        upload_btn = page1.get_by_role("link", name="Upload one or more images")
        upload_dialog2 = page1.locator(".RadWindow:visible").filter(has_text="Upload Images").last

        dialog_opened = False

        for page_attempt in range(2):  # Try current page first; reload once if completely stuck
            # Wait for Telerik AJAX / Loading indicator to finish before clicking
            expect(page1.locator("#Loading, .raDiv:visible")).to_be_hidden(timeout=15000)
            expect(upload_btn).to_be_visible(timeout=15000)

            # Try clicking the Upload button up to 3 times in case the first click happened before JS bound
            for click_attempt in range(3):
                upload_btn.click()
                try:
                    expect(upload_dialog2).to_be_visible(timeout=5000)
                    dialog_opened = True
                    break
                except AssertionError:
                    page1.wait_for_timeout(500)

            if dialog_opened:
                break

            # If 3 clicks failed to open the RadWindow, refresh the browser and retry
            if page_attempt == 0:
                page1.reload(wait_until="networkidle")

        # Final assertion so the test still fails cleanly if both attempts failed
        expect(upload_dialog2).to_be_visible(timeout=5000)



        upload_frame = upload_dialog2.frame_locator("iframe")
        #           select_btn = upload_frame.locator(".ruButton, input[type='button']").first
        #           expect(select_btn).to_be_visible(timeout=15000)
        # 3. Wait for the visible Telerik "Select" button AND confirm AsyncUpload1 JS is initialized
        upload_frame.locator("#AsyncUpload1file0").wait_for(state="attached", timeout=15000)
        upload_frame.locator("body").evaluate("""
            () => new Promise(resolve => {
                const check = () => {
                    const uploader = window.$find ? window.$find("AsyncUpload1") : null;
                    if (uploader && uploader._selectedFilesCount !== undefined) {
                        setTimeout(() => resolve(true), 250);
                    } else {
                        setTimeout(check, 50);
                    }
                };
                check();
            })
        """)




        # 4. Set the file directly on the input (does NOT scroll the page) and ensure Telerik registers it
        file_input2 = upload_frame.locator("#AsyncUpload1file0")
        file_input2.set_input_files("tests/2_PPT_Passport/regression/image0002.jpg")

        # ------------------------------------------------------


        # 1. Confirm the Upload modal closed and any AJAX postback finished
        expect(page1.locator(".RadWindow:visible").filter(has_text="Upload Images")).to_be_hidden(timeout=15000)
        expect(page1.locator(".raDiv:visible")).to_have_count(0, timeout=15000)

        # Confirm the WebImageViewer container is visible and sized on the page
        viewer = page1.locator("#ContentPlaceHolder1_WebImageViewer1")
        expect(viewer).to_be_visible(timeout=15000)

        # 2. Click 'Show Selection Rectangle' and ensure the selection box actually appears
        # (Retries if the Dynamsoft popup closed mid-click and swallowed the toolbar toggle)
        select_rect_btn = page1.get_by_role("link", name="Show Selection Rectangle")
        ov_frame = page1.frame_locator("#ContentPlaceHolder1_WebImageViewer1_ov")
        visible_handles = ov_frame.locator("div[style*='resize']:visible, div:nth-child(17):visible")

        for _ in range(3):
            expect(select_rect_btn).to_be_enabled(timeout=10000)
            select_rect_btn.click()
            try:
                expect(visible_handles.first).to_be_visible(timeout=3000)
                break
            except AssertionError:
                pass



        # 3. Wait for the viewer's Loading spinner/postback to completely settle
        expect(page1.locator("#Loading, .raDiv:visible")).to_be_hidden(timeout=10000)

        handle = ov_frame.locator("div[style*='se-resize']:visible, div[style*='nwse-resize']:visible, div:nth-child(17):visible").last
        expect(handle).to_be_visible(timeout=5000)

        # Ensure the iframe and handle are hovered/focused and layout has settled
        handle.hover()
        page1.wait_for_timeout(300)

        # Re-read bounding_box AFTER hover/settle so coordinates are final
        handle_box = handle.bounding_box()
        assert handle_box is not None, "Selection handle bounding box not found"

        start_x = handle_box["x"] + handle_box["width"] / 2
        start_y = handle_box["y"] + handle_box["height"] / 2

        # Perform the drag with steps so Atalasoft's mousemove listeners track the resize
        page1.mouse.move(start_x, start_y)
        page1.mouse.down()
        page1.mouse.move(start_x + 240, start_y + 330, steps=20)
        page1.mouse.up()

        # 4. Verify the handle actually moved; if Atalasoft missed the first mousedown, retry once
        new_box = handle.bounding_box()
        if new_box and abs(new_box["x"] - handle_box["x"]) < 50:
            handle.hover()
            page1.mouse.down()
            page1.mouse.move(start_x + 240, start_y + 330, steps=20)
            page1.mouse.up()

        # 4. Click 'Crop' and confirm a new cropped thumbnail preview is added
        # Count existing thumbnails before cropping so we can assert +1 thumbnail appears
        thumbs = page1.locator("#ContentPlaceHolder1_WebThumbnailViewer1 img, [id*='WebThumbnailViewer'] img")
        initial_thumb_count = thumbs.count()

        crop_btn = page1.get_by_role("link", name="Crop selected region into a")
        expect(crop_btn).to_be_enabled(timeout=10000)
        crop_btn.click()

        # Wait until the cropped image preview thumbnail is added (count increases)
        #expect(thumbs).to_have_count(initial_thumb_count + 1, timeout=15000)               # <--- ERROR REVIEW !!!!!!!

        # 5. Click 'Associate Photo' and verify previews + Issue/Expiry Date fields appear
        associate_btn = page1.get_by_role("link", name="Associate the photo to")
        expect(associate_btn).to_be_enabled(timeout=10000)
        associate_btn.click()

        # Confirm the Passport Photo - Front / Back preview images render in the client grid
        expect(page1.locator("img[id*='imgFront'], img[id*='PassportPhoto'], td img").first).to_be_visible(timeout=15000)

        # Confirm Issue Date and Expiry Date inputs appear (shown in your last page snapshot)
        issue_date = page1.locator("#ctl00_ContentPlaceHolder1_IssueDate_dateInput")
        expiry_date = page1.locator("#ctl00_ContentPlaceHolder1_ExpiryDate_dateInput")
        expect(issue_date).to_be_visible(timeout=15000)
        expect(expiry_date).to_be_visible(timeout=15000)

        # Fill Telerik RadDateInput reliably (press_sequentially prevents Telerik's date mask from reverting on blur)
        issue_date.click()
        issue_date.fill("")
        issue_date.press_sequentially("2026/10/10", delay=50)
        issue_date.press("Tab")

        expiry_date.click()
        expiry_date.fill("")
        expiry_date.press_sequentially("2029/10/10", delay=50)
        expiry_date.press("Tab")



        # 1. Select > 2. Area > 3. Crop (2nd small image shows) > 4. Associate Photo (Passport Photo displays now on top & Date Fields show) > Upload to GCMS



        # 1. Target "Send To GCMS" by exact text (matches <span>, <div>, <a>, or <input>)
        send_btn = page1.get_by_text("Send To GCMS", exact=True)
        expect(send_btn).to_be_visible(timeout=15000)
        send_btn.click()

        # 2. Wait for any Telerik AJAX loading spinner to finish, then assert the success icon directly
        # Increase timeout on expect() instead of using wait_for_timeout(4000)
        expect(page1.locator("#Loading, .raDiv:visible")).to_be_hidden(timeout=30000)
        expect(
            page1.get_by_role("img", name="Successfully updated Client in GCMS")
        ).to_be_visible(timeout=30000)

        # 3. Close the popup window and wait for Playwright to confirm page1 actually closed
        close_link = page1.get_by_role("link", name="Close and Return to GCMS")
        expect(close_link).to_be_visible(timeout=10000)

        with page1.expect_event("close", timeout=15000):
            close_link.click()

            


        # PAGE-7 : PPT > UPLOAD DOCS : Birth Certificate + Photo
        # -----------------------------------------------------------------------------
        # Confirm Documents were successfully uploaded under PPT > PPT > eDocs > ''
        page.get_by_role("link", name="eDocs").click()
        #expect(page.get_by_role("gridcell", name="Combobox Field", description="Birth Certificate")).to_contain_text("Birth Certificate")
        expect(page.get_by_role("gridcell", name="Combobox Field", description="Travel Doc Photo - Front")).to_contain_text("Travel Doc Photo - Front")
        expect(page.get_by_role("gridcell", name="Combobox Field", description="Travel Doc Photo - Template")).to_contain_text("Travel Doc Photo - Template")


        # PAGE-8 : PPT > PPT >> CLIENTS & PARTIES > CLIENT ADDRESSES = NEW ADDRESS
        # -----------------------------------------------------------------------------
        page.get_by_role("link", name="Clients & Parties").click()

        # Client Addresses
        page.locator("#s_1_1_61_0_icon").click()
        # New Address
        page.get_by_role("button", name="Client Addresses List:Add New").click()

        # don't go too quick
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(2000)

        # Address POP-UP > Street # = 10
        page.get_by_placeholder("<Street #>").click()
        page.get_by_placeholder("<Street #>").fill("10")
        # Address POP-UP > Street name = Main Street
        page.get_by_role("textbox", name="Street Name").click()
        page.get_by_role("textbox", name="Street Name").fill("Main Street")
        # Address POP-UP > City = Ottawa
        page.get_by_role("textbox", name="City", exact=True).click()
        page.get_by_role("textbox", name="City", exact=True).fill("Ottawa")
        # Address POP-UP > Province = ON
        page.locator("#s_5_1_114_0_icon").click()
        page.get_by_role("listitem").get_by_text("ON", exact=True).click()
        # Address POP-UP > Street number
        page.get_by_role("textbox", name="Postal Code").click()
        page.get_by_role("textbox", name="Postal Code").fill("K1S 1M9")
        
        # Add the address
        page.get_by_role("button", name="Add Address Form:Add").click()

        # don't go too quick
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(2000)

        # close
        page.get_by_role("button", name="Client Addresses List:OK").click()


        # PAGE-9 : PPT > PPT >> CLIENTS & PARTIES > STATUS DOCUMENT > DOC# PROVIDED ON APPLICATION = 31797561
        # -----------------------------------------------------------------------------
        # Not sure what this 'Status Document' is ?
        page.locator("input[name=\"s_1_1_15_0\"]").click()
        page.locator("input[name=\"s_1_1_15_0\"]").fill("31797561")     # <--- What is this 'Status Document' for ? Ask PPT Team ?
        # ID Supporting Documents = Birth Certificate
        page.locator("#s_1_1_16_0_icon").click()
        expect(page.get_by_role("gridcell", name="Combobox Field", description="Birth Certificate")).to_contain_text("Birth Certificate")
        page.get_by_role("button", name="ID Supporting Documents List:OK").click()

        # Save Person PA (Primary App)
        page.get_by_role("button", name="Person List: Menu").click()
        page.get_by_role("menuitem", name="Save Record [Ctrl+S]").click()


        # PAGE-10 : CLIENTS & PARTIES > GUARANTOR (MUST HAVE EXISTING VALID PASSPORT...)
        # -----------------------------------------------------------------------------
        # Add Guarantor 'Mi'
        page.get_by_role("button", name="Person List:New").click()
        page.get_by_role("button", name="Person List:Query").click()
        page.get_by_role("textbox", name="UCI").fill("1103291634")              # <--- ALWAYS use this one ????
        page.get_by_role("button", name="Person List:Go").click()
        page.get_by_role("button", name="Person List:OK").click()

        # Add Guarantor Name
        page.locator("[id=\"1_s_3_l_CIC_AppAssoc_Person_Full_Name\"]").click()
        page.locator("[id=\"s_3_2_18_0_icon\"]").click()
        # POP-UP > 
        page.get_by_role("button", name="Name List:Query").click()
        page.locator("[id^='1_s_'][id$='_l_CIC_Name_Type']").click()
        page.locator("[id^='s_'][id$='_2_29_0_icon']").click()
        #page.locator("[id=\"1_s_8_l_CIC_Name_Type\"]").click()          # 1_s_8_l_CIC_Name_Type     vs.     1_s_9_l_CIC_Name_Type
        #page.locator("[id=\"s_8_2_29_0_icon\"]").click()                # s_8_2_29_0_icon           vs.     s_9_2_29_0_icon
        page.get_by_role("listitem").get_by_text("Primary", exact=True).click()
        page.get_by_role("button", name="Name List:Go").click()
        # POP-UP > Close
        page.get_by_role("button", name="Name List:OK").click()

        # Client/Party = Guarantor
        page.locator("[id=\"1_s_3_l_CIC_AppAssoc_Type\"]").click()
        page.locator("[id=\"s_3_2_21_0_icon\"]").click()
        page.get_by_role("listitem").get_by_text("Guarantor", exact=True).click()

        # Has known Applicant for Years = 10
        page.get_by_role("textbox", name="Years").click()
        page.get_by_role("textbox", name="Years").fill("10")

        # Travel Document = OA003015
        page.get_by_role("textbox", name="Travel Doc #").click()
        page.get_by_role("textbox", name="Travel Doc #").fill("OA003015")       # <--- REVIEW !!! BETTER DO IT with the BOX ???
        
        # Confirm Travel Document belongs to Guarantor (Mila QA), and is 'Active'
        page.locator("[id^='s_'][id$='_1_19_0_icon']").click()
        #page.locator("[id=\"s_9_1_19_0_icon\"]").click()                    # s_9_1_19_0_icon    vs.   s_10_1_19_0_icon
        expect(page.get_by_role("gridcell", name="Combobox Field", description="Active")).to_contain_text("Active")
        #expect(page.locator("[id=\"1_s_11_l_Cic_Issued_Doc_Client_GivenName\"]")).to_contain_text("Mila")
        #expect(page.locator("[id=\"1_s_11_l_Cic_Issued_Doc_Client_FamilyName\"]")).to_contain_text("QA")
        page.get_by_role("button", name="Travel Document List:OK").click()

        # Save record
        page.get_by_role("button", name="Person List: Menu").click()
        page.get_by_role("menuitem", name="Save Record [Ctrl+S]").click()

        # Select the Primary Applicant (PA) and click 'Go To Search'
        page.locator("[id=\"2_s_3_l_CIC_AppAssoc_Type\"]").click()
        page.get_by_role("button", name="PPT Form:Go To Search").click()


        # PAGE-11 : INTEGRATED SEARCH
        # -----------------------------------------------------------------------------
        # don't go too quick
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(2000)
        
        # Search All Corresponding Clients in GCMS
        page.get_by_role("button", name="Criteria List:Search All").click()

        # Check Search status every 4seconds for 20seconds
        status1 = page.locator("[id^='1_s_'][id$='_l_CIC_Status']")     # 1_s_11_l_CIC_Status    vs     1_s_15_l_CIC_Status
        status2 = page.locator("[id^='2_s_'][id$='_l_CIC_Status']")     # 2_s_11_l_CIC_Status    vs     2_s_15_l_CIC_Status

        #status1 = page.locator('[id="1_s_11_l_CIC_Status"]')        # 1_s_11_l_CIC_Status    vs     1_s_15_l_CIC_Status
        #status2 = page.locator('[id="2_s_11_l_CIC_Status"]')        # 2_s_11_l_CIC_Status    vs     2_s_15_l_CIC_Status
        #status3 = page.locator('[id="3_s_11_l_CIC_Status"]')        # 3_s_11_l_CIC_Status    vs     3_s_15_l_CIC_Status

        expect(status1).to_be_visible()
        expect(status2).to_be_visible()
        #expect(status3).to_be_visible()

        for attempt in range(5):
            s1 = status1.text_content().strip()
            s2 = status2.text_content().strip()
            #s3 = status3.text_content().strip()

            print(f"Attempt {attempt}: {s1}, {s2}")     # , {s3}

            # If status is 'Complete' exit loop, continue next steps
            if s1 == "Complete" and s2 == "Complete":       # and s3 == "Complete"
                break

            # If status is still 'In Progress', ewait 5-seconds, then click Refresh Button
            page.wait_for_timeout(2000)
            page.get_by_role("button", name="Criteria List:Refresh").click()
        else:
            raise TimeoutError(f"Integrated Search took too long. Last Statuses: {s1}, {s2}")       # , {s3}

        # Confirm all Sub-Tasks are Complete
        expect(status1).to_contain_text("Complete")
        expect(status2).to_contain_text("Complete")
        #expect(status3).to_contain_text("Complete")
        
        # Confirm main Search Task is Complete
        expect(page.locator("[id=\"1_s_1_l_CIC_Search_Status\"]")).to_contain_text("Complete")
        expect(page.locator("[id=\"2_s_1_l_CIC_Search_Status\"]")).to_contain_text("Complete")


        # Promote & go to the application
        page.get_by_role("button", name="Criteria List:Promote").click()
        page.get_by_role("button", name="Criteria List:Go To Application").click()

        page.wait_for_timeout(2000)

        # Update the App# - no more leading 'X' in the App#
        applicant["APPLICANT_APPLICATION_NUMBER"] = page.get_by_label("App #").input_value()
        print("App#: ", applicant["APPLICANT_APPLICATION_NUMBER"] )


        # PAGE-12 : ASSESSMENTS > INTEGRITY
        # -----------------------------------------------------------------------------
        page.get_by_role("link", name="Assessments").click()
        expect(page.locator("[id=\"1_s_2_l_CIC_Family_Name\"]")).to_contain_text(applicant["APPLICANT_LAST_NAME"])
        expect(page.locator("[id=\"1_s_2_l_CIC_Given_Name\"]")).to_contain_text(applicant["APPLICANT_FIRST_NAME"])
        expect(page.get_by_role("gridcell", name="Link Combobox Field", description="Integrity")).to_contain_text("Integrity")
        expect(page.get_by_role("gridcell", name="Combobox Field", description="Passed")).to_contain_text("Passed")


        # PAGE-13 : ASSESSMENTS > ELIGIBILITY
        # -----------------------------------------------------------------------------
        page.get_by_role("link", name="Eligibility").click()
        expect(page.locator("[id=\"1_s_4_l_Family_Name\"]")).to_contain_text(applicant["APPLICANT_LAST_NAME"])
        expect(page.locator("[id=\"1_s_4_l_Given_Name\"]")).to_contain_text(applicant["APPLICANT_FIRST_NAME"])
        expect(page.locator("[id=\"1_s_4_l_Type\"]")).to_contain_text("Eligibility - CDN TD")
        expect(page.locator("[id=\"1_s_4_l_Status\"]")).to_contain_text("Passed")
        #expect(page.locator("[id=\"1_s_4_l_Assigned_To\"]")).to_contain_text("PPTC-7208")     # PPTC-7216 ? ? ?


        # PAGE-14 : ASSESSMENTS > FACIAL RECOGNITION
        # -----------------------------------------------------------------------------
        page.get_by_role("link", name="Facial Recognition").click()
        expect(page.locator("[id=\"1_s_1_l_Family_Name\"]")).to_contain_text(applicant["APPLICANT_LAST_NAME"])
        expect(page.locator("[id=\"1_s_1_l_Given_Name\"]")).to_contain_text(applicant["APPLICANT_FIRST_NAME"])
        expect(page.locator("[id=\"1_s_1_l_Type\"]")).to_contain_text("Facial Recognition")
        #expect(page.locator("[id=\"1_s_1_l_Status\"]")).to_contain_text("Sent - Partner")        # sometimes it shows 'Submit'  ?  ? ?
        # Facial Recognition Status = PASSED
        page.locator("[id=\"1_s_1_l_Status\"]").click()
        page.locator("[id=\"s_1_2_25_0_icon\"]").click()
        page.get_by_role("listitem").get_by_text("Passed", exact=True).click()          # <---- FAILS ? USER24 RESPONSIBILITIES ? ADD F-R-S???
        # Save record
        page.get_by_role("button", name="Facial Recognition List: Menu").click()
        page.get_by_role("menuitem", name="Save Record [Ctrl+S]").click()


        # PAGE-15: ASSESSMENTS > GUARANTOR
        # -----------------------------------------------------------------------------
        page.get_by_role("navigation", name="Fourth Level View Bar").get_by_role("link", name="Guarantor").click()
        if(env.get("ENVIRONMENT") == "STE-B"):
            expect(page.locator("[id=\"1_s_2_l_CIC_Family_Name\"]")).to_contain_text(applicant["APPLICANT_GUARANTOR_LAST_NAME_STE"])
            expect(page.locator("[id=\"1_s_2_l_CIC_Given_Name\"]")).to_contain_text(applicant["APPLICANT_GUARANTOR_FIRST_NAME_STE"])
        if(env.get("ENVIRONMENT") == "STG"):
            expect(page.locator("[id=\"1_s_2_l_CIC_Family_Name\"]")).to_contain_text(applicant["APPLICANT_GUARANTOR_LAST_NAME_STG"])
            expect(page.locator("[id=\"1_s_2_l_CIC_Given_Name\"]")).to_contain_text(applicant["APPLICANT_GUARANTOR_FIRST_NAME_STG"])
        expect(page.locator("[id=\"1_s_2_l_CIC_Activity_Type\"]")).to_contain_text("Guarantor")
        expect(page.locator("[id=\"1_s_2_l_CIC_Activity_Status\"]")).to_contain_text("Passed")


        # PAGE-16: FEES
        # -----------------------------------------------------------------------------
        page.get_by_role("link", name="Fees").click()

        # don't go too quick
        #page.wait_for_load_state("networkidle")
        page.wait_for_timeout(4000)

        # Confirm payment Fees
        #expect(page.locator("[id$='_s_1_l_CIC_Line_Object_Fins_Description']")).to_contain_text("TD - Adult - 10yrs")
        #expect(page.locator("[id$='_s_1_l_CIC_Line_Object_Fee']")).to_contain_text("$138.50")
        #expect(page.locator("[id$='_s_1_l_CIC_Line_Object_Fins_Description']")).to_contain_text("Consular Fee")
        #expect(page.locator("[id$='_s_1_l_CIC_Line_Object_Fee']")).to_contain_text("$25.00")

        #expect(page.locator("[id=\"1_s_1_l_CIC_Line_Object_Fins_Description\"]")).to_contain_text("TD - Adult - 10yrs")
        #expect(page.locator("[id=\"1_s_1_l_CIC_Line_Object_Fee\"]")).to_contain_text("$138.50")
        #expect(page.locator("[id=\"2_s_1_l_CIC_Line_Object_Fins_Description\"]")).to_contain_text("Consular Fee")
        #expect(page.locator("[id=\"2_s_1_l_CIC_Line_Object_Fee\"]")).to_contain_text("$25.00")

        # If no IPRMS receipt will be used, and we just exempt the PPT Fees
        if(applicant["APPLICANT_FEES_IPRMS"] == "Exempt"):
            # Pick code 7090 for 'Gratis' no payment
            page.locator("[id=\"1_s_1_l_CIC_Fee_Code\"]").click()
            page.locator("[id=\"1_s_1_l_CIC_Fee_Code\"]").locator("input").fill("7090")

            page.wait_for_timeout(2000)

            page.locator("[id=\"2_s_1_l_CIC_Fee_Code\"]").click()
            page.locator("[id=\"2_s_1_l_CIC_Fee_Code\"]").locator("input").fill("7090")

            # Save record
            page.get_by_role("button", name="Fees List: Menu").click()
            page.get_by_role("menuitem", name="Save Record [Ctrl+S]").click()

            # confirm : Status = Exempt
            expect(page.locator("[id=\"1_s_1_l_CIC_Fee_Allocation_Status\"]")).to_contain_text("Exempt")
            expect(page.locator("[id=\"1_s_1_l_CIC_Fee_Allocation_Status\"]")).to_contain_text("Exempt")


        # If an IPRMS receipt will be used, pay the PPT Fees
        if(applicant["APPLICANT_FEES_IPRMS"] == "Paid"):
            page.get_by_role("button", name="Payments List:Associate").click()
            page.get_by_role("dialog", name="Payments").get_by_label("Payments List:Query").click()
            # IPRMS Receipt = M422546672
            page.locator("[id=\"1_s_5_l_CIC_HPM_Search_Code\"]").click()
            page.locator("[id=\"1_s_5_l_CIC_HPM_Search_Code\"]").locator("input").fill("M422546672")
            page.get_by_role("button", name="Payments List:Go").click()
            page.get_by_role("button", name="Payments List:OK").click()
        
            # Confirm Payment Successful
            expect(page.locator("[id=\"1_s_3_l_Payment_Status\"]")).to_contain_text("Partially Allocated")

            # Allocate Fees         1_s_1_l_CIC_Fee_Allocation_Status       2_s_1_l_CIC_Fee_Allocation_Status
            page.get_by_role("button", name="Payments List:Allocate").click()
            expect(page.locator("[id=\"1_s_1_l_CIC_Fee_Allocation_Status\"]")).to_contain_text("Paid")
            expect(page.locator("[id=\"1_s_1_l_CIC_Fee_Allocation_Status\"]")).to_contain_text("Paid")


        page.wait_for_timeout(2000)


        # PAGE-17: AUTOMATION
        # -----------------------------------------------------------------------------
        # open 'Automation' View            #page.get_by_role("link", name="Automation", exact=True).click()
        page.get_by_label("Third Level View Bar").select_option("tabScreen14")

        # don't go too quick
        #page.wait_for_load_state("networkidle")
        page.wait_for_timeout(2000)

        # Match by Siebel's internal repository name (rn) or UI name (un)
        activities_applet = page.locator("div[rn='CIC App Automation Activity List Applet']").first
        activity_rows = activities_applet.locator("table.ui-jqgrid-btable tr.jqgrow")

        # Identify activities and statuses to target
        target_activities = ["Post Identity Checks", "Passport Assessments", "Auto Approval Decision"]
        trigger_statuses = ["In Progress", "Manual Review Required", "Review Required"]
        sub_trigger_statuses = ["In Progress", "Review Required"]   # "Cancelled", "No Review Required", "Review Complete", "System Error", "Successful"

        row_count = activity_rows.count()
        for i in range(row_count):
            row = activity_rows.nth(i)         # 

            # Target exact Type and Status cells using the column names from your HTML
            activity_type = row.locator("td[id$='_CIC_Activity_Type']").inner_text().strip()      # 1_s_2_l_CIC_Activity_Type  2_s_2_l_CIC_Activity_Type    3_s_2_l_CIC_Activity_Type
            activity_status = row.locator("td[id$='_CIC_Activity_Status']").inner_text().strip()  # 1_s_2_l_CIC_Activity_Status   2_s_2_l_CIC_Activity_Status    3_s_2_l_CIC_Activity_Status 

            # confirm status of automation activities is either Completed or ??? so and so
            if activity_type in target_activities and activity_status in trigger_statuses:
                # print the Activity identified for manual review/approval
                print("Activity Row:\n\t", row.inner_text(), "\n\nActivity Type: \n\t", activity_type, "\n\nActivity Status: \n\t", activity_status)

                # Click the Type cell (or row) to select the record and load Sub Activities
                row.locator("td[id$='_CIC_Activity_Type']").click()
                page.wait_for_timeout(1000)

                # Locate Sub Activities applet using its un="Sub Activities" attribute or heading
                sub_activities_applet = page.locator("div.siebui-applet[un='Sub Activities']").first
                sub_rows = sub_activities_applet.locator("table.ui-jqgrid-btable tr.jqgrow")

                # loop over sub-activities, identify the one(s) with Status to Review/Update
                sub_count = sub_rows.count()
                for j in range(sub_count):
                    sub_row = sub_rows.nth(j)

                    # Update '_Status' below if the Sub Activities column uses a specific name like '_CIC_Activity_Status'
                    status_cell = sub_row.locator("td[id$='Status']")
                    current_status = status_cell.inner_text().strip()  

                    # if trigger status matches, select the sub-activity, update, and save record
                    if current_status in sub_trigger_statuses:
                        status_cell.click()

                        # Siebel JComboBox fields render an input inside the cell when clicked
                        input_field = status_cell.locator("input")
                        input_field.fill("No Review Required")
                        input_field.press("Enter")
                        
                        # Commit the change in Siebel
                        page.keyboard.press("Control+s")
                        page.wait_for_timeout(800)

                        page.reload()
                        # Click the Type cell (or row) to select the record and load Sub Activities
                        row.locator("td[id$='_CIC_Activity_Type']").click()
                        page.wait_for_timeout(1000)




        target_activities2 = {
            "Post Identity Checks": ["Re-Applicant with Birth Cert", "Identity - POB", "Identity - POB" , "Applicant Cit Certificate" , "Applicant Cit Certificate" , "	Applicant Cit Certificate"], 
            
            "Passport Assessments": ["Address Change", "Applicant is a legal guardian" , "Change from Previous TD" , "DOB Variation" , "Gratis Replacement" , 
                                    "Intake Observations" , "LSDMF" , "Mailing PC vs Residential PC" , "Non Canadian TD" , "Note Review", "Passport is PPTC 478", 
                                    "Phantom/Impossible DOB" , "Possible loss of Citizenship" , "Prev Rejected Withdrawn App" , "Previous Doc Status" , "Previous Limited Validity" , 
                                    "Previous Passport" , "Proof of Citizenship" , "Renewal with 201/203" , "Service Type", "Supporting Documents"], 
            
            "Auto Approval Decision": ["PPT Assessments", "PPT Assessments" ]
        }



        # PAGE-18: FINAL = Approved
        # -----------------------------------------------------------------------------
        # set Final decision
        page.locator("#s_3_1_42_0_icon").click()
        page.get_by_role("listitem").get_by_text("Approved", exact=True).click()
        # save record
        page.get_by_role("button", name="PPT Form: Menu").click()
        page.get_by_role("menuitem", name="Save Record [Ctrl+S]").click()
        page.reload()
        # refresh and confirm 'App Status' updates from 'Open' to 'Close'
        # 


        # PAGE-19: FINALIZE APPLICATION - PSS = IN-QUEUE
        # -----------------------------------------------------------------------------
        # click 'Finalize Application' tab
        page.get_by_label("Third Level View Bar").select_option("tabScreen10")

        page.wait_for_timeout(1000)
        page.reload()

        # update Document Issuance Status to 'In Queue'
        page.locator("[id=\"1_s_2_l_DocGenStatus\"]").click()
        page.locator("[id=\"s_2_2_38_0_icon\"]").click()
        page.get_by_role("listitem").get_by_text("In Queue", exact=True).click()

        # save record
        page.get_by_role("button", name="Documents List: Menu").click()
        page.get_by_role("menuitem", name="Save Record [Ctrl+S]").click()
        page.reload()

        # make sure the status is 'In Queue'
        expect(page.locator("[id=\"1_s_2_l_DocGenStatus\"]")).to_contain_text("In Queue")


        # PAGE-20: PSS - PERSONALIZATION SOLUTION SYSTEM
        # -----------------------------------------------------------------------------
        # Open PSS to print the Passport
        page_pss = page.context.new_page()

        # Login
        page_pss.goto(env.get("PPT_PSS_PRINT_URL"))
        page_pss.get_by_role("link", name="Login").click()
        page_pss.get_by_placeholder("Username").fill(env.get("PPT_PSS_PRINT_USER"))
        page_pss.get_by_placeholder("Password").fill(env.get("PPT_PSS_PRINT_PASSWORD"))
        page_pss.locator("#loginButton").click()

        page.wait_for_timeout(2000)

        # Change Print Location
        page_pss.get_by_role("button", name="HALIFAX").click()
        page_pss.get_by_role("menuitem", name="QC – PRINT CENTRE / CENTRE D'").click()
        page_pss.get_by_role("button", name="Ok").click()

        # Domestic Print > Manual Job Assembly > 
        page_pss.get_by_role("link", name="Domestic Print").click()
        page_pss.get_by_role("button", name="Manual job assembly").click()

        # Print Request ID = GCMS Application#
        #page_pss.get_by_role("textbox", name="Request ID").click()
        #page_pss.get_by_role("textbox", name="Request ID").fill(applicant["APPLICANT_APPLICATION_NUMBER"])
        #page_pss.locator("#addRequest").click()
        #expect(page_pss.get_by_role("table")).to_contain_text("1")
        #page_pss.get_by_text("Start print jobCancel").click()

        for attempt in range(6):  # 6 attempts * 10s = 60s
            try:
                page_pss.get_by_role("textbox", name="Request ID").fill(applicant["APPLICANT_APPLICATION_NUMBER"])
                page_pss.locator("#addRequest").click(timeout=2000)
                expect(page_pss.get_by_role("table")).to_contain_text("1", timeout=2000)
                break
            except Exception:
                if attempt == 5:
                    raise
                page_pss.wait_for_timeout(10000)

        page_pss.get_by_role("button", name="Start print job").click()

        page_pss.wait_for_timeout(2000)

        page_pss.get_by_text("close").click()

        # Personalize & Print Simulate
        expect(page_pss.locator("tbody")).to_contain_text("PENDING ASSEMBLY")

        page_pss.wait_for_timeout(2000)

        # confirm the print request was generated
        page_pss.locator("#jobsRefreshButton").click()
        expect(page_pss.locator("tbody")).to_contain_text("GENERATED")

        # Print the Passport !
        page_pss.locator("table tbody tr:nth-of-type(1) td:nth-of-type(13) #simulatePrint").click()
        expect(page_pss.locator("app-domestic-print-simulate-print-dialog")).to_contain_text("1")
        page_pss.get_by_role("button", name="Continue").click()

        page_pss.wait_for_timeout(2000)

        page_pss.get_by_text("close").click()

        # confirm the print was completed
        page_pss.locator("#jobsRefreshButton").click()
        expect(page_pss.locator("tbody")).to_contain_text("COMPLETED")


        # PAGE-21: GCMS - PERSONALIZED -> AUTHORIZED -> CONFIRMED
        # -----------------------------------------------------------------------------
        # switch to the maildrop page
        page.bring_to_front()

        """
        # 1. poll status for 1min until = Personalized
        for attempt in range(6):  # 6 attempts * 10s = 60s max
            try:
                expect(page.locator('[id="1_s_2_l_DocGenStatus"]')).to_have_text("Personalized", timeout=2000)
                return
            except AssertionError:
                if attempt == 5:
                    raise
                page.wait_for_timeout(3000)
                page.reload()
        """


        """
        # 2. update Document Issuance Status to 'In Queue'
        page.locator('[id="1_s_2_l_DocGenStatus"]').click(timeout=2000)
        page.locator('[id="s_2_2_38_0_icon"]').click(timeout=2000)
        page.get_by_role("listitem").get_by_text("Authorized", exact=True).click(timeout=2000)

        # save record
        page.get_by_role("button", name="Documents List: Menu").click()
        page.get_by_role("menuitem", name="Save Record [Ctrl+S]").click()
        page.reload()

        # make sure the status is 'Authorized'
        expect(page.locator("[id=\"1_s_2_l_DocGenStatus\"]")).to_contain_text("Authorized")
        """

        """
        # 3. update Document Issuance Status to 'Confirmed'
        page.locator("[id=\"1_s_2_l_DocGenStatus\"]").click()
        page.locator("[id=\"s_2_2_38_0_icon\"]").click()
        page.get_by_role("listitem").get_by_text("Confirmed", exact=True).click()

        # save record
        page.get_by_role("button", name="Documents List: Menu").click()
        page.get_by_role("menuitem", name="Save Record [Ctrl+S]").click()
        page.reload()

        # make sure the status is 'In Queue'
        #expect(page.locator("[id=\"1_s_2_l_DocGenStatus\"]")).to_contain_text("Confirmed")
        """
        
        # if GCMS top menu is not open/hidden, click on the arrow to open it
        file_in_menubar = page.get_by_role("menubar").filter(has_text="File")
        if not file_in_menubar.is_visible():
            page.get_by_role("navigation", name="Application Menu").get_by_role("link").click()
        
        # Exit GCMS
        page.get_by_role("menuitem", name="File").click()
        page.get_by_role("menuitem", name="Log Out [Ctrl+Shift+X]").click()
