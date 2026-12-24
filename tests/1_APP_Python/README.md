# 🛂 2. PPT - Passport

## 2.0 Purpose
The Canadian passport is a <b><a href="https://www.canada.ca/en/immigration-refugees-citizenship/services/canadian-passports/new-passport-features.html">‘Travel document’</a></b> that identifies the holder as a citizen of Canada when traveling internationally.
* <b>ePPT</b> : An electronic chip is embedded in the passport, making it an ePassport. It contains the same info on the PPT hardcover page (name, date of birth, nationality, and a digital photograph) to prevent fraud and unauthorized alterations.


## 2.1 Documents Issued

1. Standard Passport
    * Most common Travel Document issued to Canadian citizens
2. Diplomatic Passport
    * Diplomats, High ranking GoC officials, Representatives & delegates of the GoC
3. Special Passport
    * Senators, Members of Parliament, GoC members in non-diplomatic capacity
4. Temporary Passport
    * Citizens abroad with urgent and proven need for a passport
5. Refugee Travel Document (RTD)
    * 'Protected Person' status, conventions refugees, persons in need of protection
6. Certificate of Identity (CIO)
    * Permanent Residents (PR) who are 'stateless' and can't get a Passport or Travel Doc for valid reason
7. Emergency Travel Document (ETD)
    * Citizens abroad who cannot get a Temporary Passport due to urgency 


## 2.2 Eligibility

Canadian Citizenship


## 2.3 How To Apply

1. Completed Application Form [ <a href="https://www.canada.ca/en/immigration-refugees-citizenship/services/canadian-passports/new-adult-passport/get-application-form.html">PPTC-153 (ENG)</a> | <a href="https://www.canada.ca/fr/immigration-refugies-citoyennete/services/passeports-canadiens/nouveau-passeport-adulte/obtenir-formulaire-demande.html">PPTC-154 (FR)</a> | <a href="https://gcdocs2.ci.gc.ca/otcs/cs.exe?func=ll&objaction=overview&objid=400260144">PPTC-155 (??)</a> ]
    * Guarantor (2 references confirming identity – know applicant for 2yrs+)
    * Third Party Authorization (ex.: Legal Guardian, Child passport)
2. Proof of Canadian Citizenship (ex.: Citizenship Certificate)

3. Government-Issued Photo ID (ex.: driver License, Health Card…etc)

4. Two (2) <a href="https://www.canada.ca/en/immigration-refugees-citizenship/services/canadian-passports/photos.html">Passport Photos</a>

5. Application Fee
    * 120$ for 5yrs PPT (early 2025)
    * 250$ for 10yrs PPT

* <b>Reference</b>: 
    - <a href="https://www.canada.ca/en/immigration-refugees-citizenship/services/canadian-passports/new-adult-passport.html"> Apply for a New Adult Passport </a>
    - <a href="https://www.canada.ca/en/immigration-refugees-citizenship/services/canadian-passports/new-adult-passport/required-documents-photos.html"> What you need to apply for a Passport ? </a>


## 2.4 eService intake

1. <b>TEMPO</b> [ <i>Tactical, Efficient, Modern, Passport, Optimal</i> ] [ <a href="https://tempo-ste.ci.gc.ca/tempo/Login">STE-B</a> | <a href="https://tempo-stg.ci.gc.ca/tempo/Login">STG</a> ] : Used internally by <b>Service Canada</b> passport agents for In-Person Passport Intake Applications

    * <b>PPMI</b> [ <i>Passport Program Modernization Initiative</i> ] 
        - <b>Domestic</b> In-Canada Applications
            ```text
            STE-B
            Username : Walkin-1
            Password : Canada1@

            STG
            Username : Walkin-1
            Password : Password1@
            ```
    * <b>PMAP</b> [ <i>Passport Modernization Abroad Project</i> ] 
        - <b>Abroad</b> Outside-Canada Applications
            ```text
            STE-B
            Username : ??????
            Password : ??????

            STG
            Username : ??????
            Password : ??????
            ```
    * Latest Credentials : https://gcdocs2.ci.gc.ca/otcs/cs.exe?func=ll&objaction=overview&objid=408977361
2. <b>FRS</b> [ <i>Facial Recognition Solution</i> ] [ <a href="docs/FRS">STE-B</a> | <a href="#">STG</a> ] [Open Local Remote Desktop](file:///C:/Users/Adnane.Stitou/Desktop/demo159/docs/FRS_STE-B.rdp) : Biometric integration tool used to compare the photo submitted with a passport application against previously submitted photos. This helps confirm that the applicant is the same person who was issued a passport before and ensures they haven't applied for multiple passports or been flagged for denial due to legal reasons. The system helps prevent fraud, and enhances security. 

3. <b>PSS</b> [ <i>Personalization Software Solution</i> ] [ <a href="https://pss-ste.apps.ci.gc.ca/">STE-B</a> | <a href="https://pss-stg.ircc.prod.global.gc.ca/">STG</a>] : a web-based operator interface developed by Canadian Bank Note (CBN). It manages the preparation of passport booklets and biometric data, as well as handles the printing process. PSS ensures that applicant information and photos are accurately placed, and that passport booklets are printed with biometric data encrypted using Public Key Infrastructure (PKI) technology embedded in the microchip

4. <b>CXP</b> [ <i> Client eXperience Platform</i> ] [ <a href="https://ircc-services-ste2.canada.ca/cxp">STE-B</a> | <a href="https://ircc-services-staging.canada.ca/cxp">STG</a> ] <font color="red">**(not tested by QM)</font>
    * public online platform introduced by The <b><i>Digital Platform Modernization (DPM3)</i></b> Programme “to deliver an end-to-end service delivery model”. It is available <b>externally</b> to the public for direct intake of applications (Renewal).
    * DPM uses https://maildrop.cc/ to generate fake email accounts to submit test applications

5. <b>IRIS</b> [ <i>Integrated Retrieval Information System</i> ] : 
    * <b>Legacy desktop application for PPT processing</b>. It was <u>de-commissioned</u> in Summer 2024 in favor of GCMS. Its infrastructure though is used by GCMS to process requests. Each PPT office around the country has an IRIS <b>Work-In-Progress (WIP)</b> database that tracks passport applications progress. Each WIP syncs its data with Canada’s <b>CI (Central Index)</b> once the PPT application is set to closed/confirmed


## 2.3 GCMS Processing

1. Standard Travel Passport User
    ```text
    Last Name : PPT User Role*
    First Name : Gatineau
    Responsibility : Passport User Role*
    ```

2. Official Travel Passport User
    ```text
    Last Name : Passport Official Travel User Role*
    First Name : Gatineau - OT
    Responsibility : Passport Official Travel User Role*
    ```

* Facial Recognition (FRS) : <a href="https://gcdocs2.ci.gc.ca/otcs/cs.exe?func=ll&objaction=overview&objid=518037253">Add New Role Privilege</a>



## 2.5 Hardware


* @'70, Rue Crémazie'
    - Passport Printer
* @'300 Slater'
    - Fujitsu <brand & Serial> Scanner 


## 2.6 Links

* <a href="#"> MS Teams Chat/Channel </a> <font color="red">**(TBD)</font>
* <a href="https://gcdocs2.ci.gc.ca/otcs/cs.exe/link/390306965?ct=1791775977494"> GCDOCS > 75 TEMPO </a>
* <a href="https://050gc-my.sharepoint.com/personal/josee_guenette_cic_gc_ca/_layouts/15/Doc.aspx?sourcedoc={75eddf1e-67e8-4435-aa2b-b2bbc7406b86}&action=edit&wd=target%28LOBs.one%7Cc7abbf37-3423-4752-ab3d-e2f9bd9236d4%2FPASSPORT%20%28PPT%2C%20TEMPO%5C%29%7C5d7014aa-f323-4f75-bba5-dd0a61ee97b7%2F%29&wdorigin=NavigationUrl">QM Guide for testers : PASSPORT (PPT, TEMPO) </a>