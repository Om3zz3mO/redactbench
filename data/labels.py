"""Which Nemotron-PII labels the redactor is scored on."""
GROUPS = {
    "secret": "password api_key http_cookie pin cvv",
    "financial_gov": "credit_debit_card account_number bank_routing_number "
                     "swift_bic ssn national_id tax_id",
    "contact": "email phone_number fax_number street_address postcode",
    "identity": "first_name last_name user_name date_of_birth",
    "personal_id": "customer_id employee_id medical_record_number "
                   "health_plan_beneficiary_number certificate_license_number "
                   "license_plate vehicle_identifier biometric_identifier "
                   "device_identifier unique_id",
    "network": "ipv4 ipv6 mac_address coordinate",
    "sensitive": "race_ethnicity religious_belief political_view sexuality blood_type",
}
# Not scored: hiding or keeping these counts neither for nor against.
IGNORED = set("company_name date time date_time url occupation country state city "
              "county education_level employment_status language age gender".split())
LABEL_GROUP = {label: group for group, s in GROUPS.items() for label in s.split()}
