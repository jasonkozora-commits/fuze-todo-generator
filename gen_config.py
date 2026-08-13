import csv
from pathlib import Path

BASE_URL = 'https://fuze.verizon.com/tracker/app/jsp/spmTracker/spm-tracker-grid.jsp?spm_tracker_id='

def link(tid):
    return BASE_URL + tid

# columns: tracker_id, tracker_link, csv_filename, tracker_name, action_required, responsible_party, action_column, program

BTS_MACRO       = 'BTS Macro'
SMALL_CELL      = 'Small Cell'
SMALL_CELL_MODS = 'Small Cell Mods'
SMALL_CELL_PROW = 'Small Cell PROW'

rows = [

    # ── BTS Macro: Early Stage (SOW / Candidate) ──────────────────────────────
    ('3603993', link('3603993'), '3603993.csv',
     'BTS Macro - SOW Stage (ALTON_DR)',
     'Date the BTS SOW Offered field once the SOW offer has been made to the BTS Vendor',
     'RE Spec', 'BTS SOW Offered (A)', BTS_MACRO),

    ('3604871', link('3604871'), '3604871.csv',
     'BTS Macro - Budget & Funding Milestone',
     'Request WBS Project Number through 1ERP once Location Code is created; date Budget & Funding Milestone field',
     'RE Spec / Budget Team', 'Budget & Funding Milestone (A)', BTS_MACRO),

    ('3604872', link('3604872'), '3604872.csv',
     'BTS Macro - SOW Stage (HERONWOOD)',
     'Date the BTS SOW Offered field once the SOW offer has been made to the BTS Vendor',
     'RE Spec', 'BTS SOW Offered (A)', BTS_MACRO),

    ('3603996', link('3603996'), '3603996.csv',
     'BTS Macro - SOW Accepted Stage (ACCPARK_CIRCLE)',
     'Follow up with BTS Vendor/PM to accept the SOW; date BTS SOW Accepted field when confirmed',
     'BTS Vendor / PM', 'BTS SOW Accepted (A)', BTS_MACRO),

    ('3604873', link('3604873'), '3604873.csv',
     'BTS Macro - SOW Not Accepted Stage',
     'Follow up with BTS Vendor if SOW was not accepted; confirm BTS SOW Not Accepted / Reason fields are dated',
     'BTS Vendor', 'BTS SOW Not Accepted (A)', BTS_MACRO),

    ('3603998', link('3603998'), '3603998.csv',
     '[No Kozora rows currently]', '', 'RE Spec', '', BTS_MACRO),

    ('3604001', link('3604001'), '3604001.csv',
     'BTS Macro - Candidate Submission (16 sites)',
     'Follow up with BTS Vendor / Site Acq to submit SCIP document for RF review; confirm Candidate Submitted field is dated',
     'BTS Vendor / Site Acq', 'Candidate Submitted (A)', BTS_MACRO),

    ('3604883', link('3604883'), '3604883.csv',
     'BTS Macro - Assign to 2nd BTS Stage',
     'When notified 1st BTS Vendor uploaded Exhaust Memo, offer project to 2nd BTS Vendor and update CTN RE Milestone Status',
     'RE Spec', 'Assign to 2nd BTS (A)', BTS_MACRO),

    ('3606734', link('3606734'), '3606734.csv',
     '[No Kozora rows currently]', '', 'RE Spec', '', BTS_MACRO),

    ('3604884', link('3604884'), '3604884.csv',
     'BTS Candidate Selection - RF Ranking (4 sites)',
     'Follow up with RF Engineering to accept and rank candidates; confirm RF Accepted and Ranked field is dated',
     'RF Engineering', 'RF Accepted and Ranked (A)', BTS_MACRO),

    ('3604885', link('3604885'), '3604885.csv',
     'BTS Macro - Candidate Acceptance (11 sites)',
     'Review and accept or reject SCIP submitted by Site Acq; date the Candidate Accepted field',
     'RE Spec', 'Candidate Accepted (A)', BTS_MACRO),

    ('3605242', link('3605242'), '3605242.csv',
     'COLO RE-Eval - Leadership Approval (6 sites)',
     'Follow up with CTN Leadership to approve SARF Re-Evaluation; confirm CTN Leadership Approves SARF Re-Eval field is dated',
     'CTN Leadership', 'CTN Leadership Approves SARF Re-Eval (A)', BTS_MACRO),

    ('2774343', link('2774343'), '2774343.csv',
     'COLO RE-Eval - Leadership Approval (7 sites)',
     'RE Manager to discuss SR Re-Eval reasons with RF Manager and date the CTN Leadership Approves SARF Re-Eval field',
     'RE Manager / RF Manager', 'CTN Leadership Approves SARF Re-Eval (A)', BTS_MACRO),

    ('3607759', link('3607759'), '3607759.csv',
     '[No Kozora rows currently]', '', 'RE Spec', '', BTS_MACRO),

    ('3604886', link('3604886'), '3604886.csv',
     'BTS Macro - CARTN BTS Rebate / COLO-Rawland',
     'Mark CARTN BTS Rebate as Yes or No and update COLO/Rawland field; must not be BLANK, UNDETERMINED, or POTENTIAL COLO',
     'RE Spec', 'CARTN BTS Rebate (A)', BTS_MACRO),

    ('3604887', link('3604887'), '3604887.csv',
     '[No Kozora rows currently]', '', 'RE Spec', '', BTS_MACRO),

    ('3607769', link('3607769'), '3607769.csv',
     'BTS Macro - CTN Site Structure Owner',
     'Mark the tower owner in the grey site-level CTN Site Structure Owner field',
     'RE Spec', 'CTN Site Structure Owner (A)', BTS_MACRO),

    ('3607770', link('3607770'), '3607770.csv',
     '[No Kozora rows currently]', '', 'HQ', '', BTS_MACRO),

    # ── BTS Macro: Ground Lease / Site Walk / RFDS ────────────────────────────
    ('3604962', link('3604962'), '3604962.csv',
     'BTS Macro - Ground Lease Stage (24 sites)',
     'Follow up with Site Acq / BTS Vendor to execute BTS Ground Lease with landlord; confirm BTS Ground Lease Executed field is dated',
     'Site Acq / BTS Vendor', 'BTS Ground Lease Executed (A)', BTS_MACRO),

    ('3607773', link('3607773'), '3607773.csv',
     'BTS Macro - Site Walk Stage (4 sites)',
     'Follow up with Site Acq / BTS Vendor to complete Frontend A&E site walk; confirm Candidate Site Walk field is dated',
     'Site Acq / BTS Vendor', 'Candidate Site Walk (A)', BTS_MACRO),

    ('3607775', link('3607775'), '3607775.csv',
     'BTS Macro - 1a/2c Stage (6 sites)',
     'Follow up with Site Acq / BTS Vendor to obtain 1a/2c document from tower owner; confirm 1a/2c Received field is dated',
     'Site Acq / BTS Vendor', '1a/2c Received (A)', BTS_MACRO),

    ('3604966', link('3604966'), '3604966.csv',
     'BTS RTB - RFDS Submission (2 sites)',
     'Complete and submit RFDS to vendor; date the Submit RFDS Completed field',
     'RE Spec', 'Submit RFDS Completed (A)', BTS_MACRO),

    ('3604968', link('3604968'), '3604968.csv',
     'BTS RTB - RFDS Redesign (McGuinn Rd)',
     'Follow up with RF Engineering to complete RFDS redesign; confirm RFDS Redesign Completed field is dated',
     'RF Engineering', 'RFDS Redesign Completed (A)', BTS_MACRO),

    ('3604972', link('3604972'), '3604972.csv',
     'BTS Macro - RFDS Audit (MEME RD)',
     'Complete RE Spec RFDS audit; verify RFDS matches Planning Initiatives and date CTN RE Spec RFDS Audit field',
     'RE Spec', 'CTN RE Spec RFDS Audit (A)', BTS_MACRO),

    ('3604973', link('3604973'), '3604973.csv',
     'BTS Macro - Project Structure Type',
     'Verify Project Structure Type is correct; no Blanks or Other allowed -- update via REG Const Milestone Submit Structure Form',
     'RE Spec', 'Project Structure Type (A)', BTS_MACRO),

    ('3604974', link('3604974'), '3604974.csv',
     'BTS Macro - Mount Structural Stage (18 sites)',
     'Request Mount Services POR and date the Mount Structural Ordered field',
     'RE Spec', 'Mount Structural Ordered (A)', BTS_MACRO),

    ('3607876', link('3607876'), '3607876.csv',
     'BTS Macro - SR RE-Eval Submission (LOST_MARBLES)',
     'Submit SR RE-Evaluation: clear required fields, update CTN RE Milestone Status, and date SR RE-Evaluation Submitted field',
     'RE Spec', 'SR RE-Evaluation Submitted (A)', BTS_MACRO),

    ('3605052', link('3605052'), '3605052.csv',
     'COLO Build - Lease Exhibit VZ Approval (4 sites)',
     'Follow up with VZ RE Legal to approve lease exhibit; confirm Lease Exhibit Approved by VZ field is dated',
     'VZ RE Legal', 'Lease Exhibit Approved by VZ (A)', BTS_MACRO),

    ('3607878', link('3607878'), '3607878.csv',
     'COLO Build - Lease Exhibit VZ Approval (3 sites)',
     'Follow up on DRM auto-approval of lease exhibit (Transport, Vendor, Cx approvals required)',
     'DRM (Auto)', 'Lease Exhibit Approved by VZ (A)', BTS_MACRO),

    # ── BTS Macro: Environmental / NEPA / Zoning / Geotech ───────────────────
    ('3605054', link('3605054'), '3605054.csv',
     '[No Kozora rows currently]', '', 'Site Acq / BTS Vendor', '', BTS_MACRO),

    ('3605081', link('3605081'), '3605081.csv',
     'BTS Macro - NEPA Stage (9 sites)',
     'Follow up with Site Acq / BTS Vendor on NEPA study completion; confirm BTS NEPA Completed field is dated',
     'Site Acq / BTS Vendor', 'BTS NEPA Completed (A)', BTS_MACRO),

    ('3605092', link('3605092'), '3605092.csv',
     '[No Kozora rows currently]', '', 'Site Acq / BTS Vendor', '', BTS_MACRO),

    ('3608034', link('3608034'), '3608034.csv',
     'BTS Macro - Zoning Filing Stage (5 sites)',
     'Follow up with Site Acq / BTS Vendor to file for zoning approval; confirm Zoning Filed field is dated',
     'Site Acq / BTS Vendor', 'Zoning Filed (A)', BTS_MACRO),

    ('3605230', link('3605230'), '3605230.csv',
     'BTS Macro - Zoning Approval Stage (11 sites)',
     'Follow up with Site Acq / BTS Vendor on zoning approval from municipality; confirm Zoning Approved field is dated',
     'Site Acq / BTS Vendor', 'Zoning Approved (A)', BTS_MACRO),

    ('3608087', link('3608087'), '3608087.csv',
     '[No Kozora rows currently]', '', 'Site Acq / BTS Vendor', '', BTS_MACRO),

    ('3605270', link('3605270'), '3605270.csv',
     'BTS Macro - Environmental Report (2 sites)',
     'Follow up with Environmental Vendor; once Phase 1 uploaded, finalize review submittal and date Environmental Report Completed field',
     'Environmental Vendor / RE Spec', 'Environmental Report Completed (A)', BTS_MACRO),

    ('3605271', link('3605271'), '3605271.csv',
     'BTS Macro - Environmental Review (16 sites)',
     'Complete environmental review with Environmental Vendor; date Environmental Review Completed field',
     'RE Spec / Environmental Vendor', 'Environmental Review Completed (A)', BTS_MACRO),

    ('3608088', link('3608088'), '3608088.csv',
     '[No Kozora rows currently]', '', 'HQ', '', BTS_MACRO),

    ('3608089', link('3608089'), '3608089.csv',
     'BTS Macro - Geotech Order Stage (4 sites)',
     'Follow up with Site Acq / BTS Vendor to order geotech study; confirm Geotech Ordered field is dated',
     'Site Acq / BTS Vendor', 'Geotech Ordered (A)', BTS_MACRO),

    ('3608090', link('3608090'), '3608090.csv',
     'BTS Macro - Geotech Completion (Pond Loop)',
     'Follow up with Site Acq / BTS Vendor on geotech study completion; confirm Geotech Completed field is dated',
     'Site Acq / BTS Vendor', 'Geotech Completed (A)', BTS_MACRO),

    # ── BTS Macro: Tower Design / Mount / Stealth / CDs ──────────────────────
    ('3608097', link('3608097'), '3608097.csv',
     'BTS Macro - Tower Design Stage',
     'Follow up with Site Acq / BTS Vendor to load tower manufacturer specs into FUZE; confirm SA Tower Design Completed field is dated',
     'Site Acq / BTS Vendor', 'SA Tower Design Completed (A)', BTS_MACRO),

    ('3605278', link('3605278'), '3605278.csv',
     'BTS Macro - Mount Structural Received Stage',
     'Follow up with Mount Services Vendor to load mount recommendation into FUZE; confirm Mount Structural Received field is dated',
     'Mount Services Vendor', 'Mount Structural Received (A)', BTS_MACRO),

    ('3605279', link('3605279'), '3605279.csv',
     'BTS Macro - Stealth Design Request Stage',
     'Order stealth design for CDs if needed and date Stealth Design Requested field; NA if not needed',
     'RE Spec', 'Stealth Design Requested (A)', BTS_MACRO),

    ('3605282', link('3605282'), '3605282.csv',
     'BTS Macro - Stealth Design Received Stage',
     'Confirm stealth design received and loaded into FUZE; date Stealth Design Received field',
     'RE Spec', 'Stealth Design Received (A)', BTS_MACRO),

    ('3608100', link('3608100'), '3608100.csv',
     'BTS Macro - CDs Ordered Stage',
     'Follow up with Site Acq / BTS Vendor to order CDs; confirm CDs Ordered field is dated',
     'Site Acq / BTS Vendor', 'CDs Ordered (A)', BTS_MACRO),

    ('3608102', link('3608102'), '3608102.csv',
     'BTS Macro - Final CDs Submitted Stage',
     'Follow up with Site Acq / BTS Vendor to load final CDs into FUZE and trigger DRM flow; confirm Final CDs Submitted for Approval field is dated',
     'Site Acq / BTS Vendor', 'Final CDs Submitted for Approval (A)', BTS_MACRO),

    ('3608104', link('3608104'), '3608104.csv',
     'BTS Macro - E911 Address Confirmation Stage',
     'Confirm E911 address is verified and date Confirm E911 Address Completed field',
     'RE Spec', 'Confirm E911 Address Completed (A)', BTS_MACRO),

    ('3605284', link('3605284'), '3605284.csv',
     'BTS Macro - RE NTP / Const Site Walk Stage',
     'Sign off on Const Eng site visit; confirm Ground/Building Contact Name and Number fields are entered, then date RE NTP with Const Site Walk field',
     'RE Spec', 'RE NTP with Const Site Walk (A)', BTS_MACRO),

    ('3608109', link('3608109'), '3608109.csv',
     'BTS Macro - Final CDs Approved (Vendor) Stage',
     'Follow up on DRM Vendor approval step for Final CDs; escalate if CD Vendor rejects',
     'Const Eng / CD Vendor / REG', 'Final CDs Approved - Vendor (A)', BTS_MACRO),

    ('3605286', link('3605286'), '3605286.csv',
     '[No Kozora rows currently]', '', 'CD Vendor', '', BTS_MACRO),

    ('3608110', link('3608110'), '3608110.csv',
     '[No Kozora rows currently]', '', 'REG', '', BTS_MACRO),

    # ── BTS Macro: TOCL / RE Package / REG Submission ─────────────────────────
    ('3605288', link('3605288'), '3605288.csv',
     'BTS Macro - TOCL Stage (2 sites)',
     'Follow up with Site Acq / BTS Vendor to load Tower Owner Cert Letter into FUZE; confirm TOCL field is dated',
     'Site Acq / BTS Vendor', 'Tower Owner Cert Letter (TOCL) (A)', BTS_MACRO),

    ('3608112', link('3608112'), '3608112.csv',
     'BTS Macro - RE Package for REG Stage (4 sites)',
     'Complete and load RE Package for REG into FUZE; date RE Package for REG field',
     'RE Spec', 'RE Package for REG (A)', BTS_MACRO),

    ('3105856', link('3105856'), '3105856.csv',
     'BTS Macro - REG Submission Stage',
     'Follow up with Site Acq / BTS Vendor on TOCL; complete RE Package for REG; confirm both fields are dated',
     'Site Acq / BTS Vendor', 'Tower Owner Cert Letter (TOCL) (A)', BTS_MACRO),

    ('3106860', link('3106860'), '3106860.csv',
     'BTS Macro - REG Submission Stage',
     'Follow up with Site Acq / BTS Vendor on TOCL; complete RE Package for REG; confirm both fields are dated',
     'Site Acq / BTS Vendor', 'Tower Owner Cert Letter (TOCL) (A)', BTS_MACRO),

    ('3078897', link('3078897'), '3078897.csv',
     'BTS Macro - RE Package for REG Stage',
     'Complete and load RE Package for REG into FUZE; date RE Package for REG field',
     'RE Spec', 'RE Package for REG (A)', BTS_MACRO),

    ('3106859', link('3106859'), '3106859.csv',
     'BTS Macro - REG Submission Stage',
     'Follow up with Site Acq / BTS Vendor on TOCL; complete RE Package for REG; confirm both fields are dated',
     'Site Acq / BTS Vendor', 'Tower Owner Cert Letter (TOCL) (A)', BTS_MACRO),

    ('3106018', link('3106018'), '3106018.csv',
     '[No Kozora rows currently]', '', 'Site Acq / BTS Vendor', '', BTS_MACRO),

    ('3106844', link('3106844'), '3106844.csv',
     'BTS Macro - REG Submission Stage',
     'Follow up with Site Acq / BTS Vendor on TOCL; complete RE Package for REG; confirm both fields are dated',
     'Site Acq / BTS Vendor', 'Tower Owner Cert Letter (TOCL) (A)', BTS_MACRO),

    ('3106020', link('3106020'), '3106020.csv',
     '[No Kozora rows currently]', '', 'Site Acq / BTS Vendor', '', BTS_MACRO),

    ('3106050', link('3106050'), '3106050.csv',
     'BTS Macro - REG Submission Stage',
     'Follow up with Site Acq / BTS Vendor on TOCL; complete RE Package for REG; confirm both fields are dated',
     'Site Acq / BTS Vendor', 'Tower Owner Cert Letter (TOCL) (A)', BTS_MACRO),

    ('3106857', link('3106857'), '3106857.csv',
     'BTS Macro - REG Submission Stage',
     'Follow up with Site Acq / BTS Vendor on TOCL; complete RE Package for REG; confirm both fields are dated',
     'Site Acq / BTS Vendor', 'Tower Owner Cert Letter (TOCL) (A)', BTS_MACRO),

    ('3106912', link('3106912'), '3106912.csv',
     'BTS Macro - REG Submission Stage',
     'Follow up with Site Acq / BTS Vendor on TOCL; complete RE Package for REG; confirm both fields are dated',
     'Site Acq / BTS Vendor', 'Tower Owner Cert Letter (TOCL) (A)', BTS_MACRO),

    ('3107081', link('3107081'), '3107081.csv',
     'BTS Macro - REG Submission Stage',
     'Follow up with Site Acq / BTS Vendor on TOCL; complete RE Package for REG; confirm both fields are dated',
     'Site Acq / BTS Vendor', 'Tower Owner Cert Letter (TOCL) (A)', BTS_MACRO),

    ('3106089', link('3106089'), '3106089.csv',
     'BTS Macro - REG Submission Stage',
     'Follow up with Site Acq / BTS Vendor on TOCL; complete RE Package for REG; confirm both fields are dated',
     'Site Acq / BTS Vendor', 'Tower Owner Cert Letter (TOCL) (A)', BTS_MACRO),

    ('3106990', link('3106990'), '3106990.csv',
     'BTS Macro - REG Submission Stage',
     'Follow up with Site Acq / BTS Vendor on TOCL; complete RE Package for REG; confirm both fields are dated',
     'Site Acq / BTS Vendor', 'Tower Owner Cert Letter (TOCL) (A)', BTS_MACRO),

    ('3106053', link('3106053'), '3106053.csv',
     'BTS Macro - REG Submission Stage',
     'Follow up with Site Acq / BTS Vendor on TOCL; complete RE Package for REG; confirm both fields are dated',
     'Site Acq / BTS Vendor', 'Tower Owner Cert Letter (TOCL) (A)', BTS_MACRO),

    ('3107075', link('3107075'), '3107075.csv',
     '[No Kozora rows currently]', '', 'Site Acq / BTS Vendor', '', BTS_MACRO),

    # ── BTS Macro: Lease / Rent Commencement / RE Release ─────────────────────
    ('3605291', link('3605291'), '3605291.csv',
     'BTS Macro - Final Lease Draft Stage (8 sites)',
     'Receive and date Final Lease Draft Received field once draft lease arrives',
     'RE Spec', 'Final Lease Draft Received (A)', BTS_MACRO),

    ('3650774', link('3650774'), '3650774.csv',
     'BTS Macro - Final Lease / CDs Stage (RELHR)',
     'Confirm Final Lease Draft Received and Final CDs Submitted for Approval fields are dated',
     'RE Spec', 'Final Lease Draft Received (A)', BTS_MACRO),

    ('3605293', link('3605293'), '3605293.csv',
     '[No Kozora rows currently]', '', 'RE Spec', '', BTS_MACRO),

    ('3605294', link('3605294'), '3605294.csv',
     '[No Kozora rows currently]', '', 'RE Spec', '', BTS_MACRO),

    ('3605296', link('3605296'), '3605296.csv',
     'BTS Macro - Lease Fully Executed Stage (7 sites)',
     'Route lease package for approvals and signatures; date Lease Fully Executed field when complete',
     'RE Spec', 'Lease Fully Executed (A)', BTS_MACRO),

    ('3605299', link('3605299'), '3605299.csv',
     'BTS Macro - Rent Commencement Terms Stage (14 sites)',
     'Complete CTN Rent Commence Terms dropdown; populate Commencement Drop Dead Date if applicable',
     'RE Spec', 'CTN Rent Commence Terms (A)', BTS_MACRO),

    ('3293752', link('3293752'), '3293752.csv',
     'BTS Macro - Rent Commencement / RTB Overview',
     'Follow up on Rent Commenced and BTS RTIN Request fields; confirm lease execution and rent terms are complete',
     'RE Spec', 'Rent Commenced (A)', BTS_MACRO),

    ('3566979', link('3566979'), '3566979.csv',
     'BTS Macro - Released to Build Stage',
     'Follow up on Released to Build approval; confirm Location Code Created and Released to Build fields are dated',
     'PM', 'Released to Build (A)', BTS_MACRO),

    # ── BTS Macro: RE Release / REG Package (RELHR / Late Handoff) ───────────
    ('2410239', link('2410239'), '2410239.csv',
     'BTS Macro - RE Package for REG Stage (RELHR)',
     'Complete and load RE Package for REG into FUZE for RELHR sites; date RE Package for REG field',
     'RE Spec', 'RE Package for REG (A)', BTS_MACRO),

    ('2416393', link('2416393'), '2416393.csv',
     'BTS Macro - Released to Build Stage (RELHR)',
     'Follow up on Released to Build approval for RELHR sites; confirm Released to Build field is dated',
     'PM', 'Released to Build (A)', BTS_MACRO),

    ('2415454', link('2415454'), '2415454.csv',
     'BTS Macro - RE Release Stage (RELHR)',
     'Complete all tasks and date Real Estate Released field for RELHR sites',
     'RE Spec', 'Real Estate Released (A)', BTS_MACRO),

    ('2410244', link('2410244'), '2410244.csv',
     'BTS Macro - Released to Build Stage (RELHR)',
     'Follow up on Released to Build approval for RELHR sites; confirm Released to Build field is dated',
     'PM', 'Released to Build (A)', BTS_MACRO),

    ('2416360', link('2416360'), '2416360.csv',
     '[No Kozora rows currently]', '', 'PM', '', BTS_MACRO),

    ('2415354', link('2415354'), '2415354.csv',
     '[No Kozora rows currently]', '', 'RE Spec', '', BTS_MACRO),

    ('2416448', link('2416448'), '2416448.csv',
     '[No Kozora rows currently]', '', 'RE Spec', '', BTS_MACRO),

    ('2416405', link('2416405'), '2416405.csv',
     '[No Kozora rows currently]', '', 'RE Spec', '', BTS_MACRO),

    ('2416508', link('2416508'), '2416508.csv',
     '[No Kozora rows currently]', '', 'RE Spec', '', BTS_MACRO),

    ('2416461', link('2416461'), '2416461.csv',
     'BTS Macro - Released to Build Stage (RELHR)',
     'Follow up on Released to Build approval for RELHR sites; confirm Released to Build field is dated',
     'PM', 'Released to Build (A)', BTS_MACRO),

    ('2415442', link('2415442'), '2415442.csv',
     '[No Kozora rows currently]', '', 'RE Spec', '', BTS_MACRO),

    # ── BTS Macro: SAQ / RE Release Final ─────────────────────────────────────
    ('3608115', link('3608115'), '3608115.csv',
     'BTS Macro - BTS RTIN Letter Stage (24 sites)',
     'Send BTS RTIN Letter and date the BTS RTIN Letter Sent field',
     'RE Spec', 'BTS RTIN Letter Sent (A)', BTS_MACRO),

    ('3608116', link('3608116'), '3608116.csv',
     '[No Kozora rows currently]', '', 'Site Acq', '', BTS_MACRO),

    ('3608117', link('3608117'), '3608117.csv',
     '[No Kozora rows currently]', '', 'RE Spec', '', BTS_MACRO),

    # ── Small Cell: Active New Build (CARTN/CTN) ───────────────────────────────
    # Source: dashboard_id=2444082 "CARTN - Active New Build SMC - RE Work Buckets"
    # CSVs contain all RE Specialists; fuze_todo.py filters to Kozora rows automatically

    ('2678117', link('2678117'), '2678117.csv',
     'CARTN - Active SMC - Pending Enviro DD',
     'Date the Environmental Due Diligence Milestone (A) once environmental review is complete',
     'RE Spec', 'Environmental Due Diligence Milestone (A)', SMALL_CELL),

    ('2681629', link('2681629'), '2681629.csv',
     'CARTN - Active SMC - Pending Lease Fully Executed',
     'Date the Lease Fully Executed (A) once the lease has been signed by all parties',
     'RE Spec', 'Lease Fully Executed (A)', SMALL_CELL),

    ('2687575', link('2687575'), '2687575.csv',
     'CARTN - Active SMC - Pending RE Package for REG',
     'Date the RE Package for REG (A) once the RE Package has been submitted to Regulatory',
     'RE Spec', 'RE Package for REG (A)', SMALL_CELL),

    ('2687778', link('2687778'), '2687778.csv',
     'CARTN - Active SMC - Pending REC',
     'Date the Real Estate Completed (REC) Milestone (A) once all RE work is complete',
     'RE Spec', 'Real Estate Completed (REC) Milestone (A)', SMALL_CELL),

    ('2836175', link('2836175'), '2836175.csv',
     'CARTN SMC - RE Spec - Pending RFDS Audit',
     'Complete the RFDS Audit and date the CTN RE Spec RFDS Audit (A)',
     'RE Spec', 'CTN RE Spec RFDS Audit (A)', SMALL_CELL),

    ('3025732', link('3025732'), '3025732.csv',
     'CARTN SMC - RER(A) Pending Reg Construction Milestone',
     'Follow up with Regulatory/RF team on Reg Construction start; date REC once all milestones complete',
     'RE Spec', 'Real Estate Completed (REC) Milestone (A)', SMALL_CELL),

    ('3033775', link('3033775'), '3033775.csv',
     'CARTN - Active SMC - Regulatory Rejected Back to RE',
     'Resolve the Regulatory rejection and resubmit the RE Package; date RE Package for REG (A)',
     'RE Spec', 'RE Package for REG (A)', SMALL_CELL),

    ('3037374', link('3037374'), '3037374.csv',
     'CARTN - Active SMC - Pending Final CDs Approved by Real Estate',
     'Review and approve Final Construction Documents; date the Final CDs Approved (A)',
     'RE Spec', 'Final CDs Approved (A)', SMALL_CELL),

    ('3101743', link('3101743'), '3101743.csv',
     'CARTN - Active SMC - Pending Final CDs Rejected By CX',
     'Coordinate CD revision after CX rejection; date Final CDs Approved (A) once resolved',
     'RE Spec', 'Final CDs Approved (A)', SMALL_CELL),

    ('3101744', link('3101744'), '3101744.csv',
     'CARTN - Active SMC - Pending Final CDs Rejected By Reg',
     'Coordinate CD revision after Regulatory rejection; date Final CDs Approved (A) once resolved',
     'RE Spec', 'Final CDs Approved (A)', SMALL_CELL),

    ('3106093', link('3106093'), '3106093.csv',
     'CARTN - Active SMC - Pending RFDS Redesign Complete',
     'Follow up with AE Vendor on RFDS Redesign completion; date RFDS Redesign Completed (A)',
     'RE Spec', 'RFDS Redesign Completed (A)', SMALL_CELL),

    ('3106098', link('3106098'), '3106098.csv',
     'CARTN - Active SMC - Pending Revised FCDs',
     'Follow up on revised Final Construction Documents; date Final CDs Approved (A) once approved',
     'RE Spec', 'Final CDs Approved (A)', SMALL_CELL),

    ('3119786', link('3119786'), '3119786.csv',
     'CARTN - Active SMC - PROW Special Events',
     'Coordinate PROW permit and RE work for special event sites; date Real Estate Released (A)',
     'RE Spec', 'Real Estate Released (A)', SMALL_CELL),

    ('3360748', link('3360748'), '3360748.csv',
     'CARTN - SMC Initial Build Ready For Backend - REJECTED Pending RER',
     'Resolve rejection and complete RE Release; date Real Estate Released (A)',
     'RE Spec', 'Real Estate Released (A)', SMALL_CELL),

    ('3528358', link('3528358'), '3528358.csv',
     'CTN - SMC 2026+ - RTO Fiber (A) NOT Real Estate Released',
     'Complete RE work and date Real Estate Released (A) to unblock RTO Fiber for 2026+ sites',
     'RE Spec', 'Real Estate Released (A)', SMALL_CELL),

    ('3529353', link('3529353'), '3529353.csv',
     'CTN - SMC 2026+ - S&T(A) NOT Real Estate Released',
     'Complete RE work and date Real Estate Released (A) to unblock Splice & Test for 2026+ sites',
     'RE Spec', 'Real Estate Released (A)', SMALL_CELL),

    ('3529984', link('3529984'), '3529984.csv',
     'CTN SMC - Pending RFDS Redesign Requested (F) Date and Change Notes',
     'Enter the RFDS Redesign Requested (A) date and populate RFDS Change Notes',
     'RE Spec', 'RFDS Redesign Requested (A)', SMALL_CELL),

    ('3637015', link('3637015'), '3637015.csv',
     'CTN SMC - RTO(A) Pending FCD Revisions - Gating Equip Orders',
     'Review and approve Final Construction Documents; date Final CDs Approved (A) to unblock equipment orders',
     'RE Spec', 'Final CDs Approved (A)', SMALL_CELL),

    ('3671752', link('3671752'), '3671752.csv',
     'CARTN - New Build SMC - 2026 RTO(A), Pending REC by INS(F)',
     'Date the Real Estate Completed (REC) Milestone (A) once INS milestone is reached',
     'RE Spec', 'Real Estate Completed (REC) Milestone (A)', SMALL_CELL),

    ('3672000', link('3672000'), '3672000.csv',
     'CARTN - New Build SMC - REC (F) Past Due',
     'Date the Real Estate Completed (REC) Milestone (A) — this forecast date is past due',
     'RE Spec', 'Real Estate Completed (REC) Milestone (A)', SMALL_CELL),

    ('1424333', link('1424333'), '1424333.csv',
     'CTN - New Build SMC - Pending Make-Ready Determination',
     'Coordinate Make-Ready Determination with structure owner; date Make Ready Determination (A)',
     'RE Spec', 'Make Ready Determination (A)', SMALL_CELL),

    ('2670064', link('2670064'), '2670064.csv',
     'CARTN - Active SMC - Pending Project Started Milestone',
     'Date the Project Started Milestone (A) once project has been initiated',
     'RE Spec', 'Project Started Milestone (A)', SMALL_CELL),

    ('2671332', link('2671332'), '2671332.csv',
     'CARTN - Active SMC - Pending Budget & Funding Milestone',
     'Request WBS/Budget Code and date the Budget & Funding Milestone (A)',
     'RE Spec', 'Budget & Funding Milestone (A)', SMALL_CELL),

    ('2688453', link('2688453'), '2688453.csv',
     'CARTN - Active SMC - Pending RER',
     'Complete all RE milestones and date Real Estate Released (A)',
     'RE Spec', 'Real Estate Released (A)', SMALL_CELL),

    ('3101740', link('3101740'), '3101740.csv',
     'CARTN - Active SMC - Pending Final CDs Rejected By RE',
     'Review rejected Final CDs and date Final CDs Approved (A) once resubmitted and approved',
     'RE Spec', 'Final CDs Approved (A)', SMALL_CELL),

    ('3173407', link('3173407'), '3173407.csv',
     'CTN - SMC RELO - DECOM - Pending Environmental Due Diligence',
     'Date the Environmental Due Diligence Milestone (A) for RELO/DECOM sites once complete',
     'RE Spec', 'Environmental Due Diligence Milestone (A)', SMALL_CELL),

    ('3173978', link('3173978'), '3173978.csv',
     'CTN - SMC RELO - DECOM - Pending Leasing and MGD MS(A)',
     'Complete leasing process for RELO/DECOM sites; date the Leasing (and MGD) Milestone (A)',
     'RE Spec', 'Leasing (and MGD) Milestone (A)', SMALL_CELL),

    # ── Small Cell Misc: Rent / Damaged Poles / MRCC (dashboard 3969096) ─────────
    ('2452784', link('2452784'), '2452784.csv',
     'CARTN - Active SMC - Ready to Submit HQ Rent Package',
     'Submit the HQ Rent Package; confirm HQ Rent Package Submitted field is populated',
     'RE Spec', 'HQ Rent Package Submitted', SMALL_CELL),

    ('2453248', link('2453248'), '2453248.csv',
     'CARTN - Active SMC - Rent Submitted Not Commenced',
     'Follow up on rent commencement after package submission; date Rent Commenced (A)',
     'RE Spec', 'Rent Commenced (A)', SMALL_CELL),

    ('2673440', link('2673440'), '2673440.csv',
     'CARTN - Active SMC - Pending REC By SAQ(F)',
     'Date the REC By SAQ (A) once Site Acq has confirmed REC is complete',
     'RE Spec', 'REC By SAQ (A)', SMALL_CELL),

    ('3084150', link('3084150'), '3084150.csv',
     'CARTN SMC - Pending RFDS Damaged Poles',
     'Submit RFDS for damaged pole sites; date Submit RFDS Completed (A)',
     'RE Spec', 'Submit RFDS Completed (A)', SMALL_CELL),

    ('3092077', link('3092077'), '3092077.csv',
     'CARTN - SMC Damaged Poles - ALL Frontend Status',
     'Monitor damaged pole site status; date Real Estate Released (A) when RE work is complete',
     'RE Spec', 'Real Estate Released (A)', SMALL_CELL),

    ('3092079', link('3092079'), '3092079.csv',
     'CARTN - SMC Damaged Poles - Pending Reg Cx Approval',
     'Follow up with Regulatory CX on approval; date Real Estate Completed (REC) Milestone (A)',
     'RE Spec', 'Real Estate Completed (REC) Milestone (A)', SMALL_CELL),

    ('3176862', link('3176862'), '3176862.csv',
     'CARTN - Active SMC - Pending MRCC',
     'Confirm Make-Ready Construction is complete; date Make-Ready Construction Completed (A)',
     'RE Spec', 'Make-Ready Construction Completed (A)', SMALL_CELL),

    ('3442172', link('3442172'), '3442172.csv',
     'CARTN - SMC - ALL Completed and Active',
     'Review active sites; date Real Estate Completed (REC) Milestone (A) once all RE work is done',
     'RE Spec', 'Real Estate Completed (REC) Milestone (A)', SMALL_CELL),

    ('3529118', link('3529118'), '3529118.csv',
     'CARTN - SMC - RFDS Type Option 111 Pending RFE Letter Sub to RF',
     'Submit RFE Letter to RF Engineering; date RFE Letter Submitted to RF (A)',
     'RE Spec', 'RFE Letter Submitted to RF (A)', SMALL_CELL),

    ('3610766', link('3610766'), '3610766.csv',
     'CARTN - New Build SMC - ALL - REC by SAQ - RER Process',
     'Complete RE work and date Real Estate Released (A) to complete the RER process',
     'RE Spec', 'Real Estate Released (A)', SMALL_CELL),

    # ── Small Cell Mods: Modifications (dashboards 2564076 + 3172092) ──────────
    ('2754610', link('2754610'), '2754610.csv',
     'CARTN - SMC Mods - Active',
     'Monitor active modification sites; date Real Estate Completed (REC) Milestone (A) when done',
     'RE Spec', 'Real Estate Completed (REC) Milestone (A)', SMALL_CELL_MODS),

    ('3039681', link('3039681'), '3039681.csv',
     'Small Cell Mods - Select Vendor Aging vs 6 Day SLA',
     'Follow up with Site Acq Vendor on Select Vendor milestone; date Select Vendor Milestone (A)',
     'Site Acq Vendor', 'Select Vendor Milestone (A)', SMALL_CELL_MODS),

    ('3039682', link('3039682'), '3039682.csv',
     'Small Cell Mods - Budget & Funding MS Aging vs 4 Day SLA',
     'Request WBS/Budget Code and date the Budget & Funding Milestone (A)',
     'RE Spec', 'Budget & Funding Milestone (A)', SMALL_CELL_MODS),

    ('3039702', link('3039702'), '3039702.csv',
     'CARTN - PROW SMC Mods - Pending Lease Fully Executed',
     'Date the Lease Fully Executed (A) once the lease has been signed by all parties',
     'RE Spec', 'Lease Fully Executed (A)', SMALL_CELL_MODS),

    ('3039703', link('3039703'), '3039703.csv',
     'CARTN - PROW SMC Mods - Pending Final CDs Approved by RES',
     'Review and approve Final Construction Documents; date Final CDs Approved (A)',
     'RE Spec', 'Final CDs Approved (A)', SMALL_CELL_MODS),

    ('3043346', link('3043346'), '3043346.csv',
     'CARTN - PROW SMC Mods - Pending RE Complete',
     'Complete all RE work; date Real Estate Completed (REC) Milestone (A)',
     'RE Spec', 'Real Estate Completed (REC) Milestone (A)', SMALL_CELL_MODS),

    ('3044347', link('3044347'), '3044347.csv',
     'CARTN - PROW SMC Mods - Pending RE Package For Reg',
     'Submit RE Package to Regulatory; date RE Package for REG (A)',
     'RE Spec', 'RE Package for REG (A)', SMALL_CELL_MODS),

    ('3044349', link('3044349'), '3044349.csv',
     'CARTN - PROW SMC Mods - Pending RE Release',
     'Complete RE work and date Real Estate Released (A)',
     'RE Spec', 'Real Estate Released (A)', SMALL_CELL_MODS),

    ('3221973', link('3221973'), '3221973.csv',
     'CARTN - SMC Mods - Pending Colo App Submitted',
     'Submit the Colo Application to the structure owner; date CoLo App Submitted (A)',
     'RE Spec', 'CoLo App Submitted (A)', SMALL_CELL_MODS),

    ('3222934', link('3222934'), '3222934.csv',
     'CARTN - SMC Mods - Pending SA Received',
     'Follow up with AE Vendor on Structural Analysis; date Structural Analysis Received (A)',
     'AE Vendor', 'Structural Analysis Received (A)', SMALL_CELL_MODS),

    ('3222937', link('3222937'), '3222937.csv',
     'CARTN - SMC Mods - Pending Colo App Approved By LL',
     'Follow up with structure owner on Colo App approval; date CoLo App Approved by LL (A)',
     'RE Spec', 'CoLo App Approved by LL (A)', SMALL_CELL_MODS),

    ('3222939', link('3222939'), '3222939.csv',
     'CARTN - SMC Mods - Pending EDD',
     'Date the Environmental Due Diligence Milestone (A) once environmental review is complete',
     'RE Spec', 'Environmental Due Diligence Milestone (A)', SMALL_CELL_MODS),

    ('3222940', link('3222940'), '3222940.csv',
     'Small Cell Mods - RES RFDS Audit Aging vs 21 Day SLA',
     'Complete the RFDS Audit and date CTN RE Spec RFDS Audit (A)',
     'RE Spec', 'CTN RE Spec RFDS Audit (A)', SMALL_CELL_MODS),

    ('3396898', link('3396898'), '3396898.csv',
     'Small Cell Mods - MOD SMC PCDs Approved by VZW Aging vs 3 Day SLA',
     'Follow up with AE Vendor on PCD approval; date CARTN Prelim CDs Approved by VZW (A)',
     'AE Vendor', 'CARTN Prelim CDs Approved by VZW (A)', SMALL_CELL_MODS),

    ('3430122', link('3430122'), '3430122.csv',
     'CARTN - PROW SMC Mods - Regulatory Rejected Back to RE',
     'Resolve rejection and resubmit the RE Package to Regulatory; date RE Package for REG (A)',
     'RE Spec', 'RE Package for REG (A)', SMALL_CELL_MODS),

    ('3566886', link('3566886'), '3566886.csv',
     'CARTN - PROW SMC Mods - Select Vendor MS(A) Missing CTN Site Acq Vendor',
     'Populate the CTN Site Acq Vendor field for sites with blank vendor assignment',
     'Site Acq Vendor', 'CTN Site Acq Vendor', SMALL_CELL_MODS),

    ('3600874', link('3600874'), '3600874.csv',
     'CARTN - MOD SMC - REC by SAQ - RER Process by BPY',
     'Complete RE work and date Real Estate Released (A) to complete the RER process',
     'RE Spec', 'Real Estate Released (A)', SMALL_CELL_MODS),

    ('3678807', link('3678807'), '3678807.csv',
     'CARTN - MOD SMC - REC (F) Past Due',
     'Date the Real Estate Completed (REC) Milestone (A) — this forecast date is past due',
     'RE Spec', 'Real Estate Completed (REC) Milestone (A)', SMALL_CELL_MODS),

    ('3152811', link('3152811'), '3152811.csv',
     'CARTN - SMC PROW/TK/Military Mods Roadblocked - Pre-REC',
     'Resolve roadblock and complete RE work; date Real Estate Completed (REC) Milestone (A)',
     'RE Spec', 'Real Estate Completed (REC) Milestone (A)', SMALL_CELL_MODS),

    ('3221970', link('3221970'), '3221970.csv',
     'Small Cell Mods - PCDs Completed Aging vs 14 Day SLA',
     'Follow up with AE Vendor on Prelim CDs completion; date Prelim CDs Completed (A)',
     'AE Vendor', 'Prelim CDs Completed (A)', SMALL_CELL_MODS),

    ('3568792', link('3568792'), '3568792.csv',
     'Small Cell Mods - A&E Site Walk Aging vs 14 Day SLA',
     'Follow up with AE Vendor on site walk completion; date AE Site Walk (A)',
     'AE Vendor', 'AE Site Walk (A)', SMALL_CELL_MODS),

    ('3584021', link('3584021'), '3584021.csv',
     'MOD SMC - Missing Submarket Pole Type, CTN/Structure Owner, CTN Power Company',
     'Fill in the missing CTN Structure Owner, Submarket Pole Type, and CTN Power Company fields',
     'RE Spec', 'CTN Structure Owner', SMALL_CELL_MODS),

    ('3584167', link('3584167'), '3584167.csv',
     'Small Cell Mods - PCD to Colo App Aging vs 10 Day SLA',
     'Submit the Colo Application after PCDs are complete; date CoLo App Submitted (A)',
     'RE Spec', 'CoLo App Submitted (A)', SMALL_CELL_MODS),

    ('3585090', link('3585090'), '3585090.csv',
     'CARTN - MOD SMC - Pending Structural / Mount Structural Analysis Received, Result',
     'Follow up with AE Vendor on Structural Analysis; date Structural Analysis Received (A)',
     'AE Vendor', 'Structural Analysis Received (A)', SMALL_CELL_MODS),

    ('3585130', link('3585130'), '3585130.csv',
     'CARTN - MOD SMC - Pending CoLo App Approved by LL',
     'Follow up with structure owner on Colo App approval; date CoLo App Approved by LL (A)',
     'RE Spec', 'CoLo App Approved by LL (A)', SMALL_CELL_MODS),

    ('3588882', link('3588882'), '3588882.csv',
     'CARTN - MOD SMC - Pending Revised FCDs',
     'Follow up on revised Final Construction Documents; date Final CDs Approved (A) once approved',
     'RE Spec', 'Final CDs Approved (A)', SMALL_CELL_MODS),

    ('3590864', link('3590864'), '3590864.csv',
     'CARTN - MOD SMC - Pending Final CDs Submitted for Approval by Local Market',
     'Submit Final Construction Documents for local market approval; date Final CDs Submitted for Approval (A)',
     'RE Spec', 'Final CDs Submitted for Approval (A)', SMALL_CELL_MODS),

    # ── Small Cell PROW: Pre-REC / Candidate / Design (dashboard 2933) ─────────
    ('2869124', link('2869124'), '2869124.csv',
     'CARTN - SMC PROW Roadblocked - Pre-REC',
     'Resolve roadblock and complete RE work; date Real Estate Completed (REC) Milestone (A)',
     'RE Spec', 'Real Estate Completed (REC) Milestone (A)', SMALL_CELL_PROW),

    ('2892672', link('2892672'), '2892672.csv',
     'Small Cell PROW - Feasibility Study Aging vs 10 Day SLA',
     'Follow up with Site Acq Vendor on Feasibility Study completion; date Feasibility Study/Analysis (A)',
     'Site Acq Vendor', 'Feasibility Study/Analysis (A)', SMALL_CELL_PROW),

    ('2892720', link('2892720'), '2892720.csv',
     'CARTN - SMC PROW - Pending 1A/2C Received',
     'Follow up with AE Vendor on 1A/2C drawing receipt; date 1a/2c Received (A)',
     'AE Vendor', '1a/2c Received (A)', SMALL_CELL_PROW),

    ('2892728', link('2892728'), '2892728.csv',
     'CARTN - SMC PROW - Pending Prelim CDs Completed',
     'Follow up with AE Vendor on Preliminary CDs completion; date Prelim CDs Completed (A)',
     'AE Vendor', 'Prelim CDs Completed (A)', SMALL_CELL_PROW),

    ('2893233', link('2893233'), '2893233.csv',
     'Small Cell PROW - Candidate Site Walk Aging vs 10 Day SLA',
     'Follow up with Site Acq Vendor on Candidate Site Walk; date Candidate Site Walk (A)',
     'Site Acq Vendor', 'Candidate Site Walk (A)', SMALL_CELL_PROW),

    ('2893295', link('2893295'), '2893295.csv',
     'Small Cell PROW - Candidate Submit Aging vs 17 Day SLA',
     'Follow up with Site Acq Vendor on Candidate Submission; date Candidate Submitted (A)',
     'Site Acq Vendor', 'Candidate Submitted (A)', SMALL_CELL_PROW),

    ('2893313', link('2893313'), '2893313.csv',
     'Small Cell PROW - A&E Site Walk Aging vs 7 Day SLA',
     'Follow up with AE Vendor on site walk completion; date AE Site Walk (A)',
     'AE Vendor', 'AE Site Walk (A)', SMALL_CELL_PROW),

    ('2893341', link('2893341'), '2893341.csv',
     'CARTN - SMC PROW - Pending Power Design',
     'Follow up with AE Vendor on Power Design completion; date Power Design Completed (A)',
     'AE Vendor', 'Power Design Completed (A)', SMALL_CELL_PROW),

    ('2893471', link('2893471'), '2893471.csv',
     'CARTN - SMC PROW - Pending Environmental Due Diligence',
     'Date the Environmental Due Diligence Milestone (A) once environmental review is complete',
     'RE Spec', 'Environmental Due Diligence Milestone (A)', SMALL_CELL_PROW),

    ('3030553', link('3030553'), '3030553.csv',
     'CARTN - SMC PROW - Pending Site Jurisdiction',
     'Fill in the Site Jurisdiction field for this PROW location',
     'RE Spec', 'Site Jurisdiction', SMALL_CELL_PROW),

    ('3030559', link('3030559'), '3030559.csv',
     'CARTN - SMC PROW - Missing CTN Structure Owner',
     'Fill in the CTN Structure Owner field for this site',
     'RE Spec', 'CTN Structure Owner', SMALL_CELL_PROW),

    ('3030560', link('3030560'), '3030560.csv',
     'CARTN - SMC PROW - Pending Colo App Submitted',
     'Submit the Colo Application to the structure owner; date CoLo App Submitted (A)',
     'RE Spec', 'CoLo App Submitted (A)', SMALL_CELL_PROW),

    ('3030565', link('3030565'), '3030565.csv',
     'CARTN - SMC PROW - Pending Power Easement Access',
     'Fill in the Easement Access field for this site',
     'RE Spec', 'Easement Access', SMALL_CELL_PROW),

    ('3031592', link('3031592'), '3031592.csv',
     'CARTN - SMC PROW - Missing Submarket Pole Type, CTN/Structure Owner, CTN Power Company',
     'Fill in the missing CTN Structure Owner, Submarket Pole Type, and CTN Power Company fields',
     'RE Spec', 'CTN Structure Owner', SMALL_CELL_PROW),

    ('3031593', link('3031593'), '3031593.csv',
     'CARTN - SMC PROW - Missing Structure Owner',
     'Fill in the Structure Owner field for this site',
     'RE Spec', 'Structure Owner', SMALL_CELL_PROW),

    ('3031595', link('3031595'), '3031595.csv',
     'CARTN - SMC PROW - Pending ROW Jurisdiction',
     'Fill in the ROW Jurisdiction field for this PROW location',
     'RE Spec', 'ROW Jurisdiction', SMALL_CELL_PROW),

    ('3031597', link('3031597'), '3031597.csv',
     'CARTN - SMC PROW - Missing Power Company Name',
     'Fill in the CTN Power Company Name field for this site',
     'RE Spec', 'CTN Power Company Name', SMALL_CELL_PROW),

    ('3031606', link('3031606'), '3031606.csv',
     'CARTN - SMC PROW - Pending Colo App Approved By LL',
     'Follow up with structure owner on Colo App approval; date CoLo App Approved by LL (A)',
     'RE Spec', 'CoLo App Approved by LL (A)', SMALL_CELL_PROW),

    ('3031609', link('3031609'), '3031609.csv',
     'CARTN - SMC PROW - Pending Power Easement Required',
     'Fill in the Power Easement Required field for this site',
     'RE Spec', 'Power Easement Required', SMALL_CELL_PROW),

    ('3033788', link('3033788'), '3033788.csv',
     'CARTN - SMC PROW - Pending Power Account Number',
     'Fill in the Power Account Number for this site once power service is established',
     'RE Spec', 'Power Account Number', SMALL_CELL_PROW),

    ('3034712', link('3034712'), '3034712.csv',
     'CARTN - SMC PROW - Pending Confirm E911 Address',
     'Confirm and populate E911 address for this site; set Confirm E911 Address Completed Finalized',
     'RE Spec', 'Confirm E911 Address Completed Finalized', SMALL_CELL_PROW),

    ('3034714', link('3034714'), '3034714.csv',
     'CARTN - SMC PROW - Pending Final CDs Submitted for Approval',
     'Submit Final Construction Documents for approval; date Final CDs Submitted for Approval (A)',
     'RE Spec', 'Final CDs Submitted for Approval (A)', SMALL_CELL_PROW),

    ('3034717', link('3034717'), '3034717.csv',
     'CARTN - SMC PROW - Pending REC By SAQ',
     'Date the REC By SAQ (A) once Site Acq team confirms REC is complete',
     'RE Spec', 'REC By SAQ (A)', SMALL_CELL_PROW),

    ('3078340', link('3078340'), '3078340.csv',
     'CARTN - SMC PROW - Final CDs Rejected',
     'Coordinate CD revision after rejection; date Final CDs Approved (A) once resolved',
     'RE Spec', 'Final CDs Approved (A)', SMALL_CELL_PROW),

    ('3603985', link('3603985'), '3603985.csv',
     'CARTN - New Build SMC - REC by SAQ - RER Process by BPY',
     'Submit RFE Letter to RF Engineering; date RFE Letter Submitted to RF (A)',
     'RE Spec', 'RFE Letter Submitted to RF (A)', SMALL_CELL_PROW),

    ('3678864', link('3678864'), '3678864.csv',
     'CARTN - SMC PROW - Pending Structural / Mount Structural Received, Result by REC(F)',
     'Follow up with AE Vendor on Structural Analysis; date Structural Analysis Received (A)',
     'AE Vendor', 'Structural Analysis Received (A)', SMALL_CELL_PROW),

    # ── Small Cell PROW: Permits (dashboard 2934) ──────────────────────────────
    ('2892847', link('2892847'), '2892847.csv',
     'CARTN - SMC PROW - Pending ROW Permit Approved',
     'Follow up with jurisdiction on ROW Permit approval; date ROW Permit Approved (A)',
     'RE Spec', 'ROW Permit Approved (A)', SMALL_CELL_PROW),

    ('2892853', link('2892853'), '2892853.csv',
     'CARTN - SMC PROW - Pending ROW Permit Received',
     'Confirm receipt of signed ROW Permit; date ROW Permit Received (A)',
     'RE Spec', 'ROW Permit Received (A)', SMALL_CELL_PROW),

    ('2892861', link('2892861'), '2892861.csv',
     'CARTN - SMC PROW - ROW Permit Expired(ing)',
     'Renew expired ROW Permit with jurisdiction; date ROW Permit Approved (A) upon renewal',
     'RE Spec', 'ROW Permit Approved (A)', SMALL_CELL_PROW),

    ('2893010', link('2893010'), '2893010.csv',
     'CARTN - SMC PROW - Pending DOT Permit Applied',
     'Apply for DOT Permit with jurisdiction; date DOT Permit Applied (A)',
     'RE Spec', 'DOT Permit Applied (A)', SMALL_CELL_PROW),

    ('2893023', link('2893023'), '2893023.csv',
     'CARTN - SMC PROW - Pending DOT Permit Received',
     'Confirm receipt of DOT Permit; date DOT Permit Received (A)',
     'RE Spec', 'DOT Permit Received (A)', SMALL_CELL_PROW),

    ('2893396', link('2893396'), '2893396.csv',
     'CARTN - SMC PROW - Pending ROW Permit Applied',
     'Apply for ROW Permit with jurisdiction; date ROW Permit Applied (A)',
     'RE Spec', 'ROW Permit Applied (A)', SMALL_CELL_PROW),

    ('2893616', link('2893616'), '2893616.csv',
     'CARTN - SMC PROW - Pending DOT Permit Approved',
     'Follow up with jurisdiction on DOT Permit approval; date DOT Permit Approved (A)',
     'RE Spec', 'DOT Permit Approved (A)', SMALL_CELL_PROW),

    ('2894044', link('2894044'), '2894044.csv',
     'CARTN - SMC PROW - DOT Permit Expired(ing)',
     'Renew expired DOT Permit with jurisdiction; date DOT Permit Approved (A) upon renewal',
     'RE Spec', 'DOT Permit Approved (A)', SMALL_CELL_PROW),

    ('3033799', link('3033799'), '3033799.csv',
     'CARTN - SMC PROW Mods - Pending Permit Type',
     'Classify the permit type(s) required for this site; fill in the Permit Types field',
     'RE Spec', 'Permit Types', SMALL_CELL_PROW),

    ('3035535', link('3035535'), '3035535.csv',
     'CARTN - SMC PROW - Pending Encroachment Permit Approved',
     'Follow up with jurisdiction on Encroachment Permit approval; date Encroachment Permit Approved (A)',
     'RE Spec', 'Encroachment Permit Approved (A)', SMALL_CELL_PROW),

    ('3035537', link('3035537'), '3035537.csv',
     'CARTN - SMC PROW - Pending Encroachment Permit Received',
     'Confirm receipt of Encroachment Permit; date Encroachment Permit Received (A)',
     'RE Spec', 'Encroachment Permit Received (A)', SMALL_CELL_PROW),

    ('3036441', link('3036441'), '3036441.csv',
     'CARTN - SMC PROW - Pending Encroachment Permit Applied',
     'Apply for Encroachment Permit with jurisdiction; date Encroachment Permit Applied (A)',
     'RE Spec', 'Encroachment Permit Applied (A)', SMALL_CELL_PROW),

    ('3036445', link('3036445'), '3036445.csv',
     'CARTN - SMC PROW - Encroachment Permit Expired(ing)',
     'Renew expired Encroachment Permit; date All Permits Approved [REC] (A) upon renewal',
     'RE Spec', 'All Permits Approved [REC] (A)', SMALL_CELL_PROW),

    ('3376732', link('3376732'), '3376732.csv',
     'CARTN - SMC PROW - Pending Electrical Permit Required',
     'Determine if Electrical Permit is required and populate the Electrical Permit Required field',
     'RE Spec', 'Electrical Permit Required', SMALL_CELL_PROW),

    ('3635956', link('3635956'), '3635956.csv',
     'CARTN - SMC PROW - Pending All Permits Approved [REC] (A)',
     'Obtain all required PROW permits; date All Permits Approved [REC] (A)',
     'RE Spec', 'All Permits Approved [REC] (A)', SMALL_CELL_PROW),

    # Vendor SLA aging trackers -- show as Follow-Up when forecast is past due
    ('2673075', link('2673075'), '2673075.csv',
     'Small Cell - Select Vendor Aging vs 3 Day SLA',
     'Follow up with Site Acq Vendor on Select Vendor milestone; date Select Vendor Milestone (A)',
     'Site Acq Vendor', 'Select Vendor Milestone (A)', SMALL_CELL),

    ('2673464', link('2673464'), '2673464.csv',
     'Small Cell - Candidate Accept Aging vs 3 Day SLA',
     'Follow up with Site Acq Vendor on Candidate Acceptance; date Candidate Accepted (A)',
     'Site Acq Vendor', 'Candidate Accepted (A)', SMALL_CELL),

    ('3106119', link('3106119'), '3106119.csv',
     'Small Cell - Jx Vetting Aging vs 30 Day SLA',
     'Follow up with Site Acq Vendor on Jurisdiction Vetting; date Jurisdiction Vetting (A)',
     'Site Acq Vendor', 'Jurisdiction Vetting (A)', SMALL_CELL),

]

out = Path(r'G:\My Drive\Claude Projects\TO-DO Project\tracker_config.csv')
with open(out, 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['tracker_id','tracker_link','csv_filename','tracker_name','action_required','responsible_party','action_column','program'])
    for r in rows:
        w.writerow(r)
print(f'Written {len(rows)} rows to {out}')
