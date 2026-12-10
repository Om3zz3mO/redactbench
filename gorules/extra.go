package llm_guardrail

import "regexp"

// Classic GitHub tokens: ghp_, gho_, ghu_, ghs_ or ghr_ plus 36+ characters.
var githubTokenRegex = regexp.MustCompile(`\bgh[pousr]_[A-Za-z0-9]{36,}`)
var skKeyRegex = regexp.MustCompile(`\bsk-[A-Za-z0-9_-]{20,}`)
var urlPasswordRegex = regexp.MustCompile(`(://[^\s:/@]*:)[^\s/@]+(@)`)
var passwordFieldRegex = regexp.MustCompile(`(?i)((?:password|passwd|pwd)["']?\s*[:=]\s*["']?)[^\s"',;<>]{4,}`)
var macRegex = regexp.MustCompile(`\b(?:[0-9A-Fa-f]{2}[:\-]){5}[0-9A-Fa-f]{2}\b`)
var ipv6Regex = regexp.MustCompile(`\b\b(?:(?:[0-9A-Fa-f]{1,4}:){7}[0-9A-Fa-f]{1,4}|(?:[0-9A-Fa-f]{1,4}:){1,6}:(?:[0-9A-Fa-f]{1,4}(?::[0-9A-Fa-f]{1,4}){0,5})?)`)
var curlUserRegex = regexp.MustCompile(`(\s-u\s+[^\s:\[]+:)\S+`)
var pinCVVRegex = regexp.MustCompile(`(?i)(\b(?:pin|cvv|cvc)\b[^\d\n]{0,15})\d{3,6}\b`)
var intlPhoneRegex = regexp.MustCompile(`\+\d{1,3}[ .\-]?\(?\d{2,5}\)?(?:[ .\-]?\d{2,5}){1,3}\b`)
var idFieldRegex = regexp.MustCompile(`(?i)(\b(?:customer\s+id|employee\s+id|account\s+(?:number|no\.?)|routing\s+number|medical\s+record\s+number|biometric\s+identifier|vehicle\s+(?:with\s+)?identifi(?:er|cation\s+number|ed\s+as)|license\s+plate|swift\s+(?:bic|code)|health\s+plan\s+beneficiary\s+number|certificate\s+(?:license\s+)?number|(?:driver'?s\s+)?license\s+number|device\s+identifier|national\s+id)\b[\s:*|#,]*(?:(?:is|of|as)\s+)?)[A-Z0-9.\-]*\d[A-Z0-9.\-]*`)
var ibanRegex = regexp.MustCompile(`\b(?:AD|AE|AL|AT|AZ|BA|BE|BG|BH|BR|BY|CH|CR|CY|CZ|DE|DK|DO|EE|EG|ES|FI|FO|FR|GB|GE|GI|GL|GR|GT|HR|HU|IE|IL|IQ|IS|IT|JO|KW|KZ|LB|LC|LI|LT|LU|LV|LY|MC|MD|ME|MK|MR|MT|MU|NL|NO|PK|PL|PS|PT|QA|RO|RS|SA|SC|SE|SI|SK|SM|ST|SV|TL|TN|TR|UA|VA|VG|XK)\d{2}(?:[ \-]?[A-Z0-9]{3,5}){3,7}\b`)
var apiKeyFieldRegex = regexp.MustCompile(`(?i)(\bapi[ _\-]key\b[\s:*|]*(?:is\s+)?)[A-Za-z0-9_.\-]{20,}`)
var passwordWordRegex = regexp.MustCompile(`(?i)(\bpassword\b[\s:*|]+(?:is\s+)?)[^\s"',;<>]*[0-9$@#!%^&][^\s"',;<>]*`)
var cookieRegex = regexp.MustCompile(`(?i)(\bcookie\b[^\n=\[\]]{0,20}?\s)[A-Za-z_][\w\-]*=[^\s;,]{6,}`)
var phoneFieldRegex = regexp.MustCompile(`(?i)((?:\bphone(?:\s+number)?\b|\breached\s+at\b)[\s:*|]*)\(?\d{2,5}\)?(?:[ .\-]\d{2,5}){1,3}\b`)

func ExtraRedact(value string) string {
	result := value
	result = githubTokenRegex.ReplaceAllString(result, "[REDACTED:github_token]")
	result = skKeyRegex.ReplaceAllString(result, "[REDACTED:openai_key]")
	result = urlPasswordRegex.ReplaceAllString(result, "${1}[REDACTED:url_password]${2}")
	result = passwordFieldRegex.ReplaceAllString(result, "${1}[REDACTED:password]")
	result = macRegex.ReplaceAllString(result, "[REDACTED:mac]")
	result = ipv6Regex.ReplaceAllString(result, "[REDACTED:ipv6]")
	result = curlUserRegex.ReplaceAllString(result, "${1}[REDACTED:curl_password]")
	result = pinCVVRegex.ReplaceAllString(result, "${1}[REDACTED:pin_cvv]")
	result = intlPhoneRegex.ReplaceAllString(result, "[REDACTED:phone]")
	result = idFieldRegex.ReplaceAllString(result, "${1}[REDACTED:id]")
	result = ibanRegex.ReplaceAllString(result, "[REDACTED:iban]")
	result = apiKeyFieldRegex.ReplaceAllString(result, "${1}[REDACTED:api_key]")
	result = passwordWordRegex.ReplaceAllString(result, "${1}[REDACTED:password]")
	result = cookieRegex.ReplaceAllString(result, "${1}[REDACTED:cookie]")
	result = phoneFieldRegex.ReplaceAllString(result, "${1}[REDACTED:phone]")
	return RedactPII(result)
}
