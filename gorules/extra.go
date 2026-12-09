package llm_guardrail

import "regexp"

// Classic GitHub tokens: ghp_, gho_, ghu_, ghs_ or ghr_ plus 36+ characters.
var githubTokenRegex = regexp.MustCompile(`\bgh[pousr]_[A-Za-z0-9]{36,}`)
var skKeyRegex = regexp.MustCompile(`\bsk-[A-Za-z0-9_-]{20,}`)
var urlPasswordRegex = regexp.MustCompile(`(://[^\s:/@]*:)[^\s/@]+(@)`)
var passwordFieldRegex = regexp.MustCompile(`(?i)((?:password|passwd|pwd)["']?(?:\s*[:=]\s*|\s+is\s+)["']?)[^\s"',;<>]{4,}`)
var macRegex = regexp.MustCompile(`\b(?:[0-9A-Fa-f]{2}[:\-]){5}[0-9A-Fa-f]{2}\b`)
var ipv6Regex = regexp.MustCompile(`\b\b(?:(?:[0-9A-Fa-f]{1,4}:){7}[0-9A-Fa-f]{1,4}|(?:[0-9A-Fa-f]{1,4}:){1,6}:(?:[0-9A-Fa-f]{1,4}(?::[0-9A-Fa-f]{1,4}){0,5})?)`)
var curlUserRegex = regexp.MustCompile(`(\s-u\s+[^\s:]+:)\S+`)
var pinCVVRegex = regexp.MustCompile(`(?i)(\b(?:pin|cvv|cvc)\b[^\d\n]{0,15})\d{3,6}\b`)

// ExtraRedact applies RedactBench's rules on top of NetBird's RedactPII.
func ExtraRedact(value string) string {
	result := RedactPII(value)
	result = githubTokenRegex.ReplaceAllString(result, "[REDACTED:github_token]")
	result = skKeyRegex.ReplaceAllString(result, "[REDACTED:openai_key]")
	result = urlPasswordRegex.ReplaceAllString(result, "${1}[REDACTED:url_password]${2}")
	result = passwordFieldRegex.ReplaceAllString(result, "${1}[REDACTED:password]")
	result = macRegex.ReplaceAllString(result, "[REDACTED:mac]")
	result = ipv6Regex.ReplaceAllString(result, "[REDACTED:ipv6]")
	result = curlUserRegex.ReplaceAllString(result, "${1}[REDACTED:curl_password]")
	result = pinCVVRegex.ReplaceAllString(result, "${1}[REDACTED:pin_cvv]")
	return result
}
