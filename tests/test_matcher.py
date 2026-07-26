from ta_people_matcher.matcher import run_matching, match_applicant, _index_employees


def make_employees():
    return [
        {"employee_id": "E001", "employee_name": "Ahmed Raza",
         "personal_email": "ahmed.raza.personal@gmail.com", "cell_number": "0300-1111111",
         "cnic": "35202-1234567-1", "status": "active", "date_of_joining": "2024-01-10"},
        {"employee_id": "E002", "employee_name": "Sara Khan",
         "personal_email": "sara.khan@yahoo.com", "cell_number": "03019876543",
         "cnic": "", "status": "active", "date_of_joining": "2024-03-15"},
        {"employee_id": "E005", "employee_name": "Hina Farooq (Old)",
         "personal_email": "hina.f@outlook.com", "cell_number": "03451230000",
         "cnic": "", "status": "left", "date_of_joining": "2022-05-01"},
        {"employee_id": "E006", "employee_name": "Hina Farooq (New)",
         "personal_email": "hina.f@outlook.com", "cell_number": "03451239999",
         "cnic": "", "status": "active", "date_of_joining": "2024-08-01"},
    ]


def test_exact_cnic_match_is_high_confidence():
    applicant = {"applicant_id": "A1", "full_name": "Ahmed Raza",
                 "email": "someone.else@gmail.com", "phone": "", "cnic": "35202-1234567-1"}
    employees = make_employees()
    result = match_applicant(applicant, employees, _index_employees(employees))
    assert result.status == "matched"
    assert result.employee_id == "E001"
    assert result.confidence == "high"


def test_phone_variants_still_match():
    applicant = {"applicant_id": "A2", "full_name": "Sara K",
                 "email": "", "phone": "+92 301 9876543", "cnic": ""}
    employees = make_employees()
    result = match_applicant(applicant, employees, _index_employees(employees))
    assert result.status == "matched"
    assert result.employee_id == "E002"


def test_missing_cnic_falls_back_to_email():
    applicant = {"applicant_id": "A3", "full_name": "Sara Khan",
                 "email": "sara.khan@yahoo.com", "phone": "", "cnic": ""}
    employees = make_employees()
    result = match_applicant(applicant, employees, _index_employees(employees))
    assert result.status == "matched"
    assert result.employee_id == "E002"


def test_duplicate_employee_email_flags_conflict_not_a_guess():
    applicant = {"applicant_id": "A4", "full_name": "Hina Farooq",
                 "email": "hina.f@outlook.com", "phone": "", "cnic": ""}
    employees = make_employees()
    result = match_applicant(applicant, employees, _index_employees(employees))
    assert result.status == "conflict"
    assert result.employee_id is None
    assert set(result.conflict_employee_ids) == {"E005", "E006"}


def test_no_identifiers_match_is_unmatched():
    applicant = {"applicant_id": "A5", "full_name": "Totally Unknown Person",
                 "email": "nobody@nowhere.com", "phone": "0000000001", "cnic": ""}
    employees = make_employees()
    result = match_applicant(applicant, employees, _index_employees(employees))
    assert result.status == "unmatched"


def test_run_matching_processes_full_batch():
    applicants = [
        {"applicant_id": "A1", "full_name": "Ahmed Raza", "email": "x@x.com",
         "phone": "", "cnic": "35202-1234567-1"},
        {"applicant_id": "A5", "full_name": "Nobody", "email": "n@n.com",
         "phone": "", "cnic": ""},
    ]
    results = run_matching(applicants, make_employees())
    statuses = {r.applicant_id: r.status for r in results}
    assert statuses["A1"] == "matched"
    assert statuses["A5"] == "unmatched"