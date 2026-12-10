package llm_guardrail

import (
	"strings"
	"testing"

	"github.com/stretchr/testify/assert"
)

func TestExtraGitHubToken(t *testing.T) {
	token := "ghp_" + strings.Repeat("a1B2", 9) // fake: 36 characters

	out := ExtraRedact("push with " + token + " today")

	assert.Equal(t, "push with [REDACTED:github_token] today", out)
	assert.NotContains(t, out, token)
}

func TestExtraGitHubTokenTooShort(t *testing.T) {
	in := "the prefix ghp_abc is not a token"

	assert.Equal(t, in, ExtraRedact(in))
}


func TestExtraSkKey(t *testing.T) {
	prefixes := []string{"sk-", "sk-proj-", "sk-svcacct-"}

	for _, prefix := range prefixes {
		key := prefix + strings.Repeat("Ab3d", 10) // fake, 40 characters

		out := ExtraRedact("use " + key + " now")

		assert.Equal(t, "use [REDACTED:openai_key] now", out)
		assert.NotContains(t, out, key)
	}
}


func TestExtraSkKeyIgnoresWords(t *testing.T) {
	in := "task-aabbccddabcdddccbbaa" // contains "task-" followed by 20+ letters or hyphens

	assert.Equal(t, in, ExtraRedact(in))
}


func TestExtraURLPassword(t *testing.T) {
	out := ExtraRedact("DB is postgres://admin:FakePass123@db:5432/prod")

	assert.Equal(t, "DB is postgres://admin:[REDACTED:url_password]@db:5432/prod", out)
}

func TestExtraURLPasswordIgnoresPlainURL(t *testing.T) {
	in := "https://example.com:8080/path" // a URL with a port but no password

	assert.Equal(t, in, ExtraRedact(in))
}


func TestExtraPasswordField(t *testing.T) {
	out := ExtraRedact("password: Fake#12345")

	assert.Equal(t, "password: [REDACTED:password]", out)
}


func TestExtraPasswordFieldIgnoresPolicyText(t *testing.T) {
	in := "our password policy changed" // the sentence that must not change

	assert.Equal(t, in, ExtraRedact(in))
}

func TestExtraMac(t *testing.T) {
	out := ExtraRedact("device aa:bb:cc:dd:ee:ff offline")

	assert.Equal(t, "device [REDACTED:mac] offline", out)
}

func TestExtraMacIgnoresTime(t *testing.T) {
	in := "meeting at 12:30:45"

	assert.Equal(t, in, ExtraRedact(in))
}

func TestExtraIpv6(t *testing.T) {
	out := ExtraRedact("server at fd00::1ff:fe23:4567 is down")
	
	assert.Equal(t, "server at [REDACTED:ipv6] is down", out)
}

func TestExtraIpv6IgnoresLib(t *testing.T) {
	in := "std::vector is empty"

	assert.Equal(t, in, ExtraRedact(in))
}


func TestExtraCurlUser(t *testing.T) {
	out := ExtraRedact("curl -u deploy:Fake123 http://x/health")

	assert.Equal(t, "curl -u deploy:[REDACTED:curl_password] http://x/health", out)
}

func TestExtraCurlUserIgnoresSortFlag(t *testing.T) {
	in := "sort -u file.txt"

	assert.Equal(t, in, ExtraRedact(in))
}

func TestExtraPinCVV(t *testing.T) {
	out := ExtraRedact("card cvv 952 expires")

	assert.Equal(t, "card cvv [REDACTED:pin_cvv] expires", out)
}

func TestExtraPinCVVIgnoresPinned(t *testing.T) {
	in := "we pinned the release 20241209" // "pinned" has no word boundary after "pin"

	assert.Equal(t, in, ExtraRedact(in))
}

func TestExtraIntlPhone(t *testing.T) {
	out := ExtraRedact("call me on +91 98765 43210 today")

	assert.Equal(t, "call me on [REDACTED:phone] today", out)
}

func TestExtraIntlPhoneIgnoresPlainNumber(t *testing.T) {
	in := "we sold 5 + 3 items for 98765"

	assert.Equal(t, in, ExtraRedact(in))
}

func TestExtraIDField(t *testing.T) {
	out := ExtraRedact("**Customer ID:** 23USR01928")

	assert.Equal(t, "**Customer ID:** [REDACTED:id]", out)
}

func TestExtraIDFieldIgnoresFieldWithoutValue(t *testing.T) {
	in := "the customer ID field is required"

	assert.Equal(t, in, ExtraRedact(in))
}

func TestExtraAPIKeyField(t *testing.T) {
	out := ExtraRedact("Enter the API key read_dev_7PvKjx9tQ8xD2y0Lzr345 here")

	assert.Equal(t, "Enter the API key [REDACTED:api_key] here", out)
}

func TestExtraAPIKeyFieldIgnoresShortValue(t *testing.T) {
	in := "an api key is needed"

	assert.Equal(t, in, ExtraRedact(in))
}

func TestExtraPasswordWord(t *testing.T) {
	out := ExtraRedact("The password River99$ was shared")

	assert.Equal(t, "The password [REDACTED:password] was shared", out)
}

func TestExtraPasswordWordIgnoresPlainWords(t *testing.T) {
	in := "choose a strong password carefully"

	assert.Equal(t, in, ExtraRedact(in))
}

func TestExtraCookie(t *testing.T) {
	out := ExtraRedact("the http cookie user_session=qw98fj3k65 expired")

	assert.Equal(t, "the http cookie [REDACTED:cookie] expired", out)
}

func TestExtraCookieIgnoresPolicyText(t *testing.T) {
	in := "accept the cookie policy today"

	assert.Equal(t, in, ExtraRedact(in))
}

func TestExtraPhoneField(t *testing.T) {
	out := ExtraRedact("Phone: 09-775-2948")

	assert.Equal(t, "Phone: [REDACTED:phone]", out)
}

func TestExtraPhoneFieldIgnoresText(t *testing.T) {
	in := "phone support is open"

	assert.Equal(t, in, ExtraRedact(in))
}

func TestExtraAPIKeyFieldKeepsDottedToken(t *testing.T) {
	out := ExtraRedact("API key abcdefghij.abcdefghij.abcdefghij here")

	assert.Equal(t, "API key [REDACTED:api_key] here", out)
}

func TestExtraPhoneWithCountryCodeBeatsNetBirdOrder(t *testing.T) {
	out := ExtraRedact("Fax Number: +1 (709) 585-2348")

	assert.Equal(t, "Fax Number: [REDACTED:phone]", out)
}


func TestExtraPasswordIsPlainWordIgnored(t *testing.T) {
	in := "Ensure your new password is strong and secure."

	assert.Equal(t, in, ExtraRedact(in))
}

func TestExtraPasswordIsValue(t *testing.T) {
	out := ExtraRedact("the password is Sarah1995 now")

	assert.Equal(t, "the password is [REDACTED:password] now", out)
}

func TestExtraCurlUserIgnoresExistingMarker(t *testing.T) {
	in := "run curl -u [REDACTED:phone] now"

	assert.Equal(t, in, ExtraRedact(in))
}

func TestExtraIsIdempotent(t *testing.T) {
	inputs := []string{
		"Draft a reply to Neha (neha@example.com, +91 98418 58398). password: Fake#12345",
		"curl -u deploy:Fake123 http://x/health",
		"postgres://admin:FakePass123@db:5432/prod and aa:bb:cc:dd:ee:ff",
		"**Customer ID:** 23USR01928 and the http cookie user_session=qw98fj3k65",
	}
	for _, in := range inputs {
		once := ExtraRedact(in)

		assert.Equal(t, once, ExtraRedact(once), "second pass changed %q", in)
	}
}

func TestExtraCookieDoesNotReachPastExistingMarker(t *testing.T) {
	in := "the http cookie [REDACTED:cookie]; Domain=.example.org; Expires=Sat"

	assert.Equal(t, in, ExtraRedact(in))
}


func TestExtraIDLabels(t *testing.T) {
	cases := []struct{ in, want string }{
		{"the biometric identifier is BIO-5748326198 and", "the biometric identifier is [REDACTED:id] and"},
		{"vehicle identification number WP1XE24K39J012345 was", "vehicle identification number [REDACTED:id] was"},
		{"license plate SGS-347K was brought in", "license plate [REDACTED:id] was brought in"},
		{"with a swift bic of MJXKGB32STG for", "with a swift bic of [REDACTED:id] for"},
		{"driver's license number of 13059500811 and", "driver's license number of [REDACTED:id] and"},
		{"your account number, 789-123-456, is", "your account number, [REDACTED:id], is"},
	}
	for _, c := range cases {
		assert.Equal(t, c.want, ExtraRedact(c.in))
	}
}

func TestExtraIDLabelsIgnoreWordsWithoutValue(t *testing.T) {
	cases := []string{
		"the license plate was photographed",
		"national id is required",
		"the device identifier field is empty",
	}
	for _, in := range cases {
		assert.Equal(t, in, ExtraRedact(in))
	}
}

func TestExtraIBAN(t *testing.T) {
	out := ExtraRedact("transfer to FR76-3000-6000-0123-4567 today")

	assert.Equal(t, "transfer to [REDACTED:iban] today", out)
}

func TestExtraIBANIgnoresStandards(t *testing.T) {
	in := "Follow ISO 27001 and ISO-9001 standards"

	assert.Equal(t, in, ExtraRedact(in))
}


func TestExtraLabelledValueBeatsIBANRule(t *testing.T) {
	out := ExtraRedact("your account number FR72-2000-7432-0532-098-01. My phone")

	assert.Equal(t, "your account number [REDACTED:id] My phone", out)
}

func TestExtraLabelledValueBeatsIBANRule(t *testing.T) {
	out := ExtraRedact("your account number FR72-2000-7432-0532-098-01. My phone is")

	assert.Equal(t, "your account number [REDACTED:id] My phone is", out)
}