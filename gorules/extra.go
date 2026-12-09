package llm_guardrail

import "regexp"

// Classic GitHub tokens: ghp_, gho_, ghu_, ghs_ or ghr_ plus 36+ characters.
var githubTokenRegex = regexp.MustCompile(`\bgh[pousr]_[A-Za-z0-9]{36,}`)
var skKeyRegex = regexp.MustCompile(`\bsk-[A-Za-z0-9_-]{20,}`)
var urlPasswordRegex = regexp.MustCompile(`(://[^\s:/@]*:)[^\s/@]+(@)`)

// ExtraRedact applies RedactBench's rules on top of NetBird's RedactPII.
func ExtraRedact(value string) string {
	result := RedactPII(value)
	result = githubTokenRegex.ReplaceAllString(result, "[REDACTED:github_token]")
	result = skKeyRegex.ReplaceAllString(result, "[REDACTED:openai_key]")
	result = urlPasswordRegex.ReplaceAllString(result, "${1}[REDACTED:url_password]${2}")
	return result
}